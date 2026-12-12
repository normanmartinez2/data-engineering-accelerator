"""Portable Spark business logic for the synthetic Customer Order Analytics reference.
No cloud IO, no import of the independent acceptance oracle.
"""
from pyspark.sql import Window, functions as F
from datalake.customers import silver_customers

CUSTOMER_FIELDS = ('customer_id', 'email', 'country', 'updated_at')
ORDER_FIELDS = ('order_id', 'customer_id', 'amount', 'currency', 'updated_at')


def transform_orders(customers, orders):
    # The fixture contract requires explicit offsets and valid customer snapshots.
    offset = r'(?:Z|[+-][0-9]{2}:[0-9]{2})$'
    customers = customers.withColumn('updated_at', F.when(F.col('updated_at').rlike(offset), F.col('updated_at')))
    customer, _ = silver_customers(customers)
    raw = orders.select(*ORDER_FIELDS)
    enriched = (raw.withColumn('_ts', F.when(F.col('updated_at').rlike(offset), F.try_to_timestamp('updated_at')))
                .withColumn('_amount', F.expr('try_cast(amount as decimal(18,2))')))
    missing = (F.col('order_id').isNull() | (F.trim('order_id') == '') |
               F.col('customer_id').isNull() | (F.trim('customer_id') == ''))
    bad_amount = (F.col('amount').isNull() | ~F.col('amount').rlike(r'^[+-]?[0-9]+(?:\.[0-9]{1,2})?$') |
                  F.col('_amount').isNull() | (F.col('_amount') <= 0))
    reason = (F.when(missing, 'missing_id').when(F.col('_ts').isNull(), 'invalid_timestamp')
              .when(F.col('currency').isNull() | (F.col('currency') != 'EUR'), 'invalid_currency')
              .when(bad_amount, 'invalid_amount'))
    classified = enriched.withColumn('rejection_reason', reason)
    invalid = classified.filter(F.col('rejection_reason').isNotNull()).select(*ORDER_FIELDS, 'rejection_reason')
    valid = classified.filter(F.col('rejection_reason').isNull()).drop('rejection_reason')
    tie = [F.col(c).asc_nulls_first() for c in ORDER_FIELDS]
    ranking = Window.partitionBy('order_id').orderBy(F.desc('_ts'), F.asc('customer_id'), F.asc('_amount'), F.asc('currency'), *tie)
    ranked = valid.withColumn('_rank', F.row_number().over(ranking))
    duplicates = ranked.filter('_rank > 1').select(*ORDER_FIELDS).withColumn('rejection_reason', F.lit('duplicate'))
    joined = ranked.filter('_rank = 1').join(customer.select('customer_id', 'country'), 'customer_id', 'left')
    unknown = joined.filter(F.col('country').isNull()).select(*ORDER_FIELDS).withColumn('rejection_reason', F.lit('unknown_customer'))
    silver = joined.filter(F.col('country').isNotNull()).select('order_id', 'customer_id', F.col('_amount').alias('amount'), 'currency', F.col('_ts').alias('updated_at'), 'country')
    return silver, invalid.unionByName(duplicates).unionByName(unknown)


def revenue_by_country(silver):
    return silver.groupBy('country').agg(F.count('*').alias('order_count'), F.sum('amount').cast('decimal(18,2)').alias('revenue_eur'))
