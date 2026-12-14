"""RC7 deterministic bootstrap tests, no native Claude/cloud or external services."""
import json
from pathlib import Path
import subprocess
import sys
import pytest
from scripts import bootstrap as b, profile_registry as registry, security_policy, increment, agent_guard

ROOT=Path(__file__).resolve().parents[2]

@pytest.fixture
def project(tmp_path):
    p=b.preview(ROOT,'client-demo',tmp_path,project_type='migration')
    assert not (tmp_path/'client-demo').exists()
    r=b.create(ROOT,'client-demo',tmp_path,p['confirmation_sha256'],project_type='migration')
    assert r['status']=='discovery-ready' and not r['gates_approved'] and not r['git_initialized']
    return tmp_path/'client-demo'


def test_preview_confirmation_and_no_overwrite(tmp_path):
    plan=b.preview(ROOT,'client-demo',tmp_path)
    assert plan['plan']['selection']['profile'] is None
    assert plan['plan']['devops']['provider']=='pending'
    assert plan['plan']['devops']['infrastructure']=='pending'
    assert plan['plan']['devops']['delivery']=='manual'
    assert b.preview(ROOT,'client-demo',tmp_path)==plan
    with pytest.raises(ValueError,match='Confirmation mismatch'):
        b.create(ROOT,'client-demo',tmp_path,plan['confirmation_sha256'],project_type='migration')
    assert not (tmp_path/'client-demo').exists()
    (tmp_path/'client-demo').mkdir(); sentinel=tmp_path/'client-demo'/'keep';sentinel.write_text('keep')
    with pytest.raises(ValueError): b.preview(ROOT,'client-demo',tmp_path)
    assert sentinel.read_text()=='keep'


def test_scope_and_path_rejections(tmp_path):
    for name,parent in [('INVALID',tmp_path),('con',tmp_path),('client-demo',ROOT),('client-demo','relative'),('client-demo',tmp_path/'missing')]:
        with pytest.raises(ValueError): b.preview(ROOT,name,parent)
    (tmp_path/'.git').mkdir()
    with pytest.raises(ValueError,match='Git'): b.preview(ROOT,'client-demo',tmp_path)


def test_discovery_export_and_read_only_start(project,tmp_path):
    assert registry.config(project)['workspace']=='discovery'
    assert security_policy.check(project)
    assert (project/'scripts/bootstrap.py').exists()
    assert not (project/'scripts/init_project.py').exists()
    assert not (project/'src').exists() and not (project/'.git').exists()
    assert not (project/'knowledge/private/state.json').exists()
    before={str(p.relative_to(project)):p.read_bytes() for p in project.rglob('*') if p.is_file()}
    info=b.start(project)
    assert info['project_type']=='migration' and info['proposed_increments']==0 and info['knowledge']['sources']==0
    assert not info['deployment_authorized']
    assert before=={str(p.relative_to(project)):p.read_bytes() for p in project.rglob('*') if p.is_file()}
    with pytest.raises(ValueError,match='factory-only'): b.preview(project,'another-project',tmp_path)
    proc=subprocess.run([sys.executable,'-B','-m','scripts.bootstrap','start'],cwd=project,capture_output=True,text=True)
    assert proc.returncode==0,proc.stderr
    assert json.loads(proc.stdout)['workspace']['project']=='client-demo'


def test_doctor_and_guard(tmp_path,monkeypatch):
    result=b.doctor(ROOT)
    assert result['ready'] and result['checks']['hook_smoke']['status']=='pass'
    assert not result['native_claude_verified']
    policy=security_policy.load(ROOT)
    assert agent_guard.decision({'tool_name':'Edit','tool_input':{'file_path':'scripts/bootstrap.py'}},ROOT,policy)
    assert agent_guard.decision({'tool_name':'Bash','tool_input':{'command':'python -m scripts.bootstrap preview --name client-demo --parent /tmp'}},ROOT,policy) is None
    monkeypatch.setattr(b,'package_version',lambda name: None)
    assert not b.doctor(ROOT)['ready']


def test_implementation_start(tmp_path):
    from scripts.init_project import initialize
    p=tmp_path/'impl';initialize(ROOT,'client-impl','azure','native',p)
    increment.create(p,'INC-001-demo','Demo')
    info=b.start(p)
    assert info['workspace']['profile']=='azure-native' and info['increments'][0]['recorded_gates']['G0']=='not recorded'
    assert info['increments'][0]['id']=='INC-001-demo'
    assert (p/'.claude/skills/dea-start/SKILL.md').is_file()
    assert security_policy.check(p)


def test_factory_cli_and_verification_dependency():
    import tomllib
    config=tomllib.loads((ROOT/'pyproject.toml').read_text())
    assert config['project']['version']=='1.0.0rc9.post2'
    assert any(x.startswith('nbformat') for x in config['project']['optional-dependencies']['test'])
    assert any(x.startswith('nbformat') for x in config['project']['optional-dependencies']['verification'])
    assert b.start(ROOT)['workspace']['workspace']=='factory'
