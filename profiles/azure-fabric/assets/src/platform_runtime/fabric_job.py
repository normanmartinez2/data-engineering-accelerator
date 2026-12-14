"""Synthetic Fabric snapshot workload. Explicit OneLake paths, no implicit lakehouse."""
from uuid import UUID

STAGES = ('bronze', 'silver', 'gold')
TABLES = ('bronze_customers','bronze_orders','silver_orders','quarantine_orders','gold_revenue')

def guid(value):
    if not isinstance(value, str) or str(UUID(value)) != value.lower() or UUID(value).int == 0:
        raise ValueError('Expected nonzero canonical GUID')
    return value.lower()

def onelake_root(workspace_id, lakehouse_id):
    return f'abfss://{guid(workspace_id)}@onelake.dfs.fabric.microsoft.com/{guid(lakehouse_id)}'

def table_path(root, name):
    if name not in TABLES:
        raise ValueError('Unexpected reference table')
    return f'{root}/Tables/{name}'

def execute(spark, stage, workspace_id, lakehouse_id, target, confirm_synthetic):
    if target not in ('dev','uat') or confirm_synthetic != 'yes' or stage not in STAGES:
        raise ValueError('Dedicated DEV/UAT synthetic workload only')
    root = onelake_root(workspace_id,lakehouse_id)
    from pyspark.sql import types as T
    from delta.tables import DeltaTable
    # The build inlines these functions in the Fabric notebook; local imports are retained in source.
    from platform_runtime.order_transformations import CUSTOMER_FIELDS, ORDER_FIELDS, transform_orders, revenue_by_country
    spark.conf.set('spark.sql.session.timeZone','UTC')
    spark.conf.set('spark.sql.ansi.enabled','true')
    def read_csv(name, fields):
        schema=T.StructType([T.StructField(c,T.StringType(),True) for c in fields])
        return (spark.read.schema(schema).option('header','true').option('enforceSchema','false')
                .option('mode','FAILFAST').option('ignoreLeadingWhiteSpace','false')
                .option('ignoreTrailingWhiteSpace','false').csv(f'{root}/Files/dea_reference/{name}.csv'))
    def read(name):
        return spark.read.format('delta').load(table_path(root,name))
    def write(name, df):
        path=table_path(root,name)
        # Hadoop filesystem existence check prevents overwriting a non-Delta directory.
        jp=spark._jvm.org.apache.hadoop.fs.Path(path)
        fs=jp.getFileSystem(spark._jsc.hadoopConfiguration())
        if fs.exists(jp):
            if not DeltaTable.isDeltaTable(spark,path):
                raise ValueError(f'Existing non-Delta destination: {name}')
            if [(x.name,x.dataType) for x in read(name).schema] != [(x.name,x.dataType) for x in df.schema]:
                raise ValueError(f'Schema mismatch: {name}')
            df.write.format('delta').mode('overwrite').save(path)
        else:
            df.write.format('delta').mode('errorifexists').save(path)
    if stage=='bronze':
        write('bronze_customers',read_csv('customers',CUSTOMER_FIELDS))
        write('bronze_orders',read_csv('orders',ORDER_FIELDS))
    elif stage=='silver':
        silver,quarantine=transform_orders(read('bronze_customers'),read('bronze_orders'))
        write('silver_orders',silver)
        write('quarantine_orders',quarantine)
    else:
        write('gold_revenue',revenue_by_country(read('silver_orders')))
    print(f'Fabric stage completed: {stage}; no acceptance implied')
