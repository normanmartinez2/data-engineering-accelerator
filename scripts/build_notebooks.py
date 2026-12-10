"""Generate a deterministic synthetic notebook; refuse to overwrite user edits."""
from pathlib import Path
import argparse
import json
ROOT = Path(__file__).resolve().parents[1]


def notebook():
    def cell(kind, ident, source):
        c = {"cell_type": kind, "id": ident, "metadata": {}, "source": source.splitlines(keepends=True)}
        if kind == "code":
            c.update(execution_count=None, outputs=[])
        return c
    cells = [
        cell("markdown", "intro", "# UC-001 — Customer analytics (synthetic)\nLocal profiling, shared transformation, SQL and reconciliation. No AWS. Only use authorized synthetic data. Expect 6 raw, 3 clean, 3 rejected and ES=2/UY=1. These expectations are not execution evidence.\n"),
        cell("code", "setup", "from pathlib import Path\nroot = next((p for p in [Path.cwd(), *Path.cwd().parents] if (p / 'pyproject.toml').is_file() and (p / 'data/samples/customers.csv').is_file()), None)\nassert root is not None, 'Open the notebook inside the accelerator'\nsource = root / 'data/samples/customers.csv'\nfrom datalake.profiling import profile_file\nprofile = profile_file(source, keys=['customer_id'])\nprint(profile)\n"),
        cell("code", "spark", "from pyspark.sql import SparkSession\nfrom datalake.customers import RAW_SCHEMA\nspark = (SparkSession.builder.master('local[2]').appName('UC001-notebook').config('spark.ui.enabled','false').config('spark.sql.session.timeZone','UTC').config('spark.sql.shuffle.partitions','2').getOrCreate())\nraw = spark.read.option('header',True).option('mode','FAILFAST').schema(RAW_SCHEMA).csv(source.as_uri())\nraw.printSchema()\n"),
        cell("code", "profile", "from datalake.profiling import profile_spark\nprint(profile_spark(raw))\n"),
        cell("code", "transform", "from datalake.transformations.customer_analytics import transform_customers\nfrom datalake.sql_executor import execute_sql\nclean, rejected = transform_customers(raw)\ngold = execute_sql(spark, 'gold/customer_counts.sql', {'customers': clean})\n"),
        cell("code", "validate", "from datalake.transformation_validation import validate_customer_frames\nreport = validate_customer_frames(raw, clean, rejected, gold, expected_gold={'ES': 2, 'UY': 1})\nprint(report)\nassert report['passed'], report\ngold.orderBy('country').show()\n"),
        cell("code", "close", "spark.stop()\n"),
        cell("markdown", "conclude", "## Conclusions\nRecord actual results, unresolved quality issues and scope. No gate approval is implied. Do not retain outputs containing real records.\n")]
    return {"cells": cells, "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}, "language_info": {"name": "python"}}, "nbformat": 4, "nbformat_minor": 5}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / "notebooks/examples/uc001_customer_analytics.ipynb")
    args = parser.parse_args()
    content = json.dumps(notebook(), indent=2, ensure_ascii=False) + "\n"
    if args.output.exists():
        if args.output.read_text(encoding="utf-8") == content:
            print("Notebook already current")
            return 0
        raise FileExistsError("Choose a new output path; existing notebook preserved")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(content, encoding="utf-8")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
