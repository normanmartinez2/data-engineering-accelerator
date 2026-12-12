"""Strict declarative graph. No eval, dynamic imports, cloud writes or arbitrary SQL."""
import re
from scripts import profile_registry as registry, capabilities

OPS={'scd1': {'incremental_batch','scd_type_1'}, 'scd2': {'incremental_batch','scd_type_2'},
     'upsert': {'incremental_batch','keyed_upsert'}, 'aggregate': {'multi_pipeline','historical_join'}}
IDENT=r'[a-z][a-z0-9_]{0,62}'
FIELDS={'id','operation','depends_on','source','key','event_time','columns','column_types','lookups','dimension','fact','join_key','group_by','amount'}
RESERVED={'valid_from','valid_to','is_current','last_event','revenue_minor','order_count'}


def name(v):
    if not isinstance(v,str) or not re.fullmatch(IDENT,v): raise ValueError(f'Invalid identifier: {v!r}')
    return v


def fields(v):
    if not isinstance(v,list) or not v or len(v)!=len(set(v)): raise ValueError('Expected unique nonempty column list')
    return [name(x) for x in v]


def compile_plan(doc):
    if not isinstance(doc,dict) or set(doc)!={'schema_version','pipelines'} or type(doc['schema_version']) is not int or doc['schema_version']!=1: raise ValueError('Invalid pipeline manifest')
    records=doc['pipelines']
    if not isinstance(records,list) or not records or len(records)>32: raise ValueError('Expected 1–32 pipelines')
    nodes={}
    for r in records:
        if not isinstance(r,dict) or set(r)-FIELDS: raise ValueError('Unknown pipeline fields')
        pid=name(r.get('id')); op=r.get('operation'); deps=r.get('depends_on')
        if pid in nodes or op not in OPS or not isinstance(deps,list) or len(deps)!=len(set(deps)): raise ValueError('Duplicate pipeline, unknown operation or invalid dependencies')
        for d in deps: name(d)
        if op=='aggregate':
            if set(r)!={'id','operation','depends_on','dimension','fact','join_key','group_by','amount'}: raise ValueError('Invalid aggregate fields')
            for k in ('dimension','fact','join_key','group_by','amount'): name(r[k])
            if r['group_by'] in RESERVED: raise ValueError('Reserved aggregate output name')
            if set(deps)!={r['dimension'],r['fact']} or len(deps)!=2: raise ValueError('Aggregate must depend on its distinct dimension and fact')
        else:
            if set(r)-{'lookups'}!={'id','operation','depends_on','source','key','event_time','columns','column_types'}: raise ValueError('Invalid source pipeline fields')
            name(r['source']); name(r['key']); name(r['event_time']); cols=fields(r['columns'])
            if r['key']==r['event_time'] or not {r['key'],r['event_time']}<=set(cols) or RESERVED & set(cols): raise ValueError('Invalid key, event time or reserved columns')
            if not isinstance(r['column_types'],dict) or set(r['column_types'])!=set(cols) or any(t not in ('string','integer') for t in r['column_types'].values()) or r['column_types'][r['key']]!='string' or r['column_types'][r['event_time']]!='string': raise ValueError('Invalid column types')
            if 'lookups' in r and (op!='upsert' or not isinstance(r['lookups'],dict) or not set(r['lookups'])<=set(deps)): raise ValueError('Invalid lookup definitions')
            if op=='scd2' and len(cols)<3: raise ValueError('SCD2 needs tracked attributes')
        nodes[pid]=r
    for r in nodes.values():
        if not set(r['depends_on'])<=set(nodes): raise ValueError('Unknown dependency')
        for dim_id,col in r.get('lookups',{}).items():
            dim=nodes[dim_id]
            if dim['operation']!='scd1' or col not in r['columns'] or r['column_types'][col]!='string': raise ValueError('Invalid SCD1 lookup')
        if r['operation']=='aggregate':
            dim,fact=nodes[r['dimension']],nodes[r['fact']]
            if dim['operation']!='scd2' or fact['operation']!='upsert' or dim['key']!=r['join_key'] or r['join_key'] not in fact['columns'] or r['group_by'] not in dim['columns'] or r['amount'] not in fact['columns']:
                raise ValueError('Aggregate needs compatible SCD2 dimension and upsert fact')
            if dim['column_types'][r['group_by']]!='string' or fact['column_types'][r['join_key']]!='string' or fact['column_types'][r['amount']]!='integer': raise ValueError('Aggregate type mismatch')
    pending=set(nodes); order=[]
    while pending:
        ready=sorted(n for n in pending if set(nodes[n]['depends_on'])<=set(order))
        if not ready: raise ValueError('Cyclic pipeline dependencies')
        order.extend(ready);pending.difference_update(ready)
    required={'multi_pipeline'} if len(nodes)>1 else set()
    for r in nodes.values(): required |= OPS[r['operation']]
    return {'order':order,'nodes':nodes,'required_capabilities':sorted(required)}


def assess(root,profile_id,compiled):
    return capabilities.assess(root,profile_id,{k:'required' for k in compiled['required_capabilities']})
