from copy import deepcopy
from pathlib import Path
import json,sqlite3
import pytest
from scripts import profile_registry as registry
from scripts.incremental.plan import compile_plan,assess
from scripts.incremental.engine import apply_batch
from scripts.delivery_mode import describe,selected
from scripts.run_incremental import read_batch
ROOT=Path(__file__).resolve().parents[2]
MANIFEST=registry._read(ROOT,'pipelines/examples/retail-incremental.yaml')
BATCHES=[read_batch(ROOT/f'data/samples/incremental/batch-{i}.json') for i in range(1,4)]

@pytest.fixture
def db():
    conn=sqlite3.connect(':memory:',isolation_level=None)
    yield conn;conn.close()

def test_dag():
    plan=compile_plan(MANIFEST)
    assert plan['order']==['dim_customer','dim_product','fact_orders','gold_country']
    assert set(plan['required_capabilities'])=={'incremental_batch','scd_type_1','scd_type_2','keyed_upsert','multi_pipeline','historical_join'}

@pytest.mark.parametrize('mutation',[ 'cycle','missing','duplicate','unknown','invalid-type','missing-lookup','bad-aggregate'])
def test_invalid_plan(mutation):
    m=deepcopy(MANIFEST);p=m['pipelines']
    if mutation=='cycle':p[0]['depends_on']=['gold_country']
    if mutation=='missing':p[0]['depends_on']=['absent']
    if mutation=='duplicate':p.append(deepcopy(p[0]))
    if mutation=='unknown':p[0]['operation']='shell'
    if mutation=='invalid-type':p[0]['column_types']['country']='float'
    if mutation=='missing-lookup':p[2]['lookups']={'absent':'product_id'}
    if mutation=='bad-aggregate':p[3]['amount']='country'
    with pytest.raises(ValueError):compile_plan(m)

def test_scd_incremental_replay(db):
    a,b,c=[apply_batch(db,MANIFEST,x) for x in BATCHES]
    assert a['watermark']==1 and c['watermark']==3
    hist=[x for x in c['state']['dim_customer'] if x['customer_id']=='C1']
    assert len(hist)==2 and hist[0]['country']=='ES' and hist[0]['valid_to']=='2026-02-01T00:00:00Z' and hist[0]['is_current'] is False
    assert hist[1]['country']=='FR' and hist[1]['valid_to'] is None and hist[1]['is_current'] and hist[1]['last_event']=='2026-03-01T00:00:00Z'
    assert c['state']['dim_product'][0]['category']=='Education' and len(c['state']['dim_product'])==1
    assert len(c['state']['fact_orders'])==3
    assert b['state']['gold_country']==[{'country':'ES','order_count':1,'revenue_minor':1250},{'country':'FR','order_count':1,'revenue_minor':750},{'country':'UY','order_count':1,'revenue_minor':2000}]
    assert c['state']['gold_country']==[{'country':'ES','order_count':1,'revenue_minor':1250},{'country':'FR','order_count':1,'revenue_minor':1000},{'country':'UY','order_count':1,'revenue_minor':2000}]
    replay=apply_batch(db,MANIFEST,BATCHES[2]); assert replay['replay'] and replay['state_hash']==c['state_hash']
    old=apply_batch(db,MANIFEST,BATCHES[0]); assert old['replay'] and old['watermark']==3 and old['state_hash']==c['state_hash']

@pytest.mark.parametrize('mutation',['sequence','modified-replay','late','conflict','unknown-customer','unknown-product','negative','schema','type','missing-source','manifest'])
def test_atomic_failure(db,mutation):
    first=apply_batch(db,MANIFEST,BATCHES[0]); m=deepcopy(MANIFEST); b=deepcopy(BATCHES[1]); sources=b['sources']
    if mutation=='sequence':b['sequence']=3
    if mutation=='modified-replay':b['sequence']=1
    if mutation=='late':sources['customers'][0]['event_time']='2025-01-01T00:00:00Z'
    if mutation=='conflict':sources['customers'].append(dict(sources['customers'][0],country='US'))
    if mutation=='unknown-customer':sources['orders'][0]['customer_id']='missing'
    if mutation=='unknown-product':sources['orders'][0]['product_id']='missing'
    if mutation=='negative':sources['orders'][0]['amount_minor']=-1
    if mutation=='schema':sources['orders'][0]['extra']='bad'
    if mutation=='type':sources['orders'][0]['amount_minor']='10'
    if mutation=='missing-source':del sources['orders']
    if mutation=='manifest':m['pipelines'][0]['columns'].reverse()
    with pytest.raises(ValueError): apply_batch(db,m,b)
    assert db.execute('select max(seq) from batches').fetchone()[0]==1
    assert apply_batch(db,MANIFEST,BATCHES[0])['state_hash']==first['state_hash']
    assert apply_batch(db,MANIFEST,BATCHES[1])['watermark']==2

def test_duplicate_exact_and_empty(db):
    b=deepcopy(BATCHES[0]); b['sources']['orders'].append(deepcopy(b['sources']['orders'][0]));r=apply_batch(db,MANIFEST,b)
    assert len(r['state']['fact_orders'])==2
    empty={'schema_version':1,'sequence':2,'sources':{k:[] for k in b['sources']}}
    assert apply_batch(db,MANIFEST,empty)['state_hash']==r['state_hash']

@pytest.mark.parametrize('mode',['lightweight','standard','enterprise'])
def test_modes(mode,tmp_path):
    d=describe(mode); assert [g for s in d['review_sessions'] for g in s['gates']]==list(registry.GATES)
    assert d['human_approval_required'] and not d['deployment_authorized']
    if registry.config(ROOT)['workspace']=='factory':
        from scripts.init_project import initialize
        dest=tmp_path/'project';initialize(ROOT,'mode-test','azure','fabric',dest,delivery_mode=mode)
        assert selected(dest)['mode']==mode
        assert registry._read(dest,'docs/project/gates.yaml')=={'gates':[]}

def test_capability_mapping():
    for pid in registry.available_ids(ROOT):
        r=assess(ROOT,pid,compile_plan(MANIFEST)); assert r['runtime_certified'] is False
        assert r['reference_coverage'] is True  # all four profiles include the bounded local engine
        from scripts import capabilities
        assert capabilities.assess(ROOT,pid,{'delta_merge':'required'})['reference_coverage']==(pid=='azure-databricks')


def test_persistent_state_and_tamper(tmp_path):
    from scripts.incremental.engine import open_state
    from scripts.inspect_incremental import inspect
    p=tmp_path/'state.sqlite';db=open_state(p);apply_batch(db,MANIFEST,BATCHES[0]);db.close()
    db=open_state(p);b=apply_batch(db,MANIFEST,BATCHES[1]);db.close()
    observed=inspect(p,True);assert observed['watermark']==2 and observed['rows']==b['state']
    db=open_state(p);db.execute("UPDATE projections SET payload='[]' WHERE pipeline='dim_customer'");db.close()
    with pytest.raises(ValueError,match='integrity'):inspect(p)
    db=open_state(p)
    with pytest.raises(ValueError,match='integrity'):apply_batch(db,MANIFEST,BATCHES[2])
    db.close()


def test_enterprise_narratives(tmp_path):
    from scripts.delivery_mode import gate_requirements
    d=tmp_path/'enterprise'
    if registry.config(ROOT)['workspace']=='factory':
        from scripts.init_project import initialize
        initialize(ROOT,'enterprise-demo','azure','databricks',d,delivery_mode='enterprise')
    else:
        import shutil
        shutil.copytree(ROOT,d,ignore=shutil.ignore_patterns('.venv','.git','__pycache__','.pytest_cache','dist','logs','local'))
        (d/'config/delivery-mode.yaml').write_text('schema_version: 1\nmode: enterprise\n')
    assert len(gate_requirements(d,'G2'))==3 and len(gate_requirements(d,'G6'))==4
    for n in ('hld.md','lld.md','security-review.md','operations-readiness.md'): (d/'docs/project'/n).write_text('Synthetic narrative placeholder, not approved')
    assert gate_requirements(d,'G6')==[]


def test_planner_cli():
    import subprocess,sys
    pid='azure-databricks' if registry.config(ROOT)['workspace']=='factory' else registry.active(ROOT)['id']
    proc=subprocess.run([sys.executable,'-m','scripts.pipeline_plan','--manifest','pipelines/examples/retail-incremental.yaml','--profile',pid,'--target','delta','--require-reference'],cwd=ROOT,text=True,capture_output=True)
    assert proc.returncode==(0 if pid=='azure-databricks' else 2),proc.stderr
    d=json.loads(proc.stdout); assert 'delta_merge' in d['required_capabilities'] and d['order'][-1]=='gold_country'
    assert d['assessment']['runtime_certified'] is False
