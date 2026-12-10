"""Spark tests must run in Java 17 / Python 3.11 CI before release."""
import pytest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def fixture_data(spark):
    from datalake.customers import RAW_SCHEMA
    return spark.read.option('header',True).schema(RAW_SCHEMA).csv((ROOT/'data/samples/customers.csv').as_uri())


def test_customer_rules_and_sql_equivalence(spark):
    from datalake.transformations.customer_analytics import transform_customers
    from datalake.customers import gold_customers
    from datalake.sql_executor import execute_sql
    raw=fixture_data(spark)
    clean,rejected=transform_customers(raw)
    assert clean.count()==3 and rejected.count()==3
    assert clean.filter("customer_id='C001'").first().email=='alice.new@example.com'
    assert {r.rejection_reason for r in rejected.select('rejection_reason').collect()}=={'duplicate','invalid_email','missing_customer_id'}
    gold=execute_sql(spark,'gold/customer_counts.sql',{'customers':clean})
    assert {r.country:r.customer_count for r in gold.collect()}=={'ES':2,'UY':1}
    assert sorted(gold.collect())==sorted(gold_customers(clean).collect())
    assert not spark.catalog.tableExists('customers')


def test_deterministic_tie_and_invalid_timestamp(spark):
    from datalake.transformations.customer_analytics import transform_customers
    from datalake.customers import RAW_SCHEMA
    rows=[(' A ',' Z@X.TEST ','es','2025-01-01'),('A','a@x.test','uy','2025-01-01'),('B','b@x.test','ES','not a date'),(None,'wrong','x','bad')]
    raw=spark.createDataFrame(rows,RAW_SCHEMA)
    clean,rejected=transform_customers(raw)
    assert clean.count()==1 and clean.first().email=='a@x.test'
    assert {r.rejection_reason for r in rejected.collect()}=={'duplicate','invalid_timestamp','missing_customer_id'}


def test_profile_spark_and_schema(spark):
    from datalake.profiling import profile_spark
    from datalake.transformation_validation import compare_schema
    from datalake.customers import RAW_SCHEMA
    df=spark.createDataFrame([('A',None,'ES','2025-01-01'),('B',' ','UY','2025-01-02')],RAW_SCHEMA)
    p=profile_spark(df,columns=['email','country'])
    assert p['rows']==2 and p['columns']['email']['nulls']==1 and p['columns']['email']['blank_strings']==1
    assert compare_schema(df,[(n,'string',True) for n in RAW_SCHEMA.names])['passed']


def test_sql_refuses_invalid_name_and_collision(spark):
    from datalake.sql_executor import execute_sql
    df=spark.range(1)
    with pytest.raises(KeyError): execute_sql(spark,'missing.sql',{'customers':df})
    with pytest.raises(ValueError): execute_sql(spark,'gold/customer_counts.sql',{'bad name':df})
    df.createTempView('customers')
    try:
        with pytest.raises(ValueError): execute_sql(spark,'gold/customer_counts.sql',{'customers':df})
        assert spark.catalog.tableExists('customers')
    finally: spark.catalog.dropTempView('customers')


def test_actual_customer_validation(spark):
    from datalake.transformations.customer_analytics import transform_customers
    from datalake.sql_executor import execute_sql
    from datalake.transformation_validation import validate_customer_frames
    raw=fixture_data(spark); clean,rejected=transform_customers(raw)
    gold=execute_sql(spark,'gold/customer_counts.sql',{'customers':clean})
    assert validate_customer_frames(raw,clean,rejected,gold,expected_gold={'ES':2,'UY':1})['passed']
    assert not validate_customer_frames(raw,clean,rejected,gold,expected_gold={'ES':1,'UY':2})['passed']
