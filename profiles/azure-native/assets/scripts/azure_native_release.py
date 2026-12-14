"""Render reviewed Azure Native REST PUT requests offline; never send them."""
import argparse,json,re
from hashlib import sha256
from pathlib import Path
from uuid import UUID
from scripts import profile_registry as registry
ROOT=Path(__file__).resolve().parents[1]
STAGES=('bronze','silver','gold')

def as_json(obj): return (json.dumps(obj,indent=2,ensure_ascii=False,sort_keys=True)+'\n').encode('utf-8')

def name(value,pattern):
    if not isinstance(value,str) or not re.fullmatch(pattern,value): raise ValueError('Invalid Azure reference name: '+str(value))
    return value

def binding(account,target,workspace,factory,pool,subscription,resource_group):
    if target not in ('dev','uat'): raise ValueError('DEV/UAT only')
    name(account,r'dea[a-z0-9]{3,18}(?:dev|uat)')
    name(workspace,r'dea-[a-z0-9-]{3,34}-(?:dev|uat)')
    name(factory,r'dea-[a-z0-9-]{3,45}-(?:dev|uat)')
    if not all(x.endswith(target) for x in (account,workspace,factory)): raise ValueError('Cross-target binding rejected')
    if workspace != factory or workspace.replace('-', '') != account: raise ValueError('Names must match the dedicated Terraform reference binding')
    name(pool,r'[A-Za-z][A-Za-z0-9]{0,14}')
    name(resource_group,r'[A-Za-z0-9_.()-]{1,90}')
    if resource_group.endswith('.'): raise ValueError('Invalid resource group')
    if not isinstance(subscription,str) or str(UUID(subscription))!=subscription.lower() or UUID(subscription).int==0: raise ValueError('Canonical nonzero subscription GUID required')
    return {'account':account,'target':target,'workspace':workspace,'factory':factory,'pool':pool,'subscription':subscription.lower(),'resource_group':resource_group}

def notebook(root,stage,account='UNBOUND',target='dev'):
    if stage not in STAGES: raise ValueError('Unknown stage')
    def source(path): return (root/path).read_text(encoding='utf-8').replace('\r\n','\n')
    customer=source('src/datalake/customers.py')
    orders=source('src/platform_runtime/order_transformations.py').replace('from datalake.customers import silver_customers\n','')
    runtime=source('src/platform_runtime/synapse_job.py').replace('    from platform_runtime.order_transformations import CUSTOMER_FIELDS, ORDER_FIELDS, transform_orders, revenue_by_country\n','')
    call=f'execute(spark, {stage!r}, {account!r}, {target!r}, "yes")\n'
    cells=[{'cell_type':'markdown','metadata':{},'source':['Synthetic reference; generated from reviewed sources. UNBOUND templates deliberately fail before storage access. Review actual environment before executing.']}]
    for code in (customer,orders,runtime,call):
        compile(code,'<synapse-notebook>','exec')
        cells.append({'cell_type':'code','execution_count':None,'metadata':{},'outputs':[],'source':code.splitlines(keepends=True)})
    return {'cells':cells,'metadata':{'kernelspec':{'display_name':'PySpark','language':'python','name':'synapse_pyspark'},'language_info':{'name':'python'}},'nbformat':4,'nbformat_minor':4}

def pipeline(b):
    acts=[]
    for i,stage in enumerate(STAGES):
        acts.append({'name':stage,'type':'SynapseNotebook','dependsOn':[] if i==0 else [{'activity':STAGES[i-1],'dependencyConditions':['Succeeded']}],
         'policy':{'timeout':'0.02:00:00','retry':0,'retryIntervalInSeconds':30,'secureInput':True,'secureOutput':True},
         'linkedServiceName':{'referenceName':'dea_synapse','type':'LinkedServiceReference'},
         'typeProperties':{'notebook':{'referenceName':f'dea_{b["target"]}_{stage}','type':'NotebookReference'},'sparkPool':{'referenceName':b['pool'],'type':'BigDataPoolReference'},'snapshot':True}})
    return {'properties':{'description':'Dedicated synthetic snapshot; no trigger; inspect partial writes before replay','concurrency':1,'activities':acts}}

def render(root, **kwargs):
    registry.require_active(root,'azure-native'); b=binding(**kwargs)
    arm=f'https://management.azure.com/subscriptions/{b["subscription"]}/resourceGroups/{b["resource_group"]}/providers/'
    wsid=arm.removeprefix('https://management.azure.com')+'Microsoft.Synapse/workspaces/'+b['workspace']
    adf=arm+'Microsoft.DataFactory/factories/'+b['factory']
    syn=f'https://{b["workspace"]}.dev.azuresynapse.net'
    req={}
    for stage in STAGES:
        n=f'dea_{b["target"]}_{stage}';nb=notebook(root,stage,b['account'],b['target'])
        body={'name':n,'properties':{**nb,'description':'Synthetic reference stage','bigDataPool':{'referenceName':b['pool'],'type':'BigDataPoolReference'},'sessionProperties':{'driverMemory':'28g','driverCores':4,'executorMemory':'28g','executorCores':4,'numExecutors':2}}}
        # REST notebook cells use the Synapse NotebookCell shape rather than Jupyter execution_count.
        for cell in body['properties']['cells']: cell.pop('execution_count',None)
        req[stage]={'url':f'{syn}/notebooks/{n}?api-version=2020-12-01','body':body,'audience':'https://dev.azuresynapse.net/'}
    req['linked-service']={'url':adf+'/linkedservices/dea_synapse?api-version=2018-06-01','body':{'properties':{'type':'AzureSynapseArtifacts','typeProperties':{'endpoint':syn,'workspaceResourceId':wsid,'authentication':'MSI'},'connectVia':{'referenceName':'deaManagedIR','type':'IntegrationRuntimeReference'}}},'audience':'https://management.azure.com/'}
    req['pipeline']={'url':adf+f'/pipelines/dea_{b["target"]}_customer_order?api-version=2018-06-01','body':pipeline(b),'audience':'https://management.azure.com/'}
    return b,req

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('account','target','workspace','factory','pool','subscription','resource-group','destination'):p.add_argument('--'+k,required=True)
    args=vars(p.parse_args(argv)); dest=Path(args.pop('destination')).expanduser().resolve()
    try:
        b,requests=render(ROOT,**args)
        if dest.exists() or not dest.parent.is_dir() or dest.is_relative_to(ROOT): raise ValueError('New external directory required')
        dest.mkdir(); inventory={}
        for k,r in requests.items():
            payload=as_json(r['body']); filename=k+'.json';(dest/filename).write_bytes(payload)
            inventory[k]={'method':'PUT','url':r['url'],'audience':r['audience'],'body':filename,'sha256':sha256(payload).hexdigest()}
        (dest/'request-index.json').write_bytes(as_json({'binding':b,'order':[*STAGES,'linked-service','pipeline'],'requests':inventory,'cloud_mutation_performed':False,'deployment_authorized':False}))
        print('Five offline PUT definitions prepared. Human review required; PUT may replace existing resources.')
    except (ValueError,TypeError,OSError) as exc: p.exit(2,f'Release blocked: {exc}\n')
if __name__=='__main__':main()
