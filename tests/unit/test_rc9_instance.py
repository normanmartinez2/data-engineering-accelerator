"""RC9 offline end-to-end single-instance lifecycle (synthetic, no native Claude/cloud)."""
from pathlib import Path
import json,shutil,subprocess,sys
import pytest
from scripts import instance as i,workspace as ws,profile_registry as registry,agent_guard,bootstrap
ROOT=Path(__file__).resolve().parents[2]
if registry.config(ROOT)['workspace']!='factory':pytest.skip('Instance distribution tests',allow_module_level=True)
from test_rc4_inception import proposed,review


def inventory(root):
    p=root/i.INVENTORY;p.parent.mkdir(exist_ok=True)
    files={x.relative_to(root).as_posix():ws.sha(x.read_bytes()) for x in root.rglob('*') if x.is_file() and not any(y in ('__pycache__','.pytest_cache','.git','.venv','.dea') or y.endswith('.egg-info') for y in x.relative_to(root).parts) and x!=p}
    p.write_bytes(ws.canonical({'schema_version':1,'files':files}))


def distribution(tmp_path,name='instance with spaces'):
    dest=tmp_path/name;shutil.copytree(ROOT,dest,ignore=shutil.ignore_patterns('__pycache__','.pytest_cache','.git','.venv','*.egg-info'))
    inventory(dest);return dest


@pytest.fixture
def bound(tmp_path):
    root=distribution(tmp_path);p=i.preview(root,'mining-analytics',cicd_provider='github',infrastructure_strategy='terraform');assert not (root/'mining-analytics').exists()
    r=i.create(root,'mining-analytics',p['confirmation_sha256'],cicd_provider='github',infrastructure_strategy='terraform');assert r['status']=='discovery-ready';return root,root/'mining-analytics'


def test_instance_bootstrap_and_no_second_project(tmp_path):
    root=distribution(tmp_path);p=i.preview(root,'mining-analytics');assert p['plan']['destination']==str(root/'mining-analytics');assert i.preview(root,'mining-analytics')==p
    with pytest.raises(ValueError,match='Confirmation mismatch'):i.create(root,'mining-analytics','0'*64)
    with pytest.raises(ValueError):i.preview(root,'scripts')
    with pytest.raises(ValueError):i.preview(root,'../escape')
    r=i.create(root,'mining-analytics',p['confirmation_sha256']);child=root/'mining-analytics';assert r['initialization']['selection']['profile'] is None
    assert i.start(root)['project_path']==str(child) and i.start(root)['knowledge']['sources']==0
    assert i.doctor(root)['ready']
    assert not (child/'.git').exists() and not (root/'.git').exists() and not (child/'src').exists()
    with pytest.raises(ValueError,match='One instance'):i.preview(root,'other-client')
    proc=subprocess.run([sys.executable,'-m','scripts.instance','start'],cwd=root,capture_output=True,text=True);assert proc.returncode==0,proc.stderr;assert json.loads(proc.stdout)['project_path']==str(child)
    proc=subprocess.run([sys.executable,'-m','scripts.instance','run','scripts.project_kb','status'],cwd=root,capture_output=True,text=True);assert proc.returncode==0,proc.stderr
    with pytest.raises(ValueError,match='traversal'):i.run(root,'scripts.project_kb',['status','../outside'])


def test_two_independent_instances_and_scope(tmp_path,bound):
    root,child=bound;other=distribution(tmp_path,'other-client');p=i.preview(other,'retail-data');i.create(other,'retail-data',p['confirmation_sha256']);assert i.start(other)['project_path']==str(other/'retail-data')
    def file(tool,path):return agent_guard.decision({'tool_name':tool,'cwd':str(root),'tool_input':{'file_path':str(path)}},root)
    assert file('Write',child/'docs/discovery/meetings/a.md') is None
    assert file('Write',root/'scripts/example.py')
    assert file('Write',child/'.claude/agents/data-architect.md')
    assert file('Write',child/'docs/project/increments/INC-001-demo/gates.yaml')
    assert file('Read',child/'knowledge/private/state.json')
    assert file('Read',root/'docs/project/README.md')
    assert file('Read',other/'retail-data/docs/project/README.md')
    def shell(command):return agent_guard.decision({'tool_name':'Bash','cwd':str(root),'tool_input':{'command':command}},root)
    assert shell('python -m scripts.instance run scripts.project_kb status') is None
    for command in ('python -m scripts.project_kb status','python -m scripts.instance activate','python -m scripts.instance run scripts.project_kb "record-review" --id x','python -m scripts.instance run scripts.dev_run start','python -m scripts.instance run scripts.workspace update','python -m scripts.instance run scripts.security_policy --write','python -m scripts.instance run scripts.project_kb status; echo bad'):
        assert shell(command),command
    assert agent_guard.decision({'tool_name':'Glob','cwd':str(root),'tool_input':{'pattern':'**/*'}},root)
    assert agent_guard.decision({'tool_name':'Grep','cwd':str(root),'tool_input':{'path':str(child/'knowledge/private'),'pattern':'anything'}},root)
    assert not agent_guard.decision({'tool_name':'Glob','cwd':str(root),'tool_input':{'path':str(child/'docs/project'),'pattern':'*.md'}},root)


@pytest.mark.parametrize('profile',registry.PROFILE_IDS)
def test_activate_and_project_native_projection(bound,profile):
    root,child=bound;(child/'knowledge/inbox').mkdir(parents=True);(child/'knowledge/inbox/note.txt').write_text('private sentinel')
    proposed(child,profile);review(child);p=i.activate(root);assert registry.config(child)['workspace']=='discovery';assert i.activate(root)['confirmation_sha256']==p['confirmation_sha256']
    with pytest.raises(ValueError,match='Plan changed'):i.activate(root,'0'*64)
    r=i.activate(root,p['confirmation_sha256']);assert r['applied'] and not r['gates_approved'];assert i.start(root)['workspace']['profile']==profile
    assert (child/'knowledge/inbox/note.txt').read_text()=='private sentinel';assert i.native_files(root)==i.native_files(child)
    assert i.doctor(root)['ready'];assert not (root/i.PENDING).exists()


def test_extensions_and_local_maintenance(bound):
    root,child=bound;d=child/'extensions';d.mkdir();proposal=d/'agent.md';proposal.write_text('---\nname: local-mining\ndescription: Mining KPIs\n---\nUse approved definitions only.\n')
    p=i.extension(root,'agents','local-mining',proposal);i.extension(root,'agents','local-mining',proposal,p['confirmation_sha256']);assert (root/'.claude/agents/local-mining.md').read_bytes()==(child/'.claude/agents/local-mining.md').read_bytes()
    proposal=d/'skill.md';proposal.write_text('---\nname: local-mining-check\ndescription: Check KPIs\ndisable-model-invocation: true\n---\nCheck authorized definitions only.\n')
    p=i.extension(root,'skills','local-mining-check',proposal);i.extension(root,'skills','local-mining-check',proposal,p['confirmation_sha256']);assert (root/'.claude/skills/local-mining-check/SKILL.md').is_file()
    rel='.claude/agents/data-architect.md';old=(root/rel).read_bytes();draft=d/'new.md';draft.write_bytes(old+b'\n# Reviewed local guidance\n');mapping=d/'local.json';mapping.write_text(json.dumps({rel:'extensions/new.md'}))
    p=i.maintenance(root,mapping);i.maintenance(root,mapping,p['confirmation_sha256']);assert (root/rel).read_bytes()==(child/rel).read_bytes()==draft.read_bytes();assert (root/i.LOCAL).exists();assert i.start(root)['release_lock']['status']=='pinned'
    draft.write_bytes(old);p=i.maintenance(root,mapping);i.maintenance(root,mapping,p['confirmation_sha256']);assert not (root/i.LOCAL).exists();assert i.release_inventory(root)
    mapping.write_text(json.dumps({'scripts/agent_guard.py':'extensions/new.md'}))
    with pytest.raises(ValueError,match='Only existing'):i.maintenance(root,mapping)


def test_update_both_layers_and_preserve_project(tmp_path,bound):
    root,child=bound;proposed(child,'azure-native');review(child);p=i.activate(root);i.activate(root,p['confirmation_sha256']);sentinel=child/'src/customer-owned.py';sentinel.write_text('# private keep')
    (child/'knowledge/inbox').mkdir(parents=True);(child/'knowledge/inbox/private.txt').write_text('keep')
    dest=distribution(tmp_path,'next release');p=dest/'pyproject.toml';p.write_text(p.read_text().replace('1.0.0rc9.post2','1.0.0rc10'));p=dest/'.claude/agents/data-architect.md';p.write_bytes(p.read_bytes()+b'\n# Reviewed release improvement\n');inventory(dest)
    p=i.update(root,dest);assert p['to']['version']=='1.0.0rc10';assert ws.load_lock(child)['release']['version']=='1.0.0rc9.post2';assert i.update(root,dest)['confirmation_sha256']==p['confirmation_sha256']
    i.update(root,dest,p['confirmation_sha256']);assert ws.load_lock(child)['release']['version']=='1.0.0rc10';assert ws.identity(root)==ws.identity(dest)
    assert sentinel.read_text()=='# private keep' and (child/'knowledge/inbox/private.txt').read_text()=='keep';assert i.start(root)['release_lock']['revalidation_pending'];assert i.native_files(root)==i.native_files(child)


def test_interruption_fail_closed(bound):
    root,child=bound;(root/i.PENDING).write_text('{}')
    with pytest.raises(ValueError,match='Interrupted'):i.start(root)
    assert agent_guard.decision({'tool_name':'Read','tool_input':{'file_path':str(child/'README.md')}},root)
