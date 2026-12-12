"""Offline Fabric REST request renderer. No token, network, create, update or run calls."""
import argparse,base64,json,re
from hashlib import sha256
from pathlib import Path
from uuid import UUID
from scripts import profile_registry as registry
ROOT=Path(__file__).resolve().parents[1]
STAGES=('bronze','silver','gold')
ZERO='00000000-0000-0000-0000-000000000000'

def guid(v):
    if not isinstance(v,str) or str(UUID(v))!=v.lower() or UUID(v).int==0: raise ValueError('Canonical nonzero GUID required')
    return v.lower()

def target_name(project,target):
    registry.project_name(project)
    if target not in ('dev','uat'): raise ValueError('Only DEV and UAT supported')
    return 'dea_'+project.replace('-','_')+'_'+target

def as_json(obj): return (json.dumps(obj,indent=2,ensure_ascii=False,sort_keys=True)+'\n').encode('utf-8')

def part(path,content): return {'path':path,'payload':base64.b64encode(content).decode('ascii'),'payloadType':'InlineBase64'}

def notebook(root,stage,workspace=ZERO,lakehouse=ZERO,target='dev'):
    if stage not in STAGES: raise ValueError('Unknown stage')
    def source(path): return (root/path).read_text(encoding='utf-8').replace('\r\n','\n')
    customer=source('src/datalake/customers.py')
    order=source('src/platform_runtime/order_transformations.py').replace('from datalake.customers import silver_customers\n','')
    runtime=source('src/platform_runtime/fabric_job.py').replace('    from platform_runtime.order_transformations import CUSTOMER_FIELDS, ORDER_FIELDS, transform_orders, revenue_by_country\n','')
    call=f'execute(spark, {stage!r}, {workspace!r}, {lakehouse!r}, {target!r}, "yes")\n'
    cells=[{'cell_type':'markdown','metadata':{},'source':['Synthetic DEV/UAT reference. Review resolved IDs before execution. Generated; edit Python sources, not this notebook.'] }]
    for code in (customer,order,runtime,call):
        compile(code,'<fabric-notebook>','exec')
        cells.append({'cell_type':'code','execution_count':None,'metadata':{},'outputs':[],'source':code.splitlines(keepends=True)})
    return {'cells':cells,'metadata':{'kernelspec':{'display_name':'PySpark','language':'python','name':'synapse_pyspark'},'language_info':{'name':'python'}},'nbformat':4,'nbformat_minor':4}

def pipeline_content(workspace,ids):
    workspace=guid(workspace)
    if set(ids)!=set(STAGES) or len({guid(x) for x in ids.values()})!=3: raise ValueError('Three distinct notebook IDs required')
    activities=[]
    for i,stage in enumerate(STAGES):
        activities.append({'name':stage,'type':'TridentNotebook','dependsOn':[] if i==0 else [{'activity':STAGES[i-1],'dependencyConditions':['Succeeded']}],
                           'policy':{'timeout':'0.02:00:00','retry':0,'retryIntervalInSeconds':30,'secureOutput':True,'secureInput':True},
                           'typeProperties':{'notebookId':guid(ids[stage]),'workspaceId':workspace}})
    return {'properties':{'description':'Dedicated synthetic snapshot; do not overlap executions','activities':activities}}

def render(root,step,workspace,target,lakehouse=None,notebook_ids=None):
    project=registry.require_active(root,'azure-fabric'); project=registry.config(root)['project']; name=target_name(project,target);workspace=guid(workspace)
    prefix=f'https://api.fabric.microsoft.com/v1/workspaces/{workspace}'
    if step=='lakehouse':
        return {'lakehouse':{'url':prefix+'/lakehouses','body':{'displayName':name,'description':'Dedicated synthetic DEA reference; no business data','creationPayload':{'enableSchemas':False}}}}
    if step=='notebooks':
        lakehouse=guid(lakehouse)
        return {stage:{'url':prefix+'/notebooks','body':{'displayName':f'{name}_{stage}','description':'Synthetic reference stage','definition':{'format':'ipynb','parts':[part('notebook-content.ipynb',as_json(notebook(root,stage,workspace,lakehouse,target)))]}}} for stage in STAGES}
    if step=='pipeline':
        if not notebook_ids: raise ValueError('Actual notebook IDs required')
        return {'pipeline':{'url':prefix+'/dataPipelines','body':{'displayName':name+'_pipeline','description':'Synthetic snapshot reference; serialize runs','definition':{'parts':[part('pipeline-content.json',as_json(pipeline_content(workspace,notebook_ids)))]}}}}
    raise ValueError('Unknown release step')

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('step',choices=['lakehouse','notebooks','pipeline']);p.add_argument('--workspace-id',required=True);p.add_argument('--target',choices=['dev','uat'],required=True);p.add_argument('--lakehouse-id');p.add_argument('--bronze-id');p.add_argument('--silver-id');p.add_argument('--gold-id');p.add_argument('--destination',required=True);a=p.parse_args(argv)
    try:
        ids={s:getattr(a,s+'_id') for s in STAGES} if a.step=='pipeline' else None
        requests=render(ROOT,a.step,a.workspace_id,a.target,a.lakehouse_id,ids)
        dest=Path(a.destination).expanduser().resolve()
        if dest.exists() or not dest.parent.is_dir() or dest.is_relative_to(ROOT): raise ValueError('Use a new directory outside the repository')
        dest.mkdir(); inventory={}
        for key,req in requests.items():
            filename=key+'.json';payload=as_json(req['body']);(dest/filename).write_bytes(payload)
            inventory[key]={'method':'POST','url':req['url'],'body':filename,'sha256':sha256(payload).hexdigest()}
        (dest/'request-index.json').write_bytes(as_json({'target':a.target,'workspace_id':guid(a.workspace_id),'requests':inventory,'cloud_mutation_performed':False,'deployment_authorized':False}))
        print(f'Prepared {len(requests)} offline request(s). Human review and submission required.')
    except (ValueError,OSError,TypeError) as exc: p.exit(2,f'Release blocked: {exc}\n')
if __name__=='__main__':main()
