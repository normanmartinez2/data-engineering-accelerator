"""Synthetic operator/transport fixtures. No cloud requests or real human approvals."""
from datetime import datetime, timezone, timedelta
from pathlib import Path
import shutil
import pytest
import yaml
from scripts import increment as inc, dev_run as broker, dev_adapters as adapter, profile_registry as registry
from scripts.context_plan import plan as context
from scripts.agent_guard import decision

ROOT=Path(__file__).resolve().parents[2]
I='INC-001-customers'; J='INC-002-orders'; SID='US-001'; REF='synthetic-revision'
UUID1='a0a0a0a0-bbbb-cccc-dddd-e1e1e1e1e1e1'; UUID2='dddddddd-9999-0000-1111-eeeeeeeeeeee'; UUID3='f2d65699-dd22-4889-980c-15226deb0e1b'
BINDINGS={
 'aws-glue':{'account_id':'123456789012','region':'eu-west-1','job_name':'dev-bronze'},
 'azure-databricks':{'host':'https://adb-123456.7.azuredatabricks.net','job_id':42},
 'azure-fabric':{'workspace_id':UUID1,'item_id':UUID2,'kind':'notebook'},
 'azure-native':{'subscription_id':UUID1,'resource_group':'dev-rg','factory':'dev-adf','pipeline':'dev-bronze'}}


def put(p,d): p.write_text(yaml.safe_dump(d,sort_keys=False),encoding='utf-8')
def now(): return datetime.now(timezone.utc).isoformat()
def edit(wp,n,fn):
    p=wp/(n+'.yaml'); d=inc.load(p); fn(d); put(p,d)


@pytest.fixture(scope='module')
def baseline(tmp_path_factory):
    dest=tmp_path_factory.mktemp('rc3-baseline')/'project'
    if registry.config(ROOT)['workspace']=='factory':
        from scripts.init_project import initialize
        initialize(ROOT,'rc3-test','azure','databricks',dest)
    else:
        shutil.copytree(ROOT,dest,ignore=shutil.ignore_patterns('.venv','.git','__pycache__','.pytest_cache','dist','logs','local'))
    return dest


@pytest.fixture
def project(tmp_path,baseline):
    dest=tmp_path/'project';shutil.copytree(baseline,dest)
    inc.create(dest,I,'Customers')
    return dest


def scope(root, *, levels=None):
    wp=inc.workpack(root,I); example=root/'docs/agentic/examples/synthetic-uc001'
    for p in example.glob('*.yaml'): shutil.copyfile(p,wp/p.name)
    for n in ('requirements','rules','datasets','mappings','pipelines','use-cases'):
        def approve(d,n=n):
            for v in d[n]:
                v['status']='approved'
                if n=='use-cases': v.update(approved_by='synthetic test reviewer',approved_at=now())
        edit(wp,n,approve)
    edit(wp,'stories',lambda d:d['stories'][0].update(status='ready'))
    put(wp/'gates.yaml',{'gates':[{'id':f'G{i}','status':'approved','reviewer':'synthetic test reviewer','decision_at':now(),'evidence_ref':'synthetic fixture only','scope':I} for i in range(4)]})
    for n in ('discovery-assessment','requirements-summary','architecture-review','implementation-plan','dependencies','definition-of-done-review','traceability-report','release-readiness','hld','lld','security-review','operations-readiness'):
        (wp/(n+'.md')).write_text('Synthetic test fixture; not a human decision',encoding='utf-8')
    src='src/datalake/transformations/customer_analytics.py'
    levels=levels or {'unit':['TC-001'],'dev-story':['TC-001'],'dev-pipeline':['TC-002'],'dev-use-case':['TC-003']}
    target='dev' if any(l.startswith('dev') for l in levels) else 'local'
    put(wp/'validation-plan.yaml',{'target':target,'reviewer':'synthetic reviewer','reviewed_at':now(),'uat_required':False,'uat_reason':'Synthetic fixture only','stories':{SID:{'artifacts':[src],'levels':levels,'replay_required':True}}})
    return wp,src


def authorize(root,wp,*,max_runs=8,spike=False):
    pid=registry.config(root)['profile']; f=root/'docs/project/foundation/environments.yaml'; d=inc.load(f)
    d['DEV']={'status':'ready','profile':pid,'reviewer':'synthetic reviewer','reviewed_at':now(),'readiness':{k:'synthetic reference' for k in ('identity','network','compute','source','target','cost')},'resources':{'bronze':{'binding':BINDINGS[pid],'sources':['dev synthetic input'],'targets':['dev synthetic output'],'deployment_ref':'synthetic reviewed definition'}}}
    put(f,d)
    put(wp/'dev-authorization.yaml',{'reviewer':'synthetic reviewer','reviewed_at':now(),'expires_at':(datetime.now(timezone.utc)+timedelta(days=1)).isoformat(),'max_runs':max_runs,'environment_sha256':inc.digest(f),'workloads':{'bronze':{'story':None if spike else SID,'levels':['spike'] if spike else ['dev-story','dev-pipeline','dev-use-case']}}})
    return f


def prepare(root,level='dev-story',story=SID): return broker.prepare(root,I,'bronze',level,story,REF)
def start(root,attempt='RUN-001',level='dev-story',submit=lambda *args: {'run_id':'synthetic-run-42','retry_after_seconds':0}):
    p=prepare(root,level);return broker.start(root,I,'bronze',level,SID,attempt,broker.sha(p),REF,submit=submit)


def test_independent_workpacks(project):
    p=inc.workpack(project,I);inc.create(project,J,'Orders',[I]);q=inc.workpack(project,J)
    edit(p,'gates',lambda d:d['gates'].append({'id':'G0','status':'approved'}))
    assert inc.records(q,'gates')=={} and inc.graph(project)[J]==[I]
    assert inc.check_gate(project,J,'G0')
    with pytest.raises(ValueError):inc.create(project,I,'Do not overwrite')
    with pytest.raises(ValueError):inc.create(project,'../bad','Bad')
    edit(p,'increment',lambda d:d.update(depends_on=[J]))
    with pytest.raises(ValueError,match='cycle'):inc.graph(project)


def test_context_isolated(project):
    wp,_=scope(project);inc.create(project,J,'Orders')
    c=context(project,'G4',['create-pyspark-transformation'],'data-engineer',SID,increment=I)
    assert c['workpack']==wp.relative_to(project).as_posix() and c['increment']==I
    assert any(I+'/stories.yaml' in p for p in c['task_paths'])
    assert not any(J in p or p=='docs/project/stories.yaml' for p in c['task_paths'])
    assert not c['missing_paths']


def test_dev_not_ready(project):
    scope(project)
    with pytest.raises(ValueError,match='not human-reviewed ready'):prepare(project)


def test_early_spike_and_gates(project):
    wp,_=scope(project);authorize(project,wp,spike=True)
    edit(wp,'gates',lambda d:d.update(gates=d['gates'][:2]))
    p=prepare(project,'spike',None);assert p['story'] is None and p['source_sha256']=={}
    with pytest.raises(ValueError,match='outside DEV authorization'):prepare(project)
    authorize(project,wp)
    with pytest.raises(ValueError,match='G2 approval'):prepare(project)


def test_expired_or_changed_binding(project):
    wp,_=scope(project);f=authorize(project,wp)
    edit(wp,'dev-authorization',lambda d:d.update(expires_at='2000-01-01T00:00:00Z'))
    with pytest.raises(ValueError,match='not active'):prepare(project)
    authorize(project,wp);f.write_bytes(f.read_bytes()+b'\n')
    with pytest.raises(ValueError,match='environment changed'):prepare(project)


def test_run_budget_confirmation_and_duplicate(project):
    wp,_=scope(project);authorize(project,wp,max_runs=2)
    p=prepare(project);assert p['environment']=='DEV'
    with pytest.raises(ValueError,match='confirmation'):broker.start(project,I,'bronze','dev-story',SID,'RUN-001','0'*64,REF,submit=lambda *a:pytest.fail('must not submit'))
    start(project)
    with pytest.raises(FileExistsError):start(project)
    start(project,'RUN-002')
    with pytest.raises(ValueError,match='budget'):start(project,'RUN-003')
    assert broker.verify_run(project,I,'RUN-001')['business_validation'] is False


def test_ambiguous_submission_consumes_attempt(project):
    wp,_=scope(project);authorize(project,wp,max_runs=1)
    def fail(*a): raise TimeoutError('synthetic')
    with pytest.raises(ValueError,match='Submission not confirmed'):start(project,submit=fail)
    assert broker.verify_run(project,I,'RUN-001')['status']=='submission-unknown'
    with pytest.raises(ValueError,match='budget'):start(project,'RUN-002')


def test_observation_chain(project):
    wp,_=scope(project);authorize(project,wp);start(project)
    v=broker.observe(project,I,'RUN-001',query=lambda *a:{'status':'running','provider_state':'RUNNING'})
    assert v['status']=='running'
    v=broker.observe(project,I,'RUN-001',query=lambda *a:{'status':'succeeded','provider_state':'SUCCESS'})
    assert v['status']=='succeeded' and not v['authenticity_verified'] and not v['business_validation']
    with pytest.raises(ValueError,match='already terminal'):broker.observe(project,I,'RUN-001',query=lambda *a:pytest.fail('must not query'))
    f=wp/'runs/RUN-001/observation-0001.json';f.write_bytes(f.read_bytes()+b'\n')
    with pytest.raises(ValueError,match='chain mismatch'):broker.verify_run(project,I,'RUN-001')


def accept_fixture(root,wp,src):
    # These are synthetic operator/QA fixtures, not a real cloud result.
    plan=inc.plan(root,I);spec=plan['stories'][SID];current=inc.artifact_hashes(root,spec)
    qa=wp/'qa';qa.mkdir();f=qa/'synthetic-review.txt';f.write_text('Mock provider and QA fixture, not a cloud execution.',encoding='utf-8')
    reviews=[]
    for n,(level,tests) in enumerate(spec['levels'].items()):
        r={'story':SID,'level':level,'result':'passed','reviewer':'synthetic independent QA fixture','source_sha256':current,'test_refs':tests,'artifact_ref':f.relative_to(root).as_posix(),'artifact_sha256':inc.digest(f),'execution_environment':'LOCAL' if level=='unit' else 'DEV','checks':['code-review','tests'] if level=='unit' else ['physical-data','schema','reconciliation','replay']}
        if level!='unit':
            attempt=f'RUN-{n:03}';start(root,attempt,level);v=broker.observe(root,I,attempt,query=lambda *a:{'status':'succeeded','provider_state':'SUCCESS'});r.update(attempt=attempt,receipt_sha256=v['receipt_sha256'])
        r['reviewed_at']=now();reviews.append(r)
    put(wp/'qa-reviews.yaml',{'reviews':reviews})
    put(wp/'evidence.yaml',{'evidence':[{'id':f'EV-{i:03}','story_ref':SID,'test_ref':tid,'result':'passed','command':'synthetic test fixture','executed_at':now(),'artifact_ref':f.relative_to(root).as_posix()} for i,tid in enumerate(['TC-001','TC-002','TC-003'],1)]})
    edit(wp,'stories',lambda d:d['stories'][0].update(status='done'))


def test_g4_requires_independent_review_and_stale_code(project):
    wp,src=scope(project);authorize(project,wp)
    assert not inc.check_gate(project,I,'G3')
    assert inc.check_gate(project,I,'G4')
    accept_fixture(project,wp,src)
    assert not inc.check_gate(project,I,'G4')
    assert inc.story_check(project,I,SID)['ready']
    assert inc.check_gate(project,I,'G5') # no G4 approval
    f=project/src;f.write_bytes(f.read_bytes()+b'\n# changed')
    assert any('stale artifacts' in e for e in inc.check_gate(project,I,'G4'))


def test_new_failed_attempt_invalidates_review(project):
    wp,src=scope(project);authorize(project,wp);accept_fixture(project,wp,src)
    start(project,'RUN-later');broker.observe(project,I,'RUN-later',query=lambda *a:{'status':'failed','provider_state':'FAILED'})
    assert any('newer DEV attempt' in e for e in inc.check_gate(project,I,'G4'))


def test_local_only_does_not_require_cloud(project):
    wp,src=scope(project,levels={'unit':['TC-001','TC-002','TC-003']})
    accept_fixture(project,wp,src)
    assert not inc.check_gate(project,I,'G4') and not inc.story_check(project,I,SID)['cloud_certification']


@pytest.mark.parametrize('profile',list(registry.available_ids(ROOT)))
def test_provider_transport(profile):
    spec=BINDINGS[profile]; calls=[]
    class Glue:
        def start_job_run(self,**kwargs):
            assert kwargs=={'JobName':'dev-bronze'};return {'JobRunId':'jr_123'}
        def get_job_run(self,**kwargs):
            assert kwargs['JobName']=='dev-bronze' and kwargs['RunId']=='jr_123';return {'JobRun':{'Id':'jr_123','JobName':'dev-bronze','JobRunState':'SUCCEEDED'}}
    def fake(method,url,body=None):
        calls.append((method,url,body))
        if profile=='azure-databricks':
            if method=='POST': assert url.endswith('/api/2.2/jobs/run-now') and body=={'job_id':42};return {'run_id':7},''
            assert url.endswith('/api/2.2/jobs/runs/get?run_id=7');return {'job_id':42,'run_id':7,'state':{'life_cycle_state':'TERMINATED','result_state':'SUCCESS'}},''
        if profile=='azure-fabric':
            if method=='POST':assert url.endswith('/jobs/execute/instances?jobType=RunNotebook');return {},{'location':adapter.fabric_base(spec)+'/jobs/instances/'+UUID3,'retry_after':'60'}
            assert url.endswith('/jobs/instances/'+UUID3);return {'id':UUID3,'itemId':UUID2,'status':'Completed'},''
        if profile=='azure-native':
            if method=='POST':assert url.endswith('/pipelines/dev-bronze/createRun?api-version=2018-06-01');return {'runId':UUID3},''
            assert url.endswith('/pipelineruns/'+UUID3+'?api-version=2018-06-01');return {'runId':UUID3,'pipelineName':'dev-bronze','status':'Succeeded'},''
        pytest.fail('unexpected HTTP')
    run=adapter.start(profile,spec,http_call=fake,aws_factory=lambda s:Glue())
    result=adapter.observe(profile,spec,run['run_id'],http_call=fake,aws_factory=lambda s:Glue())
    assert result['status']=='succeeded'


def test_wrong_provider_identity_and_fabric_redirect():
    if 'azure-databricks' in registry.available_ids(ROOT):
        with pytest.raises(ValueError,match='identity mismatch'):adapter.observe('azure-databricks',BINDINGS['azure-databricks'],'7',http_call=lambda *a:({'job_id':99,'run_id':7},''))
    if 'azure-fabric' in registry.available_ids(ROOT):
        with pytest.raises(ValueError,match='Unexpected Fabric'):adapter.start('azure-fabric',BINDINGS['azure-fabric'],http_call=lambda *a:({}, {'location':'https://evil.invalid/'+UUID3}))
    with pytest.raises(ValueError):adapter.binding('azure-databricks',{'host':'https://evil.invalid','job_id':7})


@pytest.mark.parametrize('cmd',['python -m scripts.dev_run start --increment INC-001-customers','python -m scripts.dev_run observe --increment INC-001-customers','echo x > docs/project/increments/INC-001-customers/gates.yaml','echo x > docs/project/increments/INC-001-customers/evidence.yaml'])
def test_operator_guard(cmd): assert decision({'tool_name':'Bash','tool_input':{'command':cmd}})


def test_operator_guard_edit_and_prepare():
    path='docs/project/increments/INC-001-customers/qa-reviews.yaml'
    assert decision({'tool_name':'Write','tool_input':{'file_path':path}})
    assert decision({'tool_name':'Bash','tool_input':{'command':'python -m scripts.dev_run prepare --increment INC-001-customers'}}) is None


def test_kb_change_blocks_dev_prepare(project):
    from scripts import project_kb as kb
    wp,_=scope(project); authorize(project,wp)
    prepare(project)
    statement='New retention requirement'
    sid=kb.ingest(project,text=statement,authorized=True)['source_id']
    rid=kb.register(project,sid,[{'category':'requirement','key':'bronze.retention','statement':statement,'line_start':1,'line_end':1,'quote':statement,'scopes':[I]}])['added'][0]
    kb.human_review(project,rid,'confirmed','Synthetic reviewer','Test only')
    c=kb.propose(project,rid,(wp/'architecture-review.md').relative_to(project).as_posix(),'Synthetic test fixture; not a human decision',statement,'Test only')
    kb.review_change(project,c['id'],'approved','Synthetic reviewer','Test only',c['review_sha256'])
    assert any('KB change' in e for e in inc.check_gate(project,I,'G3'))
    with pytest.raises(ValueError,match='KB change'): prepare(project)
    kb.review_change(project,c['id'],'rejected','Synthetic reviewer','Cancel test change',c['review_sha256'])
    prepare(project)
