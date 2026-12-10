"""Explicit, authorized serialized snapshot writer for approved Azure runtimes.
No network calls on import or validation. No credentials. No atomic multi-table publish.
"""
from urllib.parse import urlsplit
from itertools import combinations
import re

STAGES = ("source", "bronze", "silver", "quarantine", "gold")
PROFILES = {"azure-native": "parquet", "azure-fabric": "delta", "azure-databricks": "delta"}


def validate_paths(profile, paths):
    if profile not in PROFILES or set(paths) != set(STAGES):
        raise ValueError("Exactly one approved path per stage and a supported profile are required")
    normalized = {}
    for key in STAGES:
        val = paths[key]
        if not isinstance(val, str) or not val or any(x in val for x in ("%", "\\", "?", "#")):
            raise ValueError(f"Invalid or missing {key} path")
        p = urlsplit(val)
        if p.scheme != "abfss" or not p.username or p.password or not p.hostname or p.port:
            raise ValueError(f"{key} requires explicit secure ABFSS URI without embedded credentials")
        host = p.hostname.lower()
        if profile == "azure-fabric":
            if host != "onelake.dfs.fabric.microsoft.com" or not re.match(r"^/[^/]+\.lakehouse/Files/.+", p.path, re.I):
                raise ValueError("Fabric starter requires an explicit OneLake Lakehouse Files path")
        elif not re.fullmatch(r"[a-z0-9]{3,24}\.dfs\.core\.windows\.net", host):
            raise ValueError("Azure starter requires an ADLS Gen2 DFS host (public Azure cloud naming)")
        # For this starter, restrict names to literal, unambiguous ASCII path components.
        parts = p.path.strip("/").split("/")
        if not parts or any(not re.fullmatch(r"[A-Za-z0-9_.-]+", x) or x in (".", "..") for x in parts):
            raise ValueError(f"Unsafe {key} path")
        if not re.fullmatch(r"[A-Za-z0-9_.-]+", p.username):
            raise ValueError("Unsafe container/workspace identifier")
        normalized[key] = (p.netloc.lower(), tuple(x.lower() for x in parts))
    # Conservative guard: no path can overlap an input/output (including ancestors).
    for a, b in combinations(STAGES, 2):
        h1, x = normalized[a]; h2, y = normalized[b]
        if h1 == h2 and (x[:len(y)] == y or y[:len(x)] == x):
            raise ValueError(f"Overlapping paths: {a} and {b}")
    return PROFILES[profile]


def run_snapshot(spark, profile, paths, *, execute_approved=False):
    fmt = validate_paths(profile, paths)
    if execute_approved is not True:
        raise PermissionError("Remote writes require an explicitly authorized execution")
    # Must run inside the approved platform Spark environment with an installed library.
    from datalake.customers import RAW_SCHEMA
    from datalake.transformations.customer_analytics import transform_customers
    from datalake.sql_executor import execute_sql
    from datalake.transformation_validation import validate_customer_frames
    spark.conf.set("spark.sql.session.timeZone", "UTC")
    raw = spark.read.option("header", True).option("mode", "FAILFAST").option("enforceSchema", False).schema(RAW_SCHEMA).csv(paths["source"])
    # Preserve the input. Outputs are full snapshots, never run concurrently.
    raw.write.format(fmt).mode("overwrite").save(paths["bronze"])
    staged = spark.read.format(fmt).load(paths["bronze"])
    clean, rejected = transform_customers(staged)
    gold = execute_sql(spark, "gold/customer_counts.sql", {"customers": clean})
    report = validate_customer_frames(staged, clean, rejected, gold)
    if not report["passed"]:
        raise ValueError("Reconciliation failed; do not publish Silver/Gold")
    clean.write.format(fmt).mode("overwrite").save(paths["silver"])
    rejected.write.format(fmt).mode("overwrite").save(paths["quarantine"])
    gold.write.format(fmt).mode("overwrite").save(paths["gold"])
    return report


def main(profile, argv=None):
    import argparse
    import json
    p = argparse.ArgumentParser(description="Authorized snapshot runtime; no default cloud paths")
    for key in STAGES:
        p.add_argument("--"+key, required=True)
    p.add_argument("--execute-approved", action="store_true", help="Explicit acknowledgement of external human authorization; not authorization itself")
    a = p.parse_args(argv)
    paths = {k: getattr(a, k) for k in STAGES}
    validate_paths(profile, paths)
    if not a.execute_approved:
        print("Path validation passed; no Spark session or cloud access performed.")
        return 0
    from pyspark.sql import SparkSession
    spark = SparkSession.builder.appName("customer-snapshot").getOrCreate()
    print(json.dumps(run_snapshot(spark, profile, paths, execute_approved=True), indent=2))
    return 0
