"""Serialized full snapshot stages. Production ACID publication is a future ADR."""
from pyspark.sql import SparkSession
from datalake.customers import RAW_SCHEMA, silver_customers, gold_customers


def run_stage(spark: SparkSession, stage: str, source: str, target: str, quarantine: str = "") -> None:
    spark.conf.set("spark.sql.session.timeZone", "UTC")
    if stage == "bronze":
        data = (spark.read.option("header", True).option("mode", "FAILFAST")
                .option("enforceSchema", False).schema(RAW_SCHEMA).csv(source))
        data.write.mode("overwrite").parquet(target)
    elif stage == "silver":
        if not quarantine:
            raise ValueError("Silver requires quarantine path")
        clean, rejected = silver_customers(spark.read.parquet(source))
        clean.write.mode("overwrite").parquet(target)
        rejected.write.mode("overwrite").parquet(quarantine)
    elif stage == "gold":
        gold_customers(spark.read.parquet(source)).write.mode("overwrite").parquet(target)
    else:
        raise ValueError(f"Unknown stage: {stage}")
