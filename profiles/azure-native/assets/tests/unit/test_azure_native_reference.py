"""Offline definitions and opt-in strict physical Delta tests for selected Azure Native."""
import importlib.util,json,os,subprocess,sys
from pathlib import Path
from hashlib import sha256
import pytest
from scripts.azure_native_release import render,notebook,binding,STAGES
from platform_runtime.synapse_job import storage_roots,table_path,execute
ROOT=Path(__file__).resolve().parents[2]
B=dict(account='dearetaila123dev',target='dev',workspace='dea-retail-a123-dev',factory='dea-retail-a123-dev',pool='deaspark',subscription='a0a0a0a0-bbbb-cccc-dddd-e1e1e1e1e1e1',resource_group='rg-dea-retail-a123-dev')

def test_render():
    b,req=render(ROOT,**B)
    assert b==B and set(req)=={*STAGES,'linked-service','pipeline'}
    for stage in STAGES:
        item=req[stage]; n=item['body']; assert n['name']==f'dea_dev_{stage}'
        assert item['url']==f'https://{B["workspace"]}.dev.azuresynapse.net/notebooks/dea_dev_{stage}?api-version=2020-12-01'
        assert n['properties']['bigDataPool']=={'referenceName':B['pool'],'type':'BigDataPoolReference'}
        code='\n'.join(''.join(c['source']) for c in n['properties']['cells'] if c['cell_type']=='code')
        compile(code,'<notebook>','exec')
        assert 'from platform_runtime' not in code and 'from datalake' not in code and 'scripts.evidence' not in code
        assert B['account'] in code and f"'{stage}'" in code
    ls=req['linked-service']['body']['properties'];assert ls['type']=='AzureSynapseArtifacts' and ls['typeProperties']['authentication']=='MSI'
    assert ls['typeProperties']['workspaceResourceId']==f'/subscriptions/{B["subscription"]}/resourceGroups/{B["resource_group"]}/providers/Microsoft.Synapse/workspaces/{B["workspace"]}'
    assert ls['connectVia']['referenceName']=='deaManagedIR'
    p=req['pipeline']['body']['properties'];assert p['concurrency']==1 and len(p['activities'])==3
    for i,stage in enumerate(STAGES):
        a=p['activities'][i];assert a['type']=='SynapseNotebook' and a['name']==stage and a['policy']['retry']==0
        assert a['dependsOn']==([] if i==0 else [{'activity':STAGES[i-1],'dependencyConditions':['Succeeded']}])
        assert a['typeProperties']['notebook']['referenceName']==req[stage]['body']['name']
        assert a['typeProperties']['sparkPool']['referenceName']==B['pool']
        assert a['linkedServiceName']['referenceName']=='dea_synapse'

@pytest.mark.parametrize('key,value',[('target','prod'),('target','uat'),('account','arbitrarydev'),('account','dearetailuat'),('workspace','dea-retail-prod'),('factory','../dev'),('pool','a/b'),('subscription','00000000-0000-0000-0000-000000000000'),('resource_group','../bad')])
def test_bad_bindings(key,value):
    with pytest.raises(ValueError):binding(**{**B,key:value})

def test_path_and_guards():
    source,target=storage_roots(B['account'],'dev'); assert source.startswith('abfss://landing@') and target.startswith('abfss://curated@')
    assert table_path(target,'gold_revenue').endswith('/dea_reference/gold_revenue')
    with pytest.raises(ValueError):table_path(target,'../evil')
    with pytest.raises(ValueError):execute(None,'gold','UNBOUND','dev','yes')
    with pytest.raises(ValueError):execute(None,'gold',B['account'],'prod','yes')
    with pytest.raises(ValueError):execute(None,'gold',B['account'],'dev','no')

def test_notebook_templates():
    import nbformat
    for stage in STAGES:
        raw=json.loads((ROOT/f'notebooks/platform/synapse_{stage}.ipynb').read_text()); assert raw==notebook(ROOT,stage)
        nbformat.validate(nbformat.from_dict(raw));assert 'UNBOUND' in ''.join(raw['cells'][-1]['source'])

def test_cli(tmp_path):
    dest=tmp_path/'requests';args=[sys.executable,'-m','scripts.azure_native_release','--destination',str(dest)]
    for k,v in B.items():args.extend(['--'+k.replace('_','-'),v])
    p=subprocess.run(args,cwd=ROOT,capture_output=True,text=True);assert p.returncode==0,p.stderr
    idx=json.loads((dest/'request-index.json').read_text());assert idx['cloud_mutation_performed'] is False and idx['deployment_authorized'] is False
    assert idx['order']==[*STAGES,'linked-service','pipeline']
    for a in idx['requests'].values():assert a['method']=='PUT' and sha256((dest/a['body']).read_bytes()).hexdigest()==a['sha256']
    before={x.name:x.read_bytes() for x in dest.iterdir()};p=subprocess.run(args,cwd=ROOT,capture_output=True,text=True);assert p.returncode!=0 and before=={x.name:x.read_bytes() for x in dest.iterdir()}

def test_iac_baseline():
    text=(ROOT/'infrastructure/azure/main.tf').read_text()
    for token in ('azurerm_storage_account','azurerm_synapse_workspace','azurerm_synapse_spark_pool','azurerm_data_factory','azurerm_role_assignment','azurerm_private_endpoint','azurerm_synapse_managed_private_endpoint','azurerm_data_factory_managed_private_endpoint','shared_access_key_enabled = false','public_network_access_enabled = false','Storage Blob Data Reader','Storage Blob Data Contributor','release_binding'):
        assert token in text

def test_local_physical_delta(tmp_path):
    if not all(importlib.util.find_spec(m) for m in ('pyspark','delta')):
        if os.getenv('REQUIRE_DELTA')=='1':pytest.fail('Delta runtime is required')
        pytest.skip('Delta runtime is not installed')
    if os.getenv('REQUIRE_DELTA')!='1':pytest.skip('Set REQUIRE_DELTA=1 for the isolated physical lab')
    dest=tmp_path/'delta';env={**os.environ,'PYTHONPATH':str(ROOT/'src')+os.pathsep+str(ROOT)}
    p=subprocess.run([sys.executable,'-m','scripts.run_synapse_local','--destination',str(dest)],cwd=ROOT,env=env,capture_output=True,text=True,timeout=600)
    assert p.returncode==0,p.stderr
    report=json.loads((dest/'validation.json').read_text());assert report['local_delta_data_checks_passed'] and report['logical_replay_matches']
