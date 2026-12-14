"""Synthetic UC-001. Reuse original rule semantics; no AWS I/O."""
from pyspark.sql import DataFrame
from datalake.customers import silver_customers


def transform_customers(raw: DataFrame) -> tuple[DataFrame, DataFrame]:
    """Demo BR-001..005: normalize, validate, deterministic dedup and quarantine.

    The caller must set Spark session time zone UTC, as the baseline pipeline does.
    """
    return silver_customers(raw)
