"""Deterministic reconciliation helpers; no fabricated test evidence."""


def reconcile_snapshot(input_count, clean_count, rejected_count, *, expected_gold=None, actual_gold=None):
    """For one-to-zero/one customer rows only; not a generic join or KPI validator."""
    counts = (input_count, clean_count, rejected_count)
    if any(type(n) is not int or n < 0 for n in counts):
        raise ValueError("non-negative integer counts required")
    findings = []
    if input_count != clean_count + rejected_count:
        findings.append("input count differs from clean plus rejected")
    if expected_gold is not None:
        if actual_gold is None or actual_gold != expected_gold:
            findings.append("Gold aggregate differs from approved expected values")
    if actual_gold is not None and (any(type(n) is not int or n < 0 for n in actual_gold.values()) or sum(actual_gold.values()) != clean_count):
        findings.append("Gold counts do not reconcile with clean rows")
    return {"passed": not findings, "input": input_count, "clean": clean_count,
            "rejected": rejected_count, "findings": findings}


def compare_schema(df, expected):
    """Expected ordered (name, Spark simpleString, nullable) triples."""
    actual = [(f.name, f.dataType.simpleString(), f.nullable) for f in df.schema.fields]
    return {"passed": actual == list(expected), "actual": actual, "expected": list(expected)}


def validate_customer_frames(raw, clean, rejected, gold, *, expected_gold=None):
    """UC-001 only: distributed counts + bounded (two-letter country) aggregate."""
    from pyspark.sql import functions as F
    counts = gold.select("country", "customer_count").limit(677).collect()
    if len(counts) > 676:
        raise ValueError("unexpected Gold cardinality; expected at most 676 two-letter countries")
    keys = [r.country for r in counts]
    result = reconcile_snapshot(raw.count(), clean.count(), rejected.count(), expected_gold=expected_gold,
                                actual_gold={r.country: r.customer_count for r in counts})
    if len(keys) != len(set(keys)) or any(not isinstance(k, str) or len(k) != 2 or not k.isascii() or not k.isalpha() or not k.isupper() for k in keys):
        result["findings"].append("invalid or duplicate Gold country")
    if clean.filter(F.col("customer_id").isNull() | (F.trim("customer_id") == "")).limit(1).count():
        result["findings"].append("invalid clean customer ID")
    if clean.groupBy("customer_id").count().filter("count > 1").limit(1).count():
        result["findings"].append("duplicate clean customer ID")
    if rejected.filter(F.col("rejection_reason").isNull()).limit(1).count():
        result["findings"].append("missing rejection reason")
    if clean.filter(F.col("email").isNull() | ~F.col("email").rlike(r"^[^@\s]+@[^@\s]+\.[^@\s]+$") | (F.col("email") != F.lower(F.trim("email"))) | F.col("updated_at").isNull() | F.col("country").isNull() | ~F.col("country").rlike("^[A-Z]{2}$")).limit(1).count():
        result["findings"].append("invalid normalized Silver fields")
    result["passed"] = not result["findings"]
    return result
