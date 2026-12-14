import json
from pathlib import Path
import shutil
import zipfile
import pytest
import yaml
from scripts import runtime_preflight as pre
from scripts.agent_guard import decision
from scripts.incremental.engine import open_state, apply_batch
from scripts.inspect_incremental import inspect
from scripts.evidence.integrity import digest
ROOT=Path(__file__).resolve().parents[2]

@pytest.mark.parametrize('command',["cat .env",'type .env','Get-Content .env','Get-Content "config/.env.prod"','cat keys/key.pem','python -c "print(1)"',"ruby -e 'puts 1'","python <<'PY'\nprint(1)\nPY",'pwsh -EncodedCommand Zg=='])
def test_guard_direct_patterns(command):
    assert decision({'tool_name':'Bash','tool_input':{'command':command}})

@pytest.mark.parametrize('command',['python -m pytest -ra','python -m scripts.context_plan --gate G2','git status --short'])
def test_guard_normal_work(command):
    assert decision({'tool_name':'Bash','tool_input':{'command':command}}) is None

def test_dependency_diagnostic(monkeypatch):
    real=pre.md.version
    def version(name):
        if name=='boto3':raise pre.md.PackageNotFoundError(name)
        return real(name)
    monkeypatch.setattr(pre.md,'version',version)
    with pytest.raises(ValueError,match=r'aws-glue/local.*boto3'):pre.check_dependencies('aws-glue','local')
    assert 'boto3' not in pre.check_dependencies('azure-native','local')

def test_explicit_agent_tools():
    for p in (ROOT/'.claude/agents').glob('*.md'):
        front=yaml.safe_load(p.read_text().split('---',2)[1]);assert front['tools'] and front['permissionMode']=='default'
        if p.stem in ('qa-engineer','security-reviewer'):assert set(front['tools'].split(', '))=={'Read','Glob','Grep'}

def test_binary_evidence_copy_and_zip(tmp_path):
    original=tmp_path/'original.log';original.write_bytes(b'line 1\r\nline 2\r\nUTF-8: \xc3\xb1\r\n')
    copied=tmp_path/'copied.log';shutil.copyfile(original,copied)
    with zipfile.ZipFile(tmp_path/'proof.zip','w') as z:z.write(original,'log.bin')
    with zipfile.ZipFile(tmp_path/'proof.zip') as z:z.extractall(tmp_path/'unzip')
    assert digest(original)==digest(copied)==digest(tmp_path/'unzip/log.bin')
    copied.write_bytes(copied.read_bytes().replace(b'\r\n',b'\n'))
    assert digest(original)!=digest(copied)

def test_non_retail_metadata_execution(tmp_path):
    p=ROOT/'docs/agentic/examples/mining-pilot';m=yaml.safe_load((p/'manifest.yaml').read_text());b=json.loads((p/'batches.json').read_text());path=tmp_path/'mine.sqlite'
    db=open_state(path)
    try:
        for batch in b:apply_batch(db,m,batch)
        result=apply_batch(db,m,b[-1]);assert result['replay'] is True
    finally:db.close()
    observed=inspect(path,True);assert observed['watermark']==2
    assert {r['site']:r['revenue_minor'] for r in observed['rows']['cost_by_site']}=={'north':12000,'south':8000}
    assert {r['site']:r['revenue_minor'] for r in observed['rows']['vibration_by_site']}=={'north':250,'south':350}
    assert len(observed['rows']['equipment_history'])==2


def test_supply_chain_checks(tmp_path):
    from scripts.supply_chain_check import scan
    folder=tmp_path/'.github/workflows';folder.mkdir(parents=True)
    (folder/'ci.yml').write_text('steps:\n  - uses: actions/checkout@v4\n')
    (tmp_path/'.env').write_text('SYNTHETIC=not-a-secret')
    assert scan(tmp_path,['.github/workflows/ci.yml','.env'])==[('.github/workflows/ci.yml','unpinned-action'),('.env','sensitive-file')]
    (folder/'ci.yml').write_text('steps:\n  - uses: actions/checkout@'+'a'*40+'\n')
    assert not scan(tmp_path,['.github/workflows/ci.yml'])


def test_factory_actions_pinned():
    from scripts.supply_chain_check import scan
    paths=[p.relative_to(ROOT).as_posix() for p in ROOT.rglob('*.yml') if '/.github/workflows/' in '/'+p.relative_to(ROOT).as_posix()]
    assert paths and not scan(ROOT,paths)
