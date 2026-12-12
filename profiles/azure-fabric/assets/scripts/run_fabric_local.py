"""Local-only Delta reference lab. Writes only a new local directory; no cloud credentials or API.
Run in a fresh Python process to allow Delta JAR resolution before Spark starts.
"""
import argparse
import json
from pathlib import Path
from datetime import datetime
import sys
from scripts import profile_registry as registry

ROOT=Path(__file__).resolve().parents[1]


def run(destination):
    registry.require_active(ROOT, 'azure-fabric')
    dest=Path(destination).expanduser().resolve()
    if dest.exists() or dest.is_symlink() or not dest.parent.is_dir():
        raise ValueError('Destination must be new with an existing parent directory')
    # Prevent writes to source or protected folders; only outside repo or data/local inside.
    if dest.is_relative_to(ROOT) and not dest.is_relative_to(ROOT/'data/local'):
        raise ValueError('Choose an external local directory or a new data/local child')
    try:
        from delta import configure_spark_with_delta_pip
        from pyspark.sql import SparkSession,types as T,functions as F
    except ImportError as exc:
        raise RuntimeError('Install the profile requirements and Spark before running Delta lab') from exc
    from scripts.evidence.contracts import SCHEMAS,CUSTOMER,ORDER
    from scripts.evidence.oracle import expected_rows,load_csv,summary
    from scripts.evidence.validator import check_rows
    from scripts.certification_evidence import EXPECTED,verify_summary
    from platform_runtime.order_transformations import transform_orders,revenue_by_country
    import os
    if os.environ.get('SPARK_REMOTE') or os.environ.get('DATABRICKS_RUNTIME_VERSION') or os.environ.get('FABRIC_RUNTIME_VERSION'):
        raise ValueError('This runner requires isolated local Spark, not a remote/managed session')
    spark=configure_spark_with_delta_pip(SparkSession.builder.master('local[2]').appName('dea-fabric-local-delta')
      .config('spark.ui.enabled','false').config('spark.sql.extensions','io.delta.sql.DeltaSparkSessionExtension')
      .config('spark.sql.catalog.spark_catalog','org.apache.spark.sql.delta.catalog.DeltaCatalog')
      .config('spark.sql.session.timeZone','UTC').config('spark.sql.ansi.enabled','true')
      .config('spark.sql.shuffle.partitions','2').config('spark.databricks.delta.snapshotPartitions','2')).getOrCreate()
    try:
        if not spark.sparkContext.master.startswith('local'):
            raise ValueError('Local Spark required')
        dest.mkdir(exist_ok=False)
        customers=ROOT/'data/samples/customers.csv'; orders=ROOT/'data/samples/claude-certification/orders.csv'
        def read(path,fields):
            schema=T.StructType([T.StructField(n,T.StringType(),True) for n in fields])
            return spark.read.schema(schema).option('header','true').option('mode','FAILFAST').option('enforceSchema','false').csv(str(path))
        c,o=read(customers,CUSTOMER),read(orders,ORDER)
        expected=expected_rows(load_csv(customers,CUSTOMER),load_csv(orders,ORDER));fixed=json.loads(EXPECTED.read_text())
        verify_summary(summary(expected),fixed)
        reports=[]
        from delta.tables import DeltaTable
        for iteration in range(2):
            s,q=transform_orders(c,o);g=revenue_by_country(s)
            frames=dict(bronze_customers=c,bronze_orders=o,silver_orders=s,quarantine_orders=q,gold_revenue=g)
            actual={};versions={}
            # Write all datasets, then re-read their transaction-log snapshots independently.
            for name,df in frames.items():
                path=str(dest/name);df.write.format('delta').mode('overwrite').save(path)
            for name in frames:
                path=str(dest/name)
                versions[name]=int(DeltaTable.forPath(spark,path).history(1).first()['version'])
                result=spark.read.format('delta').option('versionAsOf',versions[name]).load(path)
                types={'string':'string','decimal18_2':'decimal(18,2)','utc_timestamp':'timestamp','int64':'bigint'}
                if {f.name:f.dataType.simpleString() for f in result.schema}!={k:types[v] for k,v in SCHEMAS[name].items()}:
                    raise ValueError(f'Schema mismatch: {name}')
                if SCHEMAS[name].get('updated_at')=='utc_timestamp':
                    result=result.withColumn('updated_at',F.date_format('updated_at',"yyyy-MM-dd'T'HH:mm:ss.SSSSSS'Z'"))
                rows=[r.asDict() for r in result.limit(10001).collect()]
                if len(rows)>10000: raise ValueError('Synthetic row bound exceeded')
                if name=='silver_orders':
                    for row in rows: row['updated_at']=datetime.fromisoformat(row['updated_at'].replace('Z','+00:00'))
                actual[name]=rows
            observed=check_rows(actual,expected);verify_summary(observed,fixed)
            reports.append({'iteration':iteration+1,'delta_versions':versions,'summary':observed})
        if any(reports[1]['delta_versions'][name]<=reports[0]['delta_versions'][name] for name in SCHEMAS):
            raise ValueError('Replay must produce a later committed Delta version per table')
        report={'local_delta_data_checks_passed':True,'logical_replay_matches':True,'runs':reports,'cloud_runtime_certified':False,'assistant_execution_verified':False,'approval_granted':False}
        with (dest/'validation.json').open('x',encoding='utf-8') as f: json.dump(report,f,indent=2);f.write('\n')
        print(json.dumps(report,indent=2)); return report
    finally: spark.stop()


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--destination',required=True);a=parser.parse_args()
    try: run(a.destination)
    except (ValueError,RuntimeError,OSError) as exc: parser.exit(2,f'Local Delta lab failed: {exc}\n')
if __name__=='__main__': main()
