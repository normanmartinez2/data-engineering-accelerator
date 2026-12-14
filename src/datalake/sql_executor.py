"""Run reviewed static SQL bundled at build time without interpolating input."""
import re
from datalake.sql_bundle import SQL_ASSETS


def execute_sql(spark, asset: str, inputs):
    """Inputs are trusted DataFrames, not interpolated into SQL strings.

    The SQL asset is reviewed source code, not user-supplied SQL. Use a fresh session or non-conflicting view names. Not a security sandbox;
    only reviewed static SELECT assets should be packaged.
    """
    if asset not in SQL_ASSETS:
        raise KeyError(f"unknown bundled SQL asset: {asset}")
    if not inputs or any(not isinstance(name, str) or not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", name) for name in inputs):
        raise ValueError("valid temporary view identifiers required")
    # DataFrames belong to their original SparkSession; avoid shadowing existing views.
    if any(spark.catalog.tableExists(name) for name in inputs):
        raise ValueError("input name already exists in Spark catalog; choose a fresh session")
    created = []
    try:
        for name, df in inputs.items():
            df.createTempView(name)
            created.append(name)
        result = spark.sql(SQL_ASSETS[asset])
        # Spark classic resolves the analyzed plan before dropping temporary names.
        _ = result.schema
        return result
    finally:
        for name in created:
            spark.catalog.dropTempView(name)
