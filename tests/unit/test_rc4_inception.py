"""Neutral start, real offline handoff, review integrity and platform isolation."""
from pathlib import Path
import hashlib
import shutil
import subprocess
import sys
from datetime import datetime, timezone
import yaml
import pytest
from scripts import inception, profile_registry as registry
ROOT=Path(__file__).resolve().parents[2]
# Factory-only tests; generated implementation has no initializer or factory packs.
if registry.config(ROOT)['workspace']!='factory': pytest.skip('Factory inception tests', allow_module_level=True)
from scripts.init_project import initialize
from scripts.activate_profile import activate
from scripts.increment import create, graph, check_gate
from scripts.context_plan import plan as context_plan


def save(root,rel,value):
    (root/rel).write_text(yaml.safe_dump(value,sort_keys=False),encoding='utf-8')


def proposed(root,profile='azure-databricks',kind='greenfield'):
    p=root/'docs/discovery/inputs/client-brief.md'; p.write_bytes(b'Synthetic brief\r\nDaily production and equipment analytics.\r\n')
    plan=inception.read(root,inception.PLAN)
    plan.update(project_type=kind,description='Synthetic mining analytics',objectives=['Daily production reporting'],stakeholders=['Synthetic owner'],sources=[{'id':'SRC-001','path':p.relative_to(root).as_posix(),'locator':'line 2','authorized':True}],gaps=[],use_cases=[{'id':'UC-001','title':'Production analytics','objective':'Daily tonnes','owner':'Synthetic owner','priority':1,'priority_reason':'First vertical slice','source_refs':['SRC-001']},{'id':'UC-002','title':'Equipment analytics','objective':'Availability','owner':'Synthetic owner','priority':2,'priority_reason':'Second slice','source_refs':['SRC-001']}],technology={'options':[{'profile':profile,'fit':'Synthetic selected option','constraints':'Authorized DEV pending','tradeoffs':'Requires provisioning'},{'profile':'other','fit':'Alternative','constraints':'Not in factory','tradeoffs':'Requires engineering'}],'selected':profile,'rationale':'Synthetic decision for test only'},increments=[] if kind=='assessment-only' else [{'id':'INC-002-equipment','title':'Equipment analytics','outcome':'Equipment measures','use_case_refs':['UC-002'],'depends_on':['INC-001-production']},{'id':'INC-001-production','title':'Production analytics','outcome':'Daily tonnes','use_case_refs':['UC-001'],'depends_on':[]}])
    save(root,inception.PLAN,plan)
    for name in inception.NOTES: (root/inception.BASE/name).write_text('# Synthetic assessment\n\nReviewed scenario assumptions; actual access and infrastructure pending.\n',encoding='utf-8')
    return plan


def review(root):
    report=inception.assess(root)
    save(root,inception.REVIEW,{'decision':'approved','reviewer':'Synthetic reviewer — test only','reviewed_at':datetime.now(timezone.utc).isoformat(),'snapshot_sha256':report['snapshot_sha256']})
    return report


@pytest.fixture
def neutral(tmp_path):
    root=tmp_path/'discovery'; initialize(ROOT,'mining-demo',None,None,root,delivery_mode='enterprise');return root


def test_neutral_workspace(neutral):
    assert registry.config(neutral)['profile'] is None
    assert registry.validate_workspace(neutral)['status']=='discovery'
    assert not graph(neutral) and (neutral/'docs/project/increments').is_dir()
    assert {x['id'] for x in inception.read(neutral,inception.BASE+'/platform-candidates.yaml')['candidates']}==set(registry.PROFILE_IDS)
    assert len(list((neutral/'.claude/skills').glob('*/SKILL.md')))==53
    assert len(list((neutral/'.claude/agents').glob('*.md')))==12
    for path in ('src','notebooks','infrastructure','pipelines','platform','resources','scripts/dev_run.py','profiles/export-manifest.json','scripts/activate_profile.py'):
        assert not (neutral/path).exists(),path
    assert inception.context(neutral)['increment'] is None
    with pytest.raises(ValueError):create(neutral,'INC-001-early','Too early')
    with pytest.raises(ValueError):registry.run_action(neutral,'build')
    with pytest.raises(ValueError):inception.assess(neutral)
    for args in (['scripts.profile','validate'],['scripts.context_plan','--global-discovery'],['scripts.inception','status'],['scripts.claude_preflight']):
        run=subprocess.run([sys.executable,'-m',*args],cwd=neutral,capture_output=True,text=True);assert run.returncode==0,run.stderr


@pytest.mark.parametrize('profile',registry.PROFILE_IDS)
def test_activate_selected_only(neutral,tmp_path,profile):
    proposed(neutral,profile); snapshot=review(neutral)
    dest=tmp_path/'implementation'; before=inception.snapshot(neutral)
    dry=activate(ROOT,neutral,dest,dry_run=True);assert dry['dry_run'] and not dest.exists()
    result=activate(ROOT,neutral,dest);assert result['profile']==profile and not result['gates_approved']
    assert registry.validate_workspace(dest,expected=profile)['id']==profile
    assert registry.available_ids(dest)==(profile,)
    assert inception.snapshot(neutral)==before
    for rel,expected in snapshot['source_files'].items(): assert hashlib.sha256((dest/rel).read_bytes()).hexdigest()==expected
    assert graph(dest)=={'INC-001-production':[],'INC-002-equipment':['INC-001-production']}
    for ident,uc in [('INC-001-production','UC-001'),('INC-002-equipment','UC-002')]:
        wp=dest/'docs/project/increments'/ident
        assert yaml.safe_load((wp/'increment.yaml').read_text())['use_case_refs']==[uc]
        assert yaml.safe_load((wp/'gates.yaml').read_text())=={'gates':[]}
        assert yaml.safe_load((wp/'dev-authorization.yaml').read_text())['max_runs']==0
    assert check_gate(dest,'INC-001-production','G0')
    assert 'docs/project/foundation/inception.yaml' in context_plan(dest,'G0',increment='INC-001-production')['bootstrap']
    with pytest.raises(ValueError):create(dest,'INC-003-other','Missing link')
    with pytest.raises(ValueError):create(dest,'INC-003-other','Unknown link',use_case_refs=['UC-999'])
    create(dest,'INC-003-next','Further production',use_case_refs=['UC-001'])
    with pytest.raises(ValueError):activate(ROOT,neutral,dest)


@pytest.mark.parametrize('mutation', ['unapproved','stale','unknown-source','unknown-uc','cycle','blocking','unsupported','priority','partial-selection'])
def test_invalid_handoff(neutral,tmp_path,mutation):
    p=proposed(neutral);dest=tmp_path/'implementation'
    if mutation=='stale':
        review(neutral);(neutral/'docs/discovery/inputs/client-brief.md').write_text('changed')
    elif mutation=='unknown-source':p['use_cases'][0]['source_refs']=['SRC-999']
    elif mutation=='unknown-uc':p['increments'][0]['use_case_refs']=['UC-999']
    elif mutation=='cycle':p['increments'][1]['depends_on']=['INC-002-equipment']
    elif mutation=='blocking':p['gaps']=[{'id':'GAP-001','description':'Access missing','owner':'Owner','blocking':True,'status':'open'}]
    elif mutation=='unsupported':p['technology']['selected']='other'
    elif mutation=='priority':p['use_cases'][1]['priority']=1
    elif mutation=='partial-selection':p['technology']['selected']=None
    if mutation!='stale':save(neutral,inception.PLAN,p)
    reasons={'unapproved':'Human inception review','stale':'review stale','unknown-source':'unknown or duplicate reference','unknown-uc':'unknown or duplicate reference','cycle':'dependency cycle','blocking':'Blocking discovery gap','unsupported':'Select a supported profile','priority':'priorities must be unique','partial-selection':'Select a supported profile'}
    with pytest.raises(ValueError,match=reasons[mutation]):activate(ROOT,neutral,dest)
    assert not dest.exists()


def test_assessment_only(neutral,tmp_path):
    proposed(neutral,profile='other-platform',kind='assessment-only');review(neutral)
    assert inception.reviewed(neutral)['project_type']=='assessment-only'
    with pytest.raises(ValueError,match='Assessment-only'):activate(ROOT,neutral,tmp_path/'out')


def test_raw_source_and_unreviewed_content(neutral,tmp_path):
    proposed(neutral);review(neutral)
    (neutral/'private.txt').write_text('not in approved snapshot')
    (neutral/'docs/discovery/inputs/unsafe.py').write_text('not a document')
    with pytest.raises(ValueError,match='Unsupported discovery file'):activate(ROOT,neutral,tmp_path/'out')
    (neutral/'docs/discovery/inputs/unsafe.py').unlink()
    dest=tmp_path/'out';activate(ROOT,neutral,dest); assert not (dest/'private.txt').exists()


def test_guard_human_only():
    from scripts.agent_guard import decision
    for path in (inception.REVIEW,'docs/project/foundation/activation.yaml','docs/discovery/inputs/brief.md'):
        assert decision({'tool_name':'Write','tool_input':{'file_path':str(ROOT/path)}})
    assert decision({'tool_name':'Bash','tool_input':{'command':'python -m scripts.activate_profile --source x --destination y'}})


def test_catalog_integrity_after_activation(neutral,tmp_path):
    proposed(neutral);review(neutral);dest=tmp_path/'implementation';activate(ROOT,neutral,dest)
    p=dest/inception.PLAN;p.write_bytes(p.read_bytes()+b'\n# changed\n')
    with pytest.raises(ValueError,match='catalog changed'):create(dest,'INC-003-more','Extra slice',use_case_refs=['UC-001'])
    assert any('catalog changed' in x for x in check_gate(dest,'INC-001-production','G0'))


def test_cli_end_to_end(tmp_path):
    source=tmp_path/'neutral';dest=tmp_path/'implementation'
    def run(root,*args):
        p=subprocess.run([sys.executable,'-m',*args],cwd=root,text=True,capture_output=True)
        assert p.returncode==0,p.stderr
        return p.stdout
    run(ROOT,'scripts.init_project','--discovery','--name','mine-cli','--project-type','evolution','--destination',str(source))
    assert inception.read(source,inception.PLAN)['project_type']=='evolution'
    proposed(source);review(source)
    assert 'review_verified' in run(source,'scripts.inception','check')
    assert 'azure-databricks' in run(source,'scripts.inception','options')
    run(ROOT,'scripts.activate_profile','--source',str(source),'--destination',str(dest))
    assert 'INC-001-production' in run(dest,'scripts.increment','list')
