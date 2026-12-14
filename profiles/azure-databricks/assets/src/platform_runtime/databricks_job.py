"""Lakeflow Jobs tasks for a dedicated synthetic reference catalog; never on import.
Snapshot replay, not CDC or production incremental delivery. No QA oracle in candidate.
"""
import argparse
import re

STAGES = ('bronze', 'silver', 'gold')
TABLES = {'bronze_customers': 'bronze', 'bronze_orders': 'bronze', 'silver_orders': 'silver', 'quarantine_orders': 'quarantine', 'gold_revenue': 'gold'}


def validate_catalog(catalog):
    # Only dedicated DEV/UAT demo catalogs; never arbitrary or production catalogs.
    if not re.fullmatch(r'dea_[a-z][a-z0-9_]{2,40}_(?:dev|uat)', catalog):
        raise ValueError('Use a dedicated dea_<project>_dev or _uat reference catalog')
    return catalog


def table(catalog, name):
    return f'{validate_catalog(catalog)}.{TABLES[name]}.{name}'


def landing(catalog):
    return f'/Volumes/{validate_catalog(catalog)}/landing/input'


def execute(spark, stage, catalog):
    from pyspark.sql import types as T
    from platform_runtime.order_transformations import CUSTOMER_FIELDS, ORDER_FIELDS, transform_orders, revenue_by_country
    validate_catalog(catalog)
    if stage not in STAGES:
        raise ValueError('Unknown stage')
    spark.conf.set('spark.sql.session.timeZone', 'UTC')
    spark.conf.set('spark.sql.ansi.enabled', 'true')
    def read_csv(name, fields):
        schema = T.StructType([T.StructField(c, T.StringType(), True) for c in fields])
        return (spark.read.schema(schema).option('header', 'true').option('enforceSchema', 'false')
                .option('mode', 'FAILFAST').option('ignoreLeadingWhiteSpace', 'false')
                .option('ignoreTrailingWhiteSpace', 'false').csv(f'{landing(catalog)}/{name}.csv'))
    def read(name):
        return spark.table(table(catalog, name))
    def write(name, df):
        # Never change schema on replay; explicit schema changes require reviewed migration.
        target = table(catalog, name)
        if spark.catalog.tableExists(target):
            detail = spark.sql(f'DESCRIBE DETAIL {target}').first()
            if detail['format'] != 'delta' or spark.catalog.getTable(target).tableType != 'MANAGED':
                raise ValueError('Refusing to overwrite non-managed or non-Delta table')
            actual = [(x.name, x.dataType) for x in spark.table(target).schema]
            if actual != [(x.name, x.dataType) for x in df.schema]:
                raise ValueError(f'Schema mismatch for {target}')
        df.write.format('delta').mode('overwrite').saveAsTable(target)
    if stage == 'bronze':
        write('bronze_customers', read_csv('customers', CUSTOMER_FIELDS))
        write('bronze_orders', read_csv('orders', ORDER_FIELDS))
    elif stage == 'silver':
        silver, quarantine = transform_orders(read('bronze_customers'), read('bronze_orders'))
        write('silver_orders', silver)
        write('quarantine_orders', quarantine)
    else:
        revenue = revenue_by_country(read('silver_orders'))
        write('gold_revenue', revenue)
    print(f'Reference stage completed: {stage}; no acceptance or gate approval implied.')


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--stage', choices=STAGES, required=True)
    parser.add_argument('--catalog', required=True)
    parser.add_argument('--target', choices=['dev','uat'], required=True)
    parser.add_argument('--confirm-synthetic', choices=['yes'], required=True)
    args = parser.parse_args(argv)
    validate_catalog(args.catalog)
    if not args.catalog.endswith('_'+args.target):
        raise ValueError('Catalog and bundle target do not match')
    from pyspark.sql import SparkSession
    execute(SparkSession.builder.getOrCreate(), args.stage, args.catalog)


if __name__ == '__main__':
    main()
