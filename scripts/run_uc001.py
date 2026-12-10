"""Execute the synthetic UC-001 locally, independent of AWS and the real workpack."""
from pathlib import Path
import json
from pyspark.sql import SparkSession
from datalake.customers import RAW_SCHEMA
from datalake.transformations.customer_analytics import transform_customers
from datalake.sql_executor import execute_sql
from datalake.transformation_validation import validate_customer_frames

ROOT = Path(__file__).resolve().parents[1]


def main():
    spark = (SparkSession.builder.master("local[2]").appName("uc001")
             .config("spark.ui.enabled", "false").config("spark.sql.session.timeZone", "UTC")
             .config("spark.sql.shuffle.partitions", "2").getOrCreate())
    try:
        raw = spark.read.option("header", True).option("mode", "FAILFAST").schema(RAW_SCHEMA).csv((ROOT / "data/samples/customers.csv").as_uri())
        clean, rejected = transform_customers(raw)
        gold = execute_sql(spark, "gold/customer_counts.sql", {"customers": clean})
        report = validate_customer_frames(raw, clean, rejected, gold, expected_gold={"ES": 2, "UY": 1})
        print(json.dumps(report, indent=2))
        return 0 if report["passed"] else 1
    finally:
        spark.stop()

if __name__ == "__main__":
    raise SystemExit(main())
