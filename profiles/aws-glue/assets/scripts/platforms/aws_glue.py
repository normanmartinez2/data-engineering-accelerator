"""AWS reference adapter: local-only packaging, metadata and synthetic snapshot execution.

The public command wrappers enforce the active profile; this module exposes explicit
root-based adapter functions for regression tests. No AWS credentials or writes.
"""
from pathlib import Path
from scripts.reproducible_build import package, canonical_bytes, archive_content
from hashlib import sha256
import json
import yaml
from scripts.build_sql_bundle import build as build_sql_bundle

def build(root: Path):
    build_sql_bundle(root)
    dist = root / "dist"
    dist.mkdir(exist_ok=True)
    (dist / "customers_job.py").write_bytes(canonical_bytes((root / "src/glue/customers_job.py").read_bytes(), "customers_job.py"))
    package(dist / "datalake.zip", [(p, p.relative_to(root / "src").as_posix()) for p in (root / "src/datalake").rglob("*.py")])
    package(dist / "file_validator.zip", [(root / "src/lambdas/file_validator/handler.py", "handler.py")])
    manifest = {p.name: sha256(p.read_bytes()).hexdigest() for p in sorted(dist / name for name in ("customers_job.py", "datalake.zip", "file_validator.zip"))}
    (dist / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8", newline="\n")
    content = {name: archive_content(dist / name) for name in ("datalake.zip", "file_validator.zip")}
    content["customers_job.py"] = manifest["customers_job.py"]
    (dist / "content-manifest.json").write_text(json.dumps(content, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(manifest, indent=2))


def validate_metadata(root: Path):
    def load(p):
        return yaml.safe_load((root / p).read_text(encoding="utf-8"))
    pipeline = load("pipelines/customers.yaml")
    contract = load("metadata/data-contracts/customers.yaml")
    tables = load("metadata/catalog/tables.yaml")
    stages = pipeline["stages"]
    if list(stages) != ["bronze", "silver", "gold"]:
        raise ValueError("Expected Bronze/Silver/Gold")
    for i, stage in enumerate(stages):
        expected = [] if i == 0 else [list(stages)[i - 1]]
        if stages[stage]["depends_on"] != expected:
            raise ValueError(f"Invalid dependencies for {stage}")
        if i and any(stages[stage][f"source_{x}"] != stages[expected[0]][f"target_{x}"] for x in ("layer", "prefix")):
            raise ValueError(f"Disconnected stage: {stage}")
        if not any(t["layer"] == stages[stage]["target_layer"] and t["prefix"] == stages[stage]["target_prefix"] for t in tables.values()):
            raise ValueError(f"Missing catalog table: {stage}")
    schema = [(c["name"], c["type"]) for c in contract["columns"]]
    if schema != [(c["name"], c["type"]) for c in tables["silver_customers"]["columns"]]:
        raise ValueError("Silver contract and catalog mismatch")
    if not set(contract["quality"]["required"]).issubset({c["name"] for c in contract["columns"] if not c["nullable"]}):
        raise ValueError("Required columns mismatch")
    print("Metadata validation passed")


def run_local(root: Path):
    from pyspark.sql import SparkSession
    from datalake.pipeline import run_stage
    local = root / "data/local"
    spark = SparkSession.builder.master("local[2]").appName("customers-demo").config("spark.ui.enabled", "false").getOrCreate()
    try:
        raw = (root / "data/samples/customers.csv").as_uri()
        paths = {stage: (local / stage).as_uri() for stage in ("bronze", "silver", "gold", "quarantine")}
        run_stage(spark, "bronze", raw, paths["bronze"])
        run_stage(spark, "silver", paths["bronze"], paths["silver"], paths["quarantine"])
        run_stage(spark, "gold", paths["silver"], paths["gold"])
        spark.read.parquet(paths["gold"]).orderBy("country").show()
    finally:
        spark.stop()
