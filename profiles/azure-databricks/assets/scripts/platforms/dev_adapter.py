"""Databricks Jobs API 2.2, existing job defaults only."""
from scripts.dev_adapters import require, positive, submission, state_result
PROFILE='azure-databricks'


def start(s,*,http_call,aws_factory=None):
    data,_=http_call('POST',s['host']+'/api/2.2/jobs/run-now',{'job_id':s['job_id']})
    return submission(str(positive(data['run_id'])))


def observe(s,run_id,*,http_call,aws_factory=None):
    require(isinstance(run_id,str) and run_id.isdigit() and int(run_id)>0,'Invalid Databricks run ID')
    d,_=http_call('GET',s['host']+'/api/2.2/jobs/runs/get?run_id='+run_id)
    require(str(d['run_id'])==run_id and d['job_id']==s['job_id'],'Databricks run identity mismatch')
    lifecycle=d.get('state',{}).get('life_cycle_state','UNKNOWN'); result=d.get('state',{}).get('result_state','')
    raw=lifecycle+(':'+result if result else '')
    state='succeeded' if lifecycle=='TERMINATED' and result=='SUCCESS' else 'failed' if lifecycle in ('TERMINATED','SKIPPED','INTERNAL_ERROR') else 'running' if lifecycle in ('QUEUED','PENDING','RUNNING','TERMINATING','BLOCKED','WAITING_FOR_RETRY') else 'unknown'
    return state_result(state,raw)
