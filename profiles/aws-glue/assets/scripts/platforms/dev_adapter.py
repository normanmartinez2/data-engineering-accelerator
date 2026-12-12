"""Glue DEV job adapter; existing job defaults only."""
from scripts.dev_adapters import require, name, submission, state_result
PROFILE='aws-glue'

def aws_clients(spec):
    import boto3
    from botocore.config import Config
    session=boto3.Session(region_name=spec['region'])
    cfg=Config(retries={'total_max_attempts':1},connect_timeout=10,read_timeout=45)
    # Explicit public AWS regional endpoints. Do not honor arbitrary SDK endpoint overrides.
    region=spec['region']; suffix='amazonaws.com.cn' if region.startswith('cn-') else 'amazonaws.com'
    sts=session.client('sts',config=cfg,endpoint_url=f'https://sts.{region}.{suffix}')
    require(sts.get_caller_identity()['Account']==spec['account_id'],'AWS caller account differs from approved DEV account')
    return session.client('glue',config=cfg,endpoint_url=f'https://glue.{region}.{suffix}')


def start(s,*,http_call,aws_factory=None):
    client=(aws_factory or aws_clients)(s)
    return submission(name(client.start_job_run(JobName=s['job_name'])['JobRunId']))


def observe(s,run_id,*,http_call,aws_factory=None):
    d=(aws_factory or aws_clients)(s).get_job_run(JobName=s['job_name'],RunId=name(run_id),PredecessorsIncluded=False)['JobRun']
    require(d['Id']==run_id and d['JobName']==s['job_name'],'AWS run identity mismatch')
    raw=d['JobRunState']; state='succeeded' if raw=='SUCCEEDED' else 'failed' if raw in ('FAILED','ERROR','TIMEOUT','STOPPED','EXPIRED') else 'running' if raw in ('STARTING','RUNNING','STOPPING','WAITING') else 'unknown'
    return state_result(state,raw)
