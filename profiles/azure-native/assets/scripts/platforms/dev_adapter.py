"""ADF pipeline CreateRun / PipelineRuns Get, no parameter override."""
from scripts.dev_adapters import require, guid, adf_base, submission, state_result
PROFILE='azure-native'


def start(s,*,http_call,aws_factory=None):
    data,_=http_call('POST',adf_base(s)+f"/pipelines/{s['pipeline']}/createRun?api-version=2018-06-01",{})
    return submission(guid(data['runId']))


def observe(s,run_id,*,http_call,aws_factory=None):
    d,_=http_call('GET',adf_base(s)+'/pipelineruns/'+guid(run_id)+'?api-version=2018-06-01')
    require(guid(d['runId'])==guid(run_id) and d['pipelineName']==s['pipeline'],'ADF run identity mismatch')
    raw=d['status']; state='succeeded' if raw=='Succeeded' else 'failed' if raw in ('Failed','Cancelled') else 'running' if raw in ('Queued','InProgress','Canceling') else 'unknown'
    return state_result(state,raw)
