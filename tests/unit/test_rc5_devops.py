"""RC5 factory-level tests: provider choice, review binding, and synthetic engineering lab."""
from pathlib import Path
import json
import shutil
import subprocess
import sys
import yaml
import pytest
from scripts import devops, inception, profile_registry as registry
from scripts.init_project import initialize
from scripts.activate_profile import activate
from scripts.project_wizard import Wizard
from test_rc4_inception import proposed, review

ROOT=Path(__file__).resolve().parents[2]

@pytest.mark.parametrize('provider',['github','azure-devops','existing'])
@pytest.mark.parametrize('profile',registry.PROFILE_IDS)
def test_selected_provider(tmp_path,provider,profile):
    cloud,platform=next(k for k,v in registry.SELECTIONS.items() if v==profile)
    dest=tmp_path/'project';d=initialize(ROOT,'reference',cloud,platform,dest,cicd_provider=provider)
    assert d['devops']['provider']==provider and registry.validate_workspace(dest,expected=profile)['id']==profile
    assert devops.validate(dest)['provider']==provider
    assert (dest/'.github/workflows/ci.yml').exists()==(provider=='github')
    assert (dest/'azure-pipelines.yml').exists()==(provider=='azure-devops')
    assert (dest/'scripts/knowledge_foundation.py').exists()==(cloud=='azure')
    assert (dest/'.github/workflows/knowledge-dev.yml').exists()==(cloud=='azure' and provider=='github')
    assert (dest/'azure-pipelines-knowledge-dev.yml').exists()==(cloud=='azure' and provider=='azure-devops')
    if provider=='azure-devops':
        y=yaml.safe_load((dest/'azure-pipelines.yml').read_text()); steps='\n'.join(str(s) for s in y['steps'])
        assert y['pr']=='none' and 'REQUIRE_SPARK' in steps and 'scripts.delivery_artifact seal' in steps and 'engineering-build' in steps
        assert ('REQUIRE_DELTA' in steps)==(cloud=='azure')
        if platform!='fabric':assert 'terraform' in steps and 'validate' in steps
        assert not any((dest/'.github/workflows').glob('*.yml'))
    if provider=='github':
        y=yaml.load((dest/'.github/workflows/ci.yml').read_text(),Loader=yaml.BaseLoader)
        assert 'on' in y and y['jobs']['validate']['steps'][-1]['with']['name']=='engineering-build'
    if cloud=='azure' and provider!='existing':
        path=dest/('.github/workflows/knowledge-dev.yml' if provider=='github' else 'azure-pipelines-knowledge-dev.yml')
        assert yaml.load(path.read_text(),Loader=yaml.BaseLoader)
        assert 'knowledge-dev' in path.read_text() and '--confirm-dev' in path.read_text()

@pytest.mark.parametrize('provider',['github','azure-devops'])
def test_discovery_cicd_binding(tmp_path,provider):
    d=tmp_path/'discovery';initialize(ROOT,'demo',None,None,d,cicd_provider='pending',infrastructure_strategy='pending')
    assert devops.read(d)['provider']=='pending' and not (d/'azure-pipelines.yml').exists()
    proposed(d,'azure-native')
    with pytest.raises(ValueError,match='CI/CD provider'):inception.assess(d)
    devops.write(d,devops.configuration(provider));review(d)
    before=inception.snapshot(d)
    out=tmp_path/'implementation';activate(ROOT,d,out)
    assert devops.read(out)['provider']==provider and inception.snapshot(d)==before
    devops.write(d,devops.configuration('existing'))
    with pytest.raises(ValueError,match='stale'):activate(ROOT,d,tmp_path/'stale')

def test_wizard_devops(tmp_path):
    w=Wizard(ROOT);r={'operation':'direct','name':'demo','destination':str(tmp_path/'p'),'profile':'azure-native','delivery_mode':'standard','cicd_provider':'azure-devops','infrastructure_strategy':'existing','delivery_strategy':'manual'}
    preview=w.preview(r);assert preview['plan']['devops']['provider']=='azure-devops'
    result=w.create({'request':preview['request'],'confirmation':preview['confirmation'],'confirmed':True})
    assert result['result']['devops']['infrastructure']=='existing' and (tmp_path/'p'/'azure-pipelines.yml').exists()
    assert not (tmp_path/'p'/'azure-pipelines-knowledge-dev.yml').exists()
    with pytest.raises(ValueError):w.preview(r|{'destination':str(tmp_path/'bad'),'cicd_provider':'pending'})

def test_knowledge_pack(tmp_path):
    d=tmp_path/'project';initialize(ROOT,'knowledge-demo','azure','native',d)
    result=subprocess.run([sys.executable,'-m','pytest','-q','tests/unit/test_knowledge_foundation.py'],cwd=d,capture_output=True,text=True)
    assert result.returncode==0,result.stdout+result.stderr


def test_artifact_tamper(tmp_path):
    from scripts.delivery_artifact import bind,inventory
    (tmp_path/'manifest.json').write_text('{}');(tmp_path/'application.zip').write_bytes(b'demo');a=bind(tmp_path,'a'*40)
    (tmp_path/'application.zip').write_bytes(b'changed');assert a!=bind(tmp_path,'a'*40)
    with pytest.raises(ValueError):bind(tmp_path,'invalid')

def test_drawio_reference():
    from scripts.drawio_reference import generate_manifest,validate
    raw=generate_manifest(ROOT/'pipelines/examples/retail-incremental.yaml')
    assert validate(raw) and b'n-dim_customer' in raw
    assert raw==generate_manifest(ROOT/'pipelines/examples/retail-incremental.yaml')
    with pytest.raises(ValueError):validate(raw.replace(b'target="n-fact_orders"',b'target="missing"'))
