from pathlib import Path
import pytest
pytest.importorskip("pyspark")
from pyspark.sql import SparkSession
from datalake.pipeline import run_stage


def test_snapshot_and_replay(tmp_path):
    spark = SparkSession.builder.master("local[2]").appName("test").config("spark.ui.enabled", "false").getOrCreate()
    try:
        root = Path(__file__).resolve().parents[2]
        raw = (root / "data/samples/customers.csv").as_uri()
        p = {s: (tmp_path / s).as_uri() for s in ("bronze", "silver", "gold", "quarantine")}
        for _ in range(2):
            run_stage(spark, "bronze", raw, p["bronze"])
            run_stage(spark, "silver", p["bronze"], p["silver"], p["quarantine"])
            run_stage(spark, "gold", p["silver"], p["gold"])
            assert spark.read.parquet(p["bronze"]).count() == 6
            assert spark.read.parquet(p["silver"]).count() == 3
            assert spark.read.parquet(p["quarantine"]).count() == 3
            assert {r.country: r.customer_count for r in spark.read.parquet(p["gold"]).collect()} == {"ES": 2, "UY": 1}
            assert spark.read.parquet(p["silver"]).filter("customer_id = 'C001'").first().email == "alice.new@example.com"
    finally:
        spark.stop()
