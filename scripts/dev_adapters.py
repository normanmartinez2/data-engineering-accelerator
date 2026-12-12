"""Bounded DEV adapters: submit and observe existing approved workloads, never deploy.
Credentials belong to an isolated human operator, not to an agent session.
"""
import json
import os
import re
from urllib import request, error
from pathlib import Path
import importlib.util
from scripts import profile_registry as registry
from uuid import UUID
from scripts.increment import require


def name(value):
    require(isinstance(value,str) and re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.-]{0,127}',value), 'Invalid resource name')
    return value


def guid(value):
    require(isinstance(value,str) and re.fullmatch(r'[0-9a-fA-F-]{36}',value), 'Expected GUID')
    return str(UUID(value))


def positive(value):
    require(type(value) is int and value>0, 'Expected positive numeric ID')
    return value


def binding(profile, spec):
    require(isinstance(spec,dict), 'Invalid provider binding')
    fields={
        'aws-glue':{'account_id','region','job_name'},
        'azure-databricks':{'host','job_id'},
        'azure-fabric':{'workspace_id','item_id','kind'},
        'azure-native':{'subscription_id','resource_group','factory','pipeline'},
    }
    require(profile in fields and set(spec)==fields[profile], 'Invalid selected-profile binding fields')
    if profile=='aws-glue':
        require(isinstance(spec['account_id'],str) and re.fullmatch(r'\d{12}',spec['account_id']), 'Invalid AWS account ID')
        require(isinstance(spec['region'],str) and re.fullmatch(r'[a-z]{2}(?:-[a-z]+)+-\d',spec['region']), 'Invalid AWS region')
        name(spec['job_name'])
    elif profile=='azure-databricks':
        require(isinstance(spec['host'],str) and re.fullmatch(r'https://adb-[0-9]+\.[0-9]+\.azuredatabricks\.net',spec['host']), 'Use the exact Azure Databricks workspace host (public-cloud suffix)')
        positive(spec['job_id'])
    elif profile=='azure-fabric':
        guid(spec['workspace_id']); guid(spec['item_id']); require(spec['kind'] in ('notebook','pipeline'),'Invalid Fabric item kind')
    else:
        guid(spec['subscription_id']); name(spec['resource_group']); name(spec['factory']); name(spec['pipeline'])
    return dict(spec)


class NoRedirect(request.HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):
        return None


def http(method,url,body=None):
    # No URLs from caller input except validated provider endpoints. Never follow Location or redirects blindly.
    token=os.environ.get('DEA_DEV_ACCESS_TOKEN')
    require(token and '\r' not in token and '\n' not in token, 'Operator must supply a short-lived DEA_DEV_ACCESS_TOKEN in an isolated shell')
    req=request.Request(url,data=json.dumps(body).encode() if body is not None else None,method=method,headers={'Authorization':'Bearer '+token,'Content-Type':'application/json','Accept':'application/json'})
    try:
        with request.build_opener(NoRedirect()).open(req,timeout=45) as res:
            raw=res.read(2*1024*1024+1)
            require(len(raw)<=2*1024*1024, 'Provider response exceeds limit')
            value=json.loads(raw) if raw else {}
            require(isinstance(value,dict), 'Invalid provider response')
            return value,{'location':res.headers.get('Location',''), 'retry_after':res.headers.get('Retry-After','')}
    except error.HTTPError as e:
        # Never output provider error bodies (may contain secrets or personal data).
        raise ValueError(f'Provider HTTP {e.code}; inspect authorized platform logs. No automatic retry.') from None
    except (error.URLError,TimeoutError) as e:
        raise ValueError('Provider connection failed or timed out; reconcile ambiguous submissions before any new run') from None


def adf_base(s):
    return f"https://management.azure.com/subscriptions/{guid(s['subscription_id'])}/resourceGroups/{s['resource_group']}/providers/Microsoft.DataFactory/factories/{s['factory']}"


def fabric_base(s):
    return f"https://api.fabric.microsoft.com/v1/workspaces/{guid(s['workspace_id'])}/items/{guid(s['item_id'])}"



def submission(run_id, retry_after=0):
    require(isinstance(run_id,str) and bool(run_id), 'Missing provider run ID')
    require(type(retry_after) is int and 0<=retry_after<=86400,'Invalid provider polling delay')
    return {'run_id':run_id,'retry_after_seconds':retry_after}


def state_result(state,raw):
    return {'status':state,'provider_state':raw if isinstance(raw,str) and re.fullmatch(r'[A-Za-z_:]{1,80}',raw) else 'UNKNOWN'}


def module(profile):
    # No non-selected adapter is installed in a generated project.
    root=Path(__file__).resolve().parents[1]
    require(profile in registry.PROFILE_IDS,'Unknown provider')
    selection=registry.config(root)
    if selection['workspace']=='factory': path=root/'profiles'/profile/'assets/scripts/platforms/dev_adapter.py'
    else:
        require(selection['profile']==profile,'Non-selected DEV adapter rejected')
        path=root/'scripts/platforms/dev_adapter.py'
    require(path.is_file() and not path.is_symlink(),'Selected DEV adapter missing')
    spec=importlib.util.spec_from_file_location('dea_dev_'+profile.replace('-','_'),path)
    mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    require(mod.PROFILE==profile,'DEV adapter profile mismatch')
    return mod


def start(profile,s,*,http_call=http,aws_factory=None):
    s=binding(profile,s)
    require(registry.config()['workspace']=='project' or http_call is not http or aws_factory is not None,'No real provider operations from the factory')
    return module(profile).start(s,http_call=http_call,aws_factory=aws_factory)


def observe(profile,s,run_id,*,http_call=http,aws_factory=None):
    s=binding(profile,s)
    require(registry.config()['workspace']=='project' or http_call is not http or aws_factory is not None,'No real provider operations from the factory')
    return module(profile).observe(s,run_id,http_call=http_call,aws_factory=aws_factory)
