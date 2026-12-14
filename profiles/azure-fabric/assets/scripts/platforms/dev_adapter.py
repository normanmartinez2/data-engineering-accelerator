"""Fabric typed notebook/pipeline submission, core job-instance observation."""
from scripts.dev_adapters import require, guid, fabric_base, submission, state_result
PROFILE='azure-fabric'


def start(s,*,http_call,aws_factory=None):
    base=fabric_base(s); kind='notebooks' if s['kind']=='notebook' else 'dataPipelines'
    typed=base.replace('/items/','/'+kind+'/')+'/jobs/execute/instances'
    _,headers=http_call('POST',typed+('?jobType=RunNotebook' if s['kind']=='notebook' else ''),{})
    loc=headers.get('location',''); prefix=base+'/jobs/instances/'
    require(isinstance(loc,str) and loc.startswith(prefix),'Unexpected Fabric operation Location; reconcile in portal')
    delay=headers.get('retry_after','')
    require(not delay or delay.isdigit(),'Invalid Fabric Retry-After')
    return submission(guid(loc[len(prefix):]),int(delay) if delay else 60)


def observe(s,run_id,*,http_call,aws_factory=None):
    d,_=http_call('GET',fabric_base(s)+'/jobs/instances/'+guid(run_id))
    require(guid(d['id'])==guid(run_id) and guid(d['itemId'])==guid(s['item_id']),'Fabric run identity mismatch')
    raw=d['status']; state='succeeded' if raw=='Completed' else 'failed' if raw in ('Failed','Cancelled','Deduped') else 'running' if raw in ('NotStarted','InProgress') else 'unknown'
    return state_result(state,raw)
