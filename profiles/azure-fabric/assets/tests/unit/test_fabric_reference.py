"""Offline definition tests and an opt-in strict local physical Delta acceptance."""
import base64,json,os,subprocess,sys,importlib.util
from pathlib import Path
import pytest
from scripts.fabric_release import render,notebook,STAGES
from platform_runtime.fabric_job import onelake_root,table_path,execute
ROOT=Path(__file__).resolve().parents[2]
WS='a0a0a0a0-bbbb-cccc-dddd-e1e1e1e1e1e1'
LH='b0b0b0b0-aaaa-bbbb-cccc-d1d1d1d1d1d1'
IDS={s:f'00000000-0000-0000-0000-00000000000{i+1}' for i,s in enumerate(STAGES)}

def decode(body):
    p=body['definition']['parts'][0];assert p['payloadType']=='InlineBase64'
    return json.loads(base64.b64decode(p['payload'],validate=True))

def test_create_payloads():
    lake=render(ROOT,'lakehouse',WS,'dev')['lakehouse'];assert lake['body']['creationPayload']=={'enableSchemas':False}
    assert lake['url'].endswith('/lakehouses') and WS in lake['url']
    notebooks=render(ROOT,'notebooks',WS,'uat',LH)
    assert set(notebooks)==set(STAGES)
    for stage,req in notebooks.items():
        n=decode(req['body']); assert req['body']['definition']['format']=='ipynb'
        assert n==notebook(ROOT,stage,WS,LH,'uat')
        codes='\n'.join(''.join(c['source']) for c in n['cells'] if c['cell_type']=='code')
        compile(codes,'<fabric>','exec');assert 'from platform_runtime' not in codes and 'from datalake' not in codes and 'scripts.evidence' not in codes
        assert WS in codes and LH in codes and "'uat'" in codes
    pipeline=render(ROOT,'pipeline',WS,'dev',notebook_ids=IDS)['pipeline'];assert pipeline['url'].endswith('/dataPipelines')
    activities=decode(pipeline['body'])['properties']['activities']
    for i,a in enumerate(activities):
        assert a['type']=='TridentNotebook' and a['name']==STAGES[i]
        assert a['typeProperties']=={'notebookId':IDS[STAGES[i]],'workspaceId':WS}
        assert a['dependsOn']==([] if not i else [{'activity':STAGES[i-1],'dependencyConditions':['Succeeded']}])
        assert a['policy']['retry']==0

@pytest.mark.parametrize('bad',['prod','DEV','',None])
def test_invalid_target(bad):
    with pytest.raises(ValueError):render(ROOT,'lakehouse',WS,bad)

@pytest.mark.parametrize('bad',['bad','00000000-0000-0000-0000-000000000000','../foo',None])
def test_invalid_ids(bad):
    with pytest.raises(ValueError): render(ROOT,'notebooks',WS,'dev',bad)
    with pytest.raises(ValueError): onelake_root(bad,LH)

def test_path_and_guards():
    root=onelake_root(WS,LH);assert root==f'abfss://{WS}@onelake.dfs.fabric.microsoft.com/{LH}'
    assert table_path(root,'gold_revenue').endswith('/Tables/gold_revenue')
    with pytest.raises(ValueError):table_path(root,'../evil')
    with pytest.raises(ValueError):execute(None,'gold',WS,LH,'prod','yes')
    with pytest.raises(ValueError):execute(None,'gold',WS,LH,'dev','no')
    with pytest.raises(ValueError):render(ROOT,'pipeline',WS,'dev',notebook_ids={s:IDS['bronze'] for s in STAGES})
    with pytest.raises(ValueError):render(ROOT,'pipeline',WS,'dev',notebook_ids={'bronze':IDS['bronze']})

def test_cli_offline(tmp_path):
    dest=tmp_path/'requests';result=subprocess.run([sys.executable,'-m','scripts.fabric_release','notebooks','--workspace-id',WS,'--lakehouse-id',LH,'--target','dev','--destination',str(dest)],cwd=ROOT,capture_output=True,text=True)
    assert result.returncode==0,result.stderr
    idx=json.loads((dest/'request-index.json').read_text());assert idx['cloud_mutation_performed'] is False
    from hashlib import sha256
    for a in idx['requests'].values():assert sha256((dest/a['body']).read_bytes()).hexdigest()==a['sha256']

def test_local_physical_delta(tmp_path):
    if not all(importlib.util.find_spec(m) for m in ('pyspark','delta')):
        if os.getenv('REQUIRE_DELTA')=='1':pytest.fail('Delta runtime is required')
        pytest.skip('Delta runtime is not installed')
    if os.getenv('REQUIRE_DELTA')!='1':pytest.skip('Set REQUIRE_DELTA=1 for the isolated physical lab')
    dest=tmp_path/'delta'; env={**os.environ,'PYTHONPATH':str(ROOT/'src')+os.pathsep+str(ROOT)}
    p=subprocess.run([sys.executable,'-m','scripts.run_fabric_local','--destination',str(dest)],cwd=ROOT,env=env,capture_output=True,text=True,timeout=600)
    assert p.returncode==0,p.stderr
    report=json.loads((dest/'validation.json').read_text());assert report['local_delta_data_checks_passed'] and report['logical_replay_matches']
