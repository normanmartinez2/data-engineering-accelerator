# Databricks notebook source
# MAGIC %md
# MAGIC # Independent QA — RC3 synthetic Customers Bronze
# MAGIC Use a separate read-only QA identity. No import of candidate logic. No data writes.
# MAGIC Run after each candidate execution; compare `logical_sha256` across replay runs.

# COMMAND ----------

import hashlib
import json
import re
from datetime import datetime, timezone
from pyspark.sql import functions as F, types as T

dbutils.widgets.text('catalog', '')
dbutils.widgets.text('batch_id', '')
dbutils.widgets.text('ingested_at', '')
dbutils.widgets.text('confirm_synthetic', 'no')
catalog=dbutils.widgets.get('catalog')
batch_id=dbutils.widgets.get('batch_id')
if not re.fullmatch(r'dea_[a-z][a-z0-9_]{2,40}_dev',catalog) or not re.fullmatch(r'[A-Za-z0-9_-]{1,64}',batch_id) or dbutils.widgets.get('confirm_synthetic')!='yes':
    raise ValueError('Dedicated DEV synthetic QA only')
expected_time=datetime.fromisoformat(dbutils.widgets.get('ingested_at').replace('Z','+00:00'))
if expected_time.tzinfo is None:raise ValueError('Timezone-aware timestamp required')
expected_time=expected_time.astimezone(timezone.utc)
spark.conf.set('spark.sql.session.timeZone','UTC')
source=f'/Volumes/{catalog}/landing/input/customers.csv'
target=f'{catalog}.bronze.rc3_bronze_customers'
fields=['customer_id','email','country','updated_at']
expected_schema=T.StructType([T.StructField(n,T.StringType(),True) for n in fields])
# Independent physical read of approved input and output.
raw=(spark.read.schema(expected_schema).option('header','true').option('enforceSchema','false')
     .option('mode','FAILFAST').option('ignoreLeadingWhiteSpace','false').option('ignoreTrailingWhiteSpace','false').csv(source))
out=spark.table(target)
actual_types=[(f.name,f.dataType.simpleString()) for f in out.schema]
required_types=[(n,'string') for n in fields]+[('_batch_id','string'),('_source_file','string'),('_ingested_at','timestamp')]
assert actual_types==required_types, 'Unexpected Bronze schema'
assert spark.sql(f'DESCRIBE DETAIL {target}').first()['format']=='delta', 'Target not Delta'
assert raw.count()==out.count()==6, 'Expected exactly six synthetic rows'
assert raw.exceptAll(out.select(*fields)).count()==out.select(*fields).exceptAll(raw).count()==0, 'Physical rows differ'
invalid=out.filter(~F.col('_batch_id').eqNullSafe(F.lit(batch_id)) | ~F.col('_source_file').eqNullSafe(F.lit(source)) | ~F.col('_ingested_at').eqNullSafe(F.lit(expected_time)))
assert invalid.count()==0, 'Audit metadata mismatch'
# The fixture is synthetic and bounded to six records. Emit only its logical digest, not raw records.
records=sorted(out.select(*[F.col(n).cast('string').alias(n) for n,_ in required_types]).toJSON().collect())
logical=hashlib.sha256(json.dumps(records,separators=(',',':'),ensure_ascii=True).encode()).hexdigest()
print(json.dumps({'dataset':target,'input_count':6,'output_count':6,'schema_matches':True,'records_match':True,'audit_fields_match':True,'logical_sha256':logical,'human_approval_granted':False},indent=2))
