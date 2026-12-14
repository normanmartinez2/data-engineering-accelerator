"""RC8 offline lifecycle, version lock, rollback, migration, and extension controls."""
from pathlib import Path
import hashlib
import json
import shutil
import pytest
from scripts import bootstrap, workspace as ws, profile_registry as registry, security_policy, agent_guard, inception, increment
ROOT=Path(__file__).resolve().parents[2]
if registry.config(ROOT)['workspace']!='factory': pytest.skip('RC8 factory lifecycle tests',allow_module_level=True)
from test_rc4_inception import proposed, review

@pytest.fixture
def project(tmp_path):
    p=bootstrap.preview(ROOT,'client-demo',tmp_path,cicd_provider='github',infrastructure_strategy='terraform')
    bootstrap.create(ROOT,'client-demo',tmp_path,p['confirmation_sha256'],cicd_provider='github',infrastructure_strategy='terraform')
    return tmp_path/'client-demo'


def test_pin_and_drift(project):
    assert ws.status(project)['status']=='pinned'
    p=project/'.claude/agents/data-architect.md'; p.write_bytes(p.read_bytes()+b'\n# drift\n')
    assert ws.status(project)['drift']==['.claude/agents/data-architect.md']
    assert not bootstrap.doctor(project)['ready']
    with pytest.raises(ValueError,match='drift'):bootstrap.start(project)


@pytest.mark.parametrize('profile',registry.PROFILE_IDS)
def test_activate_same_path(project,profile):
    (project/'.git').mkdir(); (project/'.git/HEAD').write_text('synthetic Git sentinel')
    (project/'private-local.txt').write_text('keep')
    (project/'knowledge/inbox').mkdir(parents=True);(project/'knowledge/inbox/note.txt').write_text('keep')
    proposed(project,profile); reviewed=review(project)
    plan=ws.activation(ROOT,project)
    assert registry.config(project)['workspace']=='discovery' and not (project/'src').exists()
    assert ws.activation(ROOT,project)['confirmation_sha256']==plan['confirmation_sha256']
    with pytest.raises(ValueError,match='Plan changed'):ws.activation(ROOT,project,'0'*64)
    result=ws.activation(ROOT,project,plan['confirmation_sha256']);assert result['applied'] and not result['gates_approved']
    assert registry.validate_workspace(project)['id']==profile
    assert ws.status(project)['status']=='pinned'
    assert (project/'.git/HEAD').read_text()=='synthetic Git sentinel'
    assert (project/'knowledge/inbox/note.txt').read_text()=='keep'
    assert (project/'private-local.txt').read_text()=='keep'
    assert all(hashlib.sha256((project/r).read_bytes()).hexdigest()==h for r,h in reviewed['source_files'].items())
    assert len(increment.graph(project))==2
    assert not (project/ws.TX).exists()


def test_activate_rejects_stale_and_conflicting(project):
    proposed(project);review(project)
    (project/'docs/discovery/inputs/client-brief.md').write_text('changed')
    with pytest.raises(ValueError,match='stale'):ws.activation(ROOT,project)
    review(project);(project/'src').mkdir();(project/'src/custom.txt').write_text('do not touch')
    with pytest.raises(ValueError):ws.activation(ROOT,project)
    assert (project/'src/custom.txt').read_text()=='do not touch'


def test_local_extensions_and_preservation(project):
    directory=project/'extensions';directory.mkdir(); proposal=directory/'mining.md'
    proposal.write_text('---\nname: local-mining\ndescription: Synthetic domain expert\n---\nReview business definitions.\n')
    plan=ws.extension(project,'agents','local-mining',proposal)
    assert not (project/'.claude/agents/local-mining.md').exists()
    ws.extension(project,'agents','local-mining',proposal,plan['confirmation_sha256'])
    proposal.write_text('---\nname: local-quality\ndescription: Synthetic quality\ndisable-model-invocation: true\n---\nReview checks.\n')
    plan=ws.extension(project,'skills','local-quality',proposal);ws.extension(project,'skills','local-quality',proposal,plan['confirmation_sha256'])
    assert ws.extensions(project)=={'agents':['local-mining'],'skills':['local-quality']}
    import yaml
    meta=yaml.safe_load((project/'.claude/agents/local-mining.md').read_text().split('---',2)[1]);assert meta['tools']=='Read, Glob, Grep' and meta['permissionMode']=='default'
    proposed(project);review(project);plan=ws.activation(ROOT,project);ws.activation(ROOT,project,plan['confirmation_sha256'])
    assert ws.extensions(project)['skills']==['local-quality']
    registry.validate_workspace(project)
    import subprocess,sys
    result=subprocess.run([sys.executable,'-m','pytest','-q','tests/unit/test_native_foundation.py','tests/unit/test_repository_integrity.py','tests/unit/test_rc2_hardening.py','-k','native_skill_paths_and_scope or canonical_and_adapters or explicit_agent_tools'],cwd=project,capture_output=True,text=True)
    assert result.returncode==0,result.stdout+result.stderr
    proposal.write_text('---\nname: local-bad\ndescription: bad\ntools: Bash\n---\n')
    with pytest.raises(ValueError,match='metadata'):ws.extension(project,'agents','local-bad',proposal)
    (project/'.claude/agents/local-mining.md').write_text('tampered')
    with pytest.raises(ValueError,match='changed'):ws.extensions(project)


def newer(tmp_path):
    dest=tmp_path/'release-next';shutil.copytree(ROOT,dest,ignore=shutil.ignore_patterns('__pycache__','.pytest_cache','.git','.venv'))
    p=dest/'pyproject.toml';p.write_text(p.read_text().replace('1.0.0rc9.post2','1.0.0rc10'))
    p=dest/'.claude/agents/data-architect.md';p.write_bytes(p.read_bytes()+b'\n# Reviewed improvement\n');return dest


def test_update_and_revalidation(project,tmp_path):
    proposed(project);review(project);a=ws.activation(ROOT,project);ws.activation(ROOT,project,a['confirmation_sha256'])
    dest=newer(tmp_path); custom=project/'src/customer-owned.py';custom.write_text('# keep')
    with pytest.raises(ValueError,match='versioned'):ws.update(ROOT,project)
    p=ws.update(dest,project);assert p['requires_revalidation'];assert ws.status(project)['release']['version']=='1.0.0rc9.post2'
    ws.update(dest,project,p['confirmation_sha256']);assert ws.status(project)['release']['version']=='1.0.0rc10'
    assert custom.read_text()=='# keep' and 'Reviewed improvement' in (project/'.claude/agents/data-architect.md').read_text()
    assert ws.status(project)['revalidation_pending'];assert any('Release update' in e for e in increment.check_gate(project,'INC-001-production','G0'))
    p=ws.revalidate(project,'Synthetic human','TEST-REF');ws.revalidate(project,'Synthetic human','TEST-REF',p['confirmation_sha256']);assert not ws.status(project)['revalidation_pending']


def test_rollback_and_guard(project):
    target=project/'private.txt';target.write_bytes(b'old')
    def fail():raise ValueError('synthetic failure')
    with pytest.raises(ValueError,match='synthetic failure'):ws.transact(project,{'private.txt':(ws.sha(b'old'),b'new'),'new.txt':(None,b'new')},fail)
    assert target.read_bytes()==b'old' and not (project/'new.txt').exists() and not (project/ws.TX).exists()
    policy=security_policy.load(project)
    for action in ('activate','update','extension','adopt','maintenance-open','maintenance','revalidate'):
        assert agent_guard.decision({'tool_name':'Bash','tool_input':{'command':f'python -m scripts.workspace {action} --project x'}},project,policy)
    assert agent_guard.decision({'tool_name':'Edit','tool_input':{'file_path':str(project/ws.LOCK)}},project,policy)
    assert agent_guard.decision({'tool_name':'Bash','tool_input':{'command':'python -m scripts.workspace status'}},project,policy) is None


def test_scoped_maintenance(tmp_path):
    dest=newer(tmp_path);(dest/'.git').mkdir();p=ws.maintenance_open(dest);ws.maintenance_open(dest,p['confirmation_sha256'])
    with pytest.raises(ValueError,match='Maintenance checkout'):ws.identity(dest)
    folder=dest/'maintenance';folder.mkdir();draft=folder/'draft.md';draft.write_text('# reviewed draft')
    manifest=folder/'proposal.json';manifest.write_text(json.dumps({'docs/agentic/shared-workspace-guide.md':'maintenance/draft.md'}))
    p=ws.maintenance(dest,manifest);ws.maintenance(dest,manifest,p['confirmation_sha256']);assert (dest/'docs/agentic/shared-workspace-guide.md').read_text()=='# reviewed draft'
    manifest.write_text(json.dumps({'scripts/agent_guard.py':'maintenance/draft.md'}))
    with pytest.raises(ValueError,match='Sensitive'):ws.maintenance(dest,manifest)
