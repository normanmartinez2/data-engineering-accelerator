"""DEV execution broker. prepare/verify are offline; start/observe are human-only.
No deployment, arbitrary parameters, credential storage, automatic retry or promotion.
"""
import argparse
from datetime import datetime, timezone, timedelta
import hashlib
import json
from pathlib import Path
import re
import sys
import uuid
import yaml
from scripts import increment as inc, dev_adapters as adapter, profile_registry as registry

ROOT=inc.ROOT


def now(): return datetime.now(timezone.utc).isoformat()


def sha(value): return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=True).encode()).hexdigest()


def write(path,value):
    with Path(path).open('x',encoding='utf-8',newline='\n') as f:
        json.dump(value,f,sort_keys=True,indent=2);f.write('\n');f.flush()
        import os
        os.fsync(f.fileno())


def read(path):
    inc.require(not Path(path).is_symlink(),'Linked receipt rejected')
    return json.loads(Path(path).read_text(encoding='utf-8'))


def env(root):
    p=Path(root)/'docs/project/foundation/environments.yaml'; d=inc.load(p)
    inc.require(d.get('schema_version')==1 and set(d)=={'schema_version','LOCAL','DEV','UAT','PROD'},'Invalid environment catalog')
    dev=d['DEV']; pid=registry.config(root)['profile']
    inc.require(dev.get('status')=='ready' and dev.get('profile')==pid and inc.text(dev.get('reviewer')), 'DEV not human-reviewed ready')
    inc.require(inc.stamp(dev.get('reviewed_at'))<=datetime.now(timezone.utc),'DEV readiness date invalid')
    r=dev.get('readiness')
    inc.require(isinstance(r,dict) and set(r)=={'identity','network','compute','source','target','cost'} and all(inc.text(v) for v in r.values()),'DEV readiness requires six reviewed references')
    inc.require(isinstance(dev.get('resources'),dict) and dev['resources'],'No bound DEV workloads')
    for key,s in dev['resources'].items():
        adapter.name(key)
        inc.require(isinstance(s,dict) and set(s)=={'binding','sources','targets','deployment_ref'},'Invalid workload fields')
        adapter.binding(pid,s['binding'])
        for field in ('sources','targets'):
            inc.require(isinstance(s[field],list) and s[field] and all(inc.text(x) for x in s[field]),f'Explicit {field} required')
        inc.require(inc.text(s['deployment_ref']),'Human-reviewed deployment reference required')
    return dev,inc.digest(p)


def grant(root,ident,dev_hash):
    wp=inc.workpack(root,ident); p=wp/'dev-authorization.yaml'; d=inc.load(p)
    inc.require(inc.text(d.get('reviewer')) and d.get('environment_sha256')==dev_hash,'Human DEV authorization missing or environment changed')
    t=datetime.now(timezone.utc)
    inc.require(inc.stamp(d.get('reviewed_at'))<=t<inc.stamp(d.get('expires_at')),'DEV authorization not active')
    inc.require(type(d.get('max_runs')) is int and 0<d['max_runs']<=1000 and isinstance(d.get('workloads'),dict),'Invalid DEV run budget')
    return d,inc.digest(p)


def prepare(root,ident,workload,level,story=None,revision_ref=None):
    root=Path(root).resolve(); wp=inc.workpack(root,ident)
    inc.require(inc.text(revision_ref) and len(revision_ref)<=200, 'Reviewed deployment revision/reference required')
    dev,eh=env(root); g,gh=grant(root,ident,eh)
    inc.require(workload in dev['resources'] and workload in g['workloads'],'Workload is not authorized')
    scope=g['workloads'][workload]; item=dev['resources'][workload]
    inc.require(isinstance(scope,dict) and set(scope)=={'story','levels'} and scope['story']==story and isinstance(scope['levels'],list) and level in scope['levels'],'Story/level outside DEV authorization')
    if level=='spike':
        inc.require(story is None,'Spike is not story acceptance')
        inc.approved(wp,1)
        errors=inc.check_gate(root,ident,'G1'); inc.require(not errors,'G1 readiness failed: '+'; '.join(errors))
        artifacts={}
    else:
        inc.require(level in inc.LEVELS[1:] and isinstance(story,str),'DEV story/pipeline/use-case level required')
        inc.approved(wp,3)
        errors=inc.check_gate(root,ident,'G3'); inc.require(not errors,'G3 readiness failed: '+'; '.join(errors))
        plan=inc.plan(root,ident); s=inc.records(wp,'stories').get(story,{})
        inc.require(s.get('status') in ('ready','in-progress','done'),'Story not ready')
        inc.require(all(inc.records(wp,'stories').get(x,{}).get('status')=='done' for x in s['depends_on']),'Story dependencies not done')
        for dep in s['depends_on']: inc.story_check(root,ident,dep)
        inc.require(level in plan['stories'][story]['levels'],'Level not planned for story')
        artifacts=inc.artifact_hashes(root,plan['stories'][story])
    return {'schema_version':1,'environment':'DEV','project':registry.config(root)['project'],'profile':dev['profile'],'increment':ident,'story':story,'level':level,'workload':workload,'binding':item['binding'],'source_refs':item['sources'],'target_refs':item['targets'],'deployment_ref':item['deployment_ref'],'revision_ref':revision_ref,'source_sha256':artifacts,'environment_sha256':eh,'authorization_sha256':gh,'max_runs':g['max_runs'],'authorization_expires_at':str(g['expires_at']),'deployment_equivalence_verified':False}


def attempt_dir(root,ident,attempt):
    inc.require(isinstance(attempt,str) and re.fullmatch(r'RUN-[A-Za-z0-9][A-Za-z0-9-]{0,63}',attempt),'Use unique attempt ID RUN-...')
    p=inc.workpack(root,ident)/'runs'; a=p/attempt
    inc.require(not p.is_symlink() and not a.is_symlink(),'Linked receipt directory rejected')
    return a


def start(root,ident,workload,level,story,attempt,confirm,revision_ref=None,*,submit=adapter.start):
    p=prepare(root,ident,workload,level,story,revision_ref)
    inc.require(confirm==sha(p),'Plan changed or confirmation hash missing; review again')
    dest=attempt_dir(root,ident,attempt); dest.parent.mkdir(exist_ok=True)
    lock=dest.parent/'.reservation-lock'
    # Reserve quota and attempt atomically across processes. A crashed reservation fails closed.
    lock.mkdir(exist_ok=False)
    try:
        existing=[d for d in dest.parent.iterdir() if d.name.startswith('RUN-')]
        inc.require(len(existing)<p['max_runs'],'DEV authorization run budget exhausted')
        dest.mkdir(exist_ok=False)
        req={'plan':p,'plan_sha256':sha(p),'attempt':attempt,'requested_at':now()}
        write(dest/'request.json',req)
    finally: lock.rmdir()
    # No retry: a transport failure may mean the provider did start the job.
    try:
        submission=submit(p['profile'],p['binding'])
        run_id=submission['run_id']; delay=submission['retry_after_seconds']
        inc.require(isinstance(run_id,str) and bool(run_id) and type(delay) is int and 0<=delay<=86400,'Invalid provider submission')
        result={'status':'submitted','run_id':run_id,'submitted_at':now(),'retry_after_seconds':delay,'request_sha256':inc.digest(dest/'request.json')}
    except Exception:
        result={'status':'submission-unknown','run_id':None,'submitted_at':now(),'request_sha256':inc.digest(dest/'request.json')}
        write(dest/'submission.json',result)
        raise ValueError('Submission not confirmed; inspect provider under operator identity before further execution. Attempt consumed; no automatic retry.') from None
    write(dest/'submission.json',result)
    return {'attempt':attempt,'status':'submitted','run_id':run_id,'retry_after_seconds':delay,'business_validation':False}


def verify_run(root,ident,attempt):
    dest=attempt_dir(root,ident,attempt); req=read(dest/'request.json'); sub=read(dest/'submission.json'); p=req['plan']
    inc.require(req['attempt']==attempt and p['increment']==ident and p['environment']=='DEV' and p['profile']==registry.config(root)['profile'] and p['project']==registry.config(root)['project'],'Run scope mismatch')
    inc.require(sha(p)==req['plan_sha256'] and sub['request_sha256']==inc.digest(dest/'request.json'),'Run receipt hash mismatch')
    inc.require(inc.stamp(req['requested_at'])<=inc.stamp(sub['submitted_at'])<=datetime.now(timezone.utc),'Invalid receipt timestamp')
    inc.require(inc.stamp(req['requested_at'])<inc.stamp(p['authorization_expires_at']),'Request outside authorization')
    state=sub['status']; observed_at=sub['submitted_at']; inc.require(state in ('submitted','submission-unknown'),'Invalid submission state')
    delay=sub.get('retry_after_seconds',0)
    inc.require(type(delay) is int and 0<=delay<=86400,'Invalid polling delay')
    not_before=inc.stamp(sub['submitted_at'])+timedelta(seconds=delay)
    prior=inc.digest(dest/'submission.json')
    for i,f in enumerate(sorted(dest.glob('observation-*.json')),1):
        inc.require(f.name==f'observation-{i:04d}.json','Observation sequence incomplete')
        event=read(f)
        inc.require(state in ('submitted','running','unknown') and sub['run_id'] and event['run_id']==sub['run_id'] and event['previous_sha256']==prior,'Observation chain mismatch')
        inc.require(event['status'] in ('running','unknown','failed','succeeded') and max(not_before,inc.stamp(observed_at))<=inc.stamp(event['observed_at'])<=datetime.now(timezone.utc),'Invalid observed state/time')
        state=event['status']; observed_at=event['observed_at']; prior=inc.digest(f)
    return {'attempt':attempt,'plan':p,'run_id':sub['run_id'],'status':state,'observed_at':observed_at,'receipt_sha256':prior,'poll_not_before':not_before.isoformat(),'business_validation':False,'authenticity_verified':False,'approval_granted':False}


def observe(root,ident,attempt,*,query=adapter.observe):
    v=verify_run(root,ident,attempt); p=v['plan']
    inc.require(v['status'] in ('submitted','running','unknown') and v['run_id'],'Run not observable or already terminal')
    inc.require(datetime.now(timezone.utc)>=inc.stamp(v['poll_not_before']),'Provider Retry-After not elapsed')
    # Allow monitoring after grant expiry, but never silently switch the environment binding.
    _,eh=env(root); inc.require(eh==p['environment_sha256'],'DEV binding changed; monitor manually')
    dest=attempt_dir(root,ident,attempt)
    n=len(list(dest.glob('observation-*.json')))+1
    inc.require(n<=9999,'Observation budget exhausted')
    data=query(p['profile'],p['binding'],v['run_id'])
    inc.require(data.get('status') in ('running','unknown','failed','succeeded'),'Invalid provider observation')
    event={'status':data['status'],'provider_state':data['provider_state'],'run_id':v['run_id'],'previous_sha256':v['receipt_sha256'],'observed_at':now()}
    write(dest/f'observation-{n:04d}.json',event)
    return verify_run(root,ident,attempt)


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__); sub=p.add_subparsers(dest='command',required=True)
    for cmd in ('prepare','start','observe','verify','environment-hash'):
        q=sub.add_parser(cmd)
        if cmd!='environment-hash':q.add_argument('--increment',required=True)
        if cmd in ('prepare','start'):
            q.add_argument('--workload',required=True);q.add_argument('--story');q.add_argument('--revision-ref',required=True);q.add_argument('--level',choices=('spike',*inc.LEVELS[1:]),required=True)
        if cmd in ('start','observe','verify'):q.add_argument('--attempt',required=True)
        if cmd=='start':q.add_argument('--confirm',required=True,help='Exact hash of reviewed plan')
    a=p.parse_args(argv)
    try:
        if a.command=='prepare':
            v=prepare(ROOT,a.increment,a.workload,a.level,a.story,a.revision_ref); out={'plan':v,'confirmation_sha256':sha(v),'operator_execution_required':True}
        elif a.command=='environment-hash':
            _,h=env(ROOT);out={'environment_sha256':h}
        elif a.command=='start':out=start(ROOT,a.increment,a.workload,a.level,a.story,a.attempt,a.confirm,a.revision_ref)
        elif a.command=='observe':out=observe(ROOT,a.increment,a.attempt)
        else:out=verify_run(ROOT,a.increment,a.attempt)
        print(json.dumps(out,indent=2)); return 0
    except (ValueError,OSError,KeyError,TypeError,yaml.YAMLError) as exc: p.exit(2,f'DEV operation blocked: {exc}\n')
    except Exception: p.exit(2,'DEV operation failed; inspect authorized provider console. No automatic retry.\n')

if __name__=='__main__': raise SystemExit(main())
