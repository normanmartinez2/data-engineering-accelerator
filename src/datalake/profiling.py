"""Bounded local profiling and distributed aggregate-only Spark profiling.
No raw values, candidate values, minima of strings or category labels are emitted.
"""
from collections import Counter
from datetime import date
from itertools import islice
from pathlib import Path
import csv
import json
import math
import re
import statistics


def _type(value):
    if value is None or value == "":
        return "missing"
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, (dict, list)):
        return "nested"
    try:
        number = float(value)
        if math.isfinite(number):
            return "numeric"
    except (ValueError, TypeError, OverflowError):
        pass
    if isinstance(value, str):
        try:
            date.fromisoformat(value)
            return "date"
        except ValueError:
            pass
        if value.strip().lower() in ("true", "false"):
            return "boolean"
    return "string"


def _key(value):
    return json.dumps(value, sort_keys=True, default=str, ensure_ascii=False)


def profile_rows(rows, *, limit=10000, keys=(), expected=None, validators=None):
    """Profile a bounded prefix. Columns only; no raw values in the report.

    expected maps column names to observed families (numeric/string/date/...);
    validators maps names to local approved predicates. Exceptions count as invalid.
    Numerical summaries are deliberately excluded by default to avoid disclosure.
    """
    if not 1 <= limit <= 100000:
        raise ValueError("limit must be between 1 and 100000")
    observed = list(islice(iter(rows), limit + 1))
    truncated = len(observed) > limit
    records = observed[:limit]
    if any(not isinstance(row, dict) or not all(isinstance(k, str) for k in row) for row in records):
        raise ValueError("input must contain objects with string column names")
    columns = sorted({c for row in records for c in row})
    expected, validators = expected or {}, validators or {}
    for name in (*keys, *validators):
        if name not in columns and records:
            raise ValueError(f"unknown configured column: {name}")
    result = {"sample_rows": len(records), "sample_limit": limit, "truncated": truncated,
              "sampling": "first N rows, not representative", "column_count": len(columns),
              "missing_expected_columns": sorted(set(expected)-set(columns)),
              "unexpected_columns": sorted(set(columns)-set(expected)) if expected else [],
              "columns": {}, "notes": ["Observed families are not a contract; distinct counts refer only to sample.",
              "No raw values or sensitive numeric summaries emitted."]}
    result["duplicate_rows"] = len(records) - len({_key(r) for r in records})
    for name in columns:
        vals = [row.get(name) for row in records]
        filled = [v for v in vals if v is not None and not (isinstance(v, str) and not v.strip())]
        counts = Counter(_type(v) for v in filled)
        stats = {"nulls": sum(v is None for v in vals),
                 "blank_strings": sum(isinstance(v, str) and not v.strip() for v in vals),
                 "missing_pct": round(100*(len(vals)-len(filled))/len(vals), 4) if vals else 0,
                 "distinct_nonmissing": len({_key(v) for v in filled}), "observed_types": dict(counts),
                 "type_mismatches": sum(n for k,n in counts.items() if k != expected[name]) if name in expected else None,
                 "possible_sensitive_name": bool(re.search(r"email|phone|address|ssn|passport|name", name, re.I))}
        if name in validators:
            invalid = 0
            for v in filled:
                try:
                    invalid += not bool(validators[name](v))
                except (ValueError, TypeError, OverflowError):
                    invalid += 1
            stats["invalid_nonmissing"] = invalid
        result["columns"][name] = stats
    if keys:
        ids = [tuple(row.get(k) for k in keys) for row in records]
        valid = [x for x in ids if all(v is not None and not (isinstance(v, str) and not v.strip()) for v in x)]
        result["key"] = {"columns": list(keys), "missing_rows": len(ids)-len(valid),
                         "duplicate_excess": len(valid)-len({_key(v) for v in valid})}
    return result


def profile_file(path, **kwargs):
    """CSV, JSON Lines, bounded JSON array, or optional batched Parquet."""
    path = Path(path)
    ext = path.suffix.lower()
    if ext == ".parquet":
        import pyarrow.parquet as pq
        def batches():
            for batch in pq.ParquetFile(path).iter_batches(batch_size=1024):
                yield from batch.to_pylist()
        report = profile_rows(batches(), **kwargs)
    else:
        with path.open(encoding="utf-8-sig", newline="") as handle:
            if ext == ".csv":
                reader = csv.DictReader(handle)
                names = reader.fieldnames or []
                if len(names) != len(set(names)) or not names:
                    raise ValueError("missing or duplicate CSV headers")
                def csv_rows():
                    for row in reader:
                        if None in row or any(v is None for v in row.values()):
                            raise ValueError("malformed CSV row")
                        yield row
                report = profile_rows(csv_rows(), **kwargs)
            elif ext in (".jsonl", ".ndjson"):
                report = profile_rows((json.loads(line) for line in handle if line.strip()), **kwargs)
            elif ext == ".json":
                if path.stat().st_size > 16*1024*1024:
                    raise ValueError("JSON arrays limited to 16 MiB; use JSONL or Spark")
                values = json.load(handle)
                if not isinstance(values, list):
                    raise ValueError("JSON input must be an array of objects")
                report = profile_rows(values, **kwargs)
            else:
                raise ValueError("unsupported file format")
    report["file_bytes"] = path.stat().st_size
    return report


def numeric_summary(values, *, authorized=False):
    """Explicit opt-in for authorized nonsensitive numeric attributes only."""
    if not authorized:
        raise PermissionError("numeric summaries require explicit data owner authorization")
    numbers = [float(v) for v in values if v is not None]
    if not numbers or not all(math.isfinite(v) for v in numbers):
        raise ValueError("finite numeric sample required")
    quantiles = statistics.quantiles(numbers, n=4, method="inclusive") if len(numbers) > 1 else numbers*3
    return {"min": min(numbers), "max": max(numbers), "mean": statistics.mean(numbers),
            "stdev_population": statistics.pstdev(numbers), "quartiles": quantiles}


def profile_spark(df, *, columns=None):
    """Collect a single aggregate row only, never actual record values.
    Approximate cardinality; wide tables must select a limited column set.
    """
    from pyspark.sql import functions as F, types as T
    names = list(df.columns if columns is None else columns)
    if len(names) > 100 or len(set(names)) != len(names) or not set(names) <= set(df.columns):
        raise ValueError("choose up to 100 distinct existing columns")
    schema = {f.name: f.dataType for f in df.schema.fields}
    expressions = [F.count(F.lit(1)).alias("rows")]
    for i, name in enumerate(names):
        col = F.col("`" + name.replace("`", "``") + "`")
        expressions.append(F.count(F.when(col.isNull(), 1)).alias(f"n{i}"))
        expressions.append((F.count(F.when(F.trim(col) == "", 1)) if isinstance(schema[name], T.StringType) else F.lit(0)).alias(f"b{i}"))
        if isinstance(schema[name], (T.ArrayType, T.MapType, T.StructType)):
            expressions.append(F.lit(None).alias(f"d{i}"))
        else:
            expressions.append(F.approx_count_distinct(col).alias(f"d{i}"))
    row = df.agg(*expressions).first().asDict()
    return {"rows": row["rows"], "sampling": "full input, approximate distinct", "columns": {
        name: {"type": schema[name].simpleString(), "nulls": row[f"n{i}"], "blank_strings": row[f"b{i}"],
               "approx_distinct": row[f"d{i}"]} for i, name in enumerate(names)}}
