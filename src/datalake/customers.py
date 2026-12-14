"""Pure Spark transformations; no AWS I/O."""
from pyspark.sql import DataFrame, Window, functions as F, types as T

RAW_SCHEMA = T.StructType([T.StructField(n, T.StringType(), True) for n in
                           ("customer_id", "email", "country", "updated_at")])


def silver_customers(raw: DataFrame) -> tuple[DataFrame, DataFrame]:
    normalized = (raw.select("customer_id", "email", "country", "updated_at")
                  .withColumn("customer_id", F.trim("customer_id"))
                  .withColumn("email", F.lower(F.trim("email")))
                  .withColumn("country", F.upper(F.trim("country")))
                  .withColumn("updated_at", F.try_to_timestamp("updated_at")))
    reason = (F.when(F.col("customer_id").isNull() | (F.col("customer_id") == ""), "missing_customer_id")
              .when(F.col("updated_at").isNull(), "invalid_timestamp")
              .when(F.col("country").isNull() | ~F.col("country").rlike("^[A-Z]{2}$"), "invalid_country")
              .when(F.col("email").isNull() | ~F.col("email").rlike(r"^[^@\s]+@[^@\s]+\.[^@\s]+$"), "invalid_email"))
    classified = normalized.withColumn("rejection_reason", reason)
    invalid = classified.filter(F.col("rejection_reason").isNotNull())
    valid = classified.filter(F.col("rejection_reason").isNull()).drop("rejection_reason")
    # Deterministic tie break across different records with the same timestamp.
    window = Window.partitionBy("customer_id").orderBy(F.desc("updated_at"), F.asc("email"), F.asc("country"))
    ranked = valid.withColumn("rank", F.row_number().over(window))
    clean = ranked.filter(F.col("rank") == 1).drop("rank")
    duplicates = ranked.filter(F.col("rank") > 1).drop("rank").withColumn("rejection_reason", F.lit("duplicate"))
    return clean, invalid.unionByName(duplicates)


def gold_customers(silver: DataFrame) -> DataFrame:
    return silver.groupBy("country").agg(F.count("*").alias("customer_count"))
