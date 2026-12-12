"""Execute all three synthetic microbatches locally, then replay each latest batch.
No workspace writes. Delta commits are per table; failed publication has no success receipt.
"""
import argparse,json,os
from pathlib import Path
from scripts import profile_registry as registry
from scripts.incremental.engine import open_state,apply_batch
from scripts.incremental.plan import compile_plan
from scripts.run_incremental import read_batch


def run(destination):
    root=registry.ROOT; registry.require_active(root,'azure-databricks')
    dest=Path(destination).expanduser().resolve()
    if dest.exists() or not dest.parent.is_dir() or (dest.is_relative_to(root) and not dest.is_relative_to(root/'data/local')): raise ValueError('Choose a new isolated local directory')
    if os.environ.get('SPARK_REMOTE') or os.environ.get('DATABRICKS_RUNTIME_VERSION'): raise ValueError('Local Spark only')
    try:
        from delta import configure_spark_with_delta_pip
        from pyspark.sql import SparkSession
        from platform_runtime.delta_merge import merge_projection
    except ImportError as e: raise RuntimeError('Install Spark and Delta profile dependencies') from e
    manifest=registry._read(root,'pipelines/examples/retail-incremental.yaml'); plan=compile_plan(manifest)
    spark=configure_spark_with_delta_pip(SparkSession.builder.master('local[2]').appName('dea-incremental-delta').config('spark.ui.enabled','false').config('spark.sql.extensions','io.delta.sql.DeltaSparkSessionExtension').config('spark.sql.catalog.spark_catalog','org.apache.spark.sql.delta.catalog.DeltaCatalog').config('spark.sql.shuffle.partitions','2').config('spark.databricks.delta.snapshotPartitions','2')).getOrCreate()
    try:
        if not spark.sparkContext.master.startswith('local'): raise ValueError('Local Spark only')
        dest.mkdir(exist_ok=False); db=open_state(dest/'state.sqlite'); evidence=[]
        try:
            for i in range(1,4):
                batch=read_batch(root/f'data/samples/incremental/batch-{i}.json'); first=apply_batch(db,manifest,batch)
                versions={pid:merge_projection(spark,dest/pid,plan['nodes'][pid],first['state'][pid]) for pid in plan['order']}
                replay=apply_batch(db,manifest,batch)
                versions2={pid:merge_projection(spark,dest/pid,plan['nodes'][pid],replay['state'][pid]) for pid in plan['order']}
                if versions!=versions2 or first['state_hash']!=replay['state_hash']: raise ValueError('Replay must not change Delta versions or state')
                evidence.append({'sequence':i,'versions':versions,'replay_versions':versions2,'state_hash':first['state_hash']})
            gold=first['state']['gold_country']; expected=[{'country':'ES','order_count':1,'revenue_minor':1250},{'country':'FR','order_count':1,'revenue_minor':1000},{'country':'UY','order_count':1,'revenue_minor':2000}]
            if gold!=expected: raise ValueError('Independent fixture totals differ')
            report={'local_delta_verified':True,'cloud_certified':False,'runs':evidence,'gold':gold}
            with (dest/'validation.json').open('x',encoding='utf-8') as f: json.dump(report,f,indent=2)
            return report
        finally: db.close()
    finally: spark.stop()


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--destination',required=True);a=p.parse_args()
    try: print(json.dumps(run(a.destination),indent=2))
    except (ValueError,OSError,RuntimeError) as e: p.exit(2,f'Incremental Delta lab failed: {e}\n')
if __name__=='__main__': main()
