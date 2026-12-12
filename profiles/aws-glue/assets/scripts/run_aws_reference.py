"""Local Spark/Parquet parity workload. Existing Glue Customers deployment is unchanged.
No cloud IO. This is separate from the human/Claude-generated certification exercise.
"""
import argparse
import json
import os
from pathlib import Path
from scripts import profile_registry as registry
from scripts.evidence.contracts import CUSTOMER, ORDER, SCHEMAS
from scripts.evidence.validator import validate_pair

ROOT = Path(__file__).resolve().parents[1]


def run(destination):
    registry.require_active(ROOT, 'aws-glue')
    dest = Path(destination).absolute()
    if dest.exists() or dest.is_symlink() or not dest.parent.is_dir() or dest.resolve().is_relative_to(ROOT):
        raise ValueError('Use a new directory outside the selected repository')
    if any(os.getenv(k) for k in ('SPARK_REMOTE', 'DATABRICKS_RUNTIME_VERSION', 'FABRIC_RUNTIME_VERSION')):
        raise ValueError('Only isolated local Spark is supported')
    try:
        import pyarrow  # noqa: F401; independent reader is mandatory
        from pyspark.sql import SparkSession, types as T
        from platform_runtime.order_transformations import transform_orders, revenue_by_country
    except ImportError as exc:
        raise RuntimeError('Install PySpark and PyArrow before running the Parquet parity lab') from exc
    spark = (SparkSession.builder.master('local[2]').appName('dea-aws-parquet-parity')
             .config('spark.ui.enabled', 'false').config('spark.sql.session.timeZone', 'UTC')
             .config('spark.sql.ansi.enabled', 'true').config('spark.sql.shuffle.partitions', '2')
             .config('spark.sql.parquet.outputTimestampType', 'TIMESTAMP_MICROS').getOrCreate())
    try:
        if not spark.sparkContext.master.startswith('local'):
            raise ValueError('Local Spark required')
        dest.mkdir(exist_ok=False)
        customers = ROOT/'data/samples/customers.csv'
        orders = ROOT/'data/samples/claude-certification/orders.csv'
        def read(path, fields):
            schema = T.StructType([T.StructField(n, T.StringType(), True) for n in fields])
            return (spark.read.schema(schema).option('header', 'true').option('mode', 'FAILFAST')
                    .option('enforceSchema', 'false').option('ignoreLeadingWhiteSpace', 'false')
                    .option('ignoreTrailingWhiteSpace', 'false').csv(path.as_uri()))
        for attempt in ('first','replay'):
            target = dest/attempt
            target.mkdir()
            c,o = read(customers,CUSTOMER),read(orders,ORDER)
            c.write.mode('errorifexists').parquet((target/'bronze_customers').as_uri())
            o.write.mode('errorifexists').parquet((target/'bronze_orders').as_uri())
            silver, quarantine = transform_orders(spark.read.parquet((target/'bronze_customers').as_uri()),
                                                  spark.read.parquet((target/'bronze_orders').as_uri()))
            silver.write.mode('errorifexists').parquet((target/'silver_orders').as_uri())
            quarantine.write.mode('errorifexists').parquet((target/'quarantine_orders').as_uri())
            revenue_by_country(spark.read.parquet((target/'silver_orders').as_uri())).write.mode('errorifexists').parquet((target/'gold_revenue').as_uri())
        report = validate_pair(dest/'first',dest/'replay',customers,orders)
        report.update(local_parquet_data_checks_passed=True,cloud_runtime_certified=False)
        with (dest/'validation.json').open('x',encoding='utf-8') as f:
            json.dump(report,f,indent=2);f.write('\n')
        return report
    finally:
        spark.stop()


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--destination',required=True)
    a=p.parse_args()
    try: print(json.dumps(run(a.destination),indent=2))
    except (ValueError,RuntimeError,OSError) as exc: p.exit(2,f'Parquet parity lab blocked: {exc}\n')

if __name__=='__main__': main()
