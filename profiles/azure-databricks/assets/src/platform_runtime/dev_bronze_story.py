"""RC3 synthetic one-story DEV reference; no import-time Spark or cloud execution.
A dedicated managed Delta snapshot, not an incremental ingestion engine.
"""
from datetime import datetime, timezone
import re

FIELDS=('customer_id','email','country','updated_at')
TARGET='rc3_bronze_customers'


def parameters(catalog,batch_id,ingested_at,confirm_synthetic):
    if not isinstance(catalog,str) or not re.fullmatch(r'dea_[a-z][a-z0-9_]{2,40}_dev',catalog):
        raise ValueError('Dedicated DEV catalog required; UAT/PROD not supported')
    if not isinstance(batch_id,str) or not re.fullmatch(r'[A-Za-z0-9_-]{1,64}',batch_id):
        raise ValueError('Stable, reviewed batch ID required')
    if confirm_synthetic!='yes':raise ValueError('Use only reviewed synthetic input for this example')
    t=datetime.fromisoformat(ingested_at.replace('Z','+00:00'))
    if t.tzinfo is None:raise ValueError('Timezone-aware ingestion timestamp required')
    return f'/Volumes/{catalog}/landing/input/customers.csv',f'{catalog}.bronze.{TARGET}',t.astimezone(timezone.utc)


def read_rows(spark,source):
    from pyspark.sql import types as T
    schema=T.StructType([T.StructField(n,T.StringType(),True) for n in FIELDS])
    return (spark.read.schema(schema).option('header','true').option('enforceSchema','false')
            .option('mode','FAILFAST').option('ignoreLeadingWhiteSpace','false')
            .option('ignoreTrailingWhiteSpace','false').csv(source))


def with_audit(df,source,batch_id,ingested_at):
    from pyspark.sql import functions as F
    return (df.select(*FIELDS).withColumn('_batch_id',F.lit(batch_id))
            .withColumn('_source_file',F.lit(source)).withColumn('_ingested_at',F.lit(ingested_at)))


def run(spark,catalog,batch_id,ingested_at,confirm_synthetic):
    source,target,t=parameters(catalog,batch_id,ingested_at,confirm_synthetic)
    spark.conf.set('spark.sql.session.timeZone','UTC')
    # Persist a stable input for the example. Operator must freeze source during the run.
    raw=read_rows(spark,source).persist()
    try:
        count=raw.count()
        if count!=6:raise ValueError('Expected the six-row approved synthetic Customers fixture')
        data=with_audit(raw,source,batch_id,t)
        if spark.catalog.tableExists(target):
            detail=spark.sql(f'DESCRIBE DETAIL {target}').first()
            if detail['format']!='delta' or spark.catalog.getTable(target).tableType!='MANAGED':
                raise ValueError('Refusing to overwrite non-managed or non-Delta target')
            if [(x.name,x.dataType) for x in spark.table(target).schema]!=[(x.name,x.dataType) for x in data.schema]:
                raise ValueError('Target schema differs; review migration')
            # This dedicated sample table belongs to exactly one synthetic batch.
            if spark.table(target).filter(f"_batch_id IS NULL OR _batch_id <> '{batch_id}'").limit(1).count():
                raise ValueError('Refusing to overwrite a different batch')
            data.write.format('delta').mode('overwrite').saveAsTable(target)
        else:
            data.write.format('delta').mode('errorifexists').saveAsTable(target)
        output=spark.table(target).select(*data.columns)
        if output.count()!=count or output.exceptAll(data).limit(1).count() or data.exceptAll(output).limit(1).count():
            raise ValueError('Bronze reconciliation failed; inspect committed DEV data before retrying')
        return {'input_count':count,'output_count':count,'batch_id':batch_id,'target':target,'independent_acceptance':False}
    finally:raw.unpersist()
