"""Bounded reference projection writer: Delta MERGE per table, not a multi-table transaction.
Only called by the isolated local lab; reuse requires approved cloud design.
"""
from collections import Counter
import json
from pathlib import Path


def schema_for(node):
    from pyspark.sql import types as T
    if node['operation']=='aggregate':
        return T.StructType([T.StructField(node['group_by'],T.StringType(),False),T.StructField('order_count',T.LongType(),False),T.StructField('revenue_minor',T.LongType(),False)])
    cols=[T.StructField(k,T.StringType() if node['column_types'][k]=='string' else T.LongType(),False) for k in node['columns']]
    if node['operation']=='scd2': cols += [T.StructField('valid_from',T.StringType(),False),T.StructField('valid_to',T.StringType(),True),T.StructField('is_current',T.BooleanType(),False)]
    cols.append(T.StructField('last_event',T.StringType(),False))
    return T.StructType(cols)


def keys_for(node):
    if node['operation']=='aggregate': return [node['group_by']]
    return [node['key']]+(['valid_from'] if node['operation']=='scd2' else [])


def counter(rows): return Counter(json.dumps(r,sort_keys=True,separators=(',',':')) for r in rows)


def merge_projection(spark, destination, node, rows):
    from delta.tables import DeltaTable
    from pyspark.sql import functions as F
    path=Path(destination)
    if path.is_symlink(): raise ValueError('Symlink target refused')
    if not spark.sparkContext.master.startswith('local'): raise ValueError('Local reference only')
    schema=schema_for(node); keys=keys_for(node)
    if len(rows)>100000 or len({tuple(r[k] for k in keys) for r in rows})!=len(rows): raise ValueError('Invalid projection keys or size')
    source=spark.createDataFrame(rows,schema)
    if not path.exists():
        source.write.format('delta').mode('errorifexists').save(str(path))
    else:
        if not DeltaTable.isDeltaTable(spark,str(path)): raise ValueError('Existing non-Delta target')
        target=DeltaTable.forPath(spark,str(path)); old=target.toDF()
        if [(f.name,f.dataType) for f in old.schema]!=[(f.name,f.dataType) for f in schema]: raise ValueError('Delta schema mismatch')
        if old.groupBy(*keys).count().filter(F.col('count')>1).limit(1).count(): raise ValueError('Duplicate target key')
        if old.count()>100000: raise ValueError('Target exceeds bounded reference limit')
        existing=counter([r.asDict() for r in old.collect()]); desired=counter(rows)
        if existing!=desired:
            condition=' AND '.join(f't.`{k}` = s.`{k}`' for k in keys)
            change=' OR '.join(f'NOT (t.`{c}` <=> s.`{c}`)' for c in source.columns if c not in keys)
            merge=target.alias('t').merge(source.alias('s'),condition)
            if change: merge=merge.whenMatchedUpdateAll(condition=change)
            merge=merge.whenNotMatchedInsertAll()
            # Gold is the complete authoritative aggregate for this dedicated lab, not a partial source.
            if node['operation']=='aggregate': merge=merge.whenNotMatchedBySourceDelete()
            merge.execute()
    target=DeltaTable.forPath(spark,str(path)); version=int(target.history(1).first()['version'])
    actual=spark.read.format('delta').option('versionAsOf',version).load(str(path))
    if [(f.name,f.dataType) for f in actual.schema]!=[(f.name,f.dataType) for f in schema] or counter([r.asDict() for r in actual.limit(100001).collect()])!=counter(rows): raise ValueError('Physical Delta projection does not match local state')
    return version
