"""RC9 self-contained single-project instance. No network, Git or cloud mutation.
The outer directory is the Claude workspace; the direct child owns project data.
Human-only lifecycle writes use preview/confirmation; native projections never bypass policy.
"""
from __future__ import annotations
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from contextlib import contextmanager
from scripts import workspace as ws

ROOT=Path(__file__).resolve().parents[1]
MARK='.dea/instance.json'
PENDING='.dea/instance-operation.json'
OVERLAY='.dea/instance-native.json'
INVENTORY='metadata/instance-release.json'
LOCAL='.dea/instance-overrides.json'


def require(ok,msg): ws.require(ok,msg)


def bound(root):
    """Standard-library-only resolver for the hook. Do not follow links/reparse points."""
    root=Path(root).resolve()
    marker=ws.path(root,MARK)
    if not marker.exists(): return None
    d=ws.read_json(marker)
    require(set(d)=={'schema_version','project'} and d['schema_version']==1,'Invalid instance binding')
    name=d['project']
    require(isinstance(name,str) and re.fullmatch(r'[a-z][a-z0-9-]{2,62}',name) and not name.endswith('-') and name not in {'con','prn','aux','nul'} and not re.fullmatch(r'(?:com|lpt)[1-9]',name),'Invalid bound project code')
    child=ws.path(root,name)
    require(child.is_dir() and child.parent==root,'Bound internal project is missing')
    return child


def project(root):
    from scripts import profile_registry as registry
    child=bound(root);require(child is not None,'Initialize this instance first')
    require(registry.config(child)['project']==child.name,'Project identity mismatch')
    return child


def idle(root):
    require(not ws.path(root,PENDING).exists() and not ws.path(root,ws.TX).exists(),'Interrupted/active instance operation; human recovery required')
    child=bound(root)
    if child is not None: require(not ws.path(child,ws.TX).exists(),'Interrupted child operation; human recovery required')


def native_files(root):
    return {p.relative_to(root).as_posix():ws.digest(root,p.relative_to(root).as_posix()) for folder in ('agents','skills','rules') for p in (root/'.claude'/folder).rglob('*') if p.is_file()}


def base_native(root):
    inv=ws.read_json(ws.path(root,'profiles/export-manifest.json'))
    return {r for r in inv['common'] if r.startswith(('.claude/agents/','.claude/skills/','.claude/rules/'))}


def overlay(root):
    p=ws.path(root,OVERLAY)
    if not p.exists(): return {}
    data=ws.read_json(p)
    require(isinstance(data,dict) and all(isinstance(r,str) and r.startswith(('.claude/agents/','.claude/skills/','.claude/rules/')) and r not in base_native(root) and isinstance(h,str) and re.fullmatch('[a-f0-9]{64}',h) for r,h in data.items()),'Invalid native projection registry')
    return data


def native_delta(root,child):
    base=base_native(root); old=overlay(root); actual=native_files(root); target=native_files(child)
    require(set(actual)==base|set(old),'Unregistered native file in outer workspace')
    require(all(actual[r]==old[r] for r in old),'Outer native projection drift')
    require(base<=set(target) and all(actual[r]==target[r] for r in base),'Common native components differ; update or repair required')
    new={r:h for r,h in target.items() if r not in base}
    changes={r:(old.get(r),ws.content(child,r) if r in new else None) for r in sorted(set(old)|set(new)) if old.get(r)!=new.get(r)}
    b=ws.canonical(new)
    if ws.content(root,OVERLAY)!=b: changes[OVERLAY]=(ws.digest(root,OVERLAY),b)
    return changes


def verify(root,child):
    require(not native_delta(root,child),'Native projection needs human synchronization')
    require(ws.load_lock(child)['release']==ws.identity(root),'Outer release differs from project pin')
    require(ws.status(child)['status']=='pinned','Managed child drift; human repair required')
    ws.validate(child)


@contextmanager
def operation(root,label):
    """Leave marker on unexpected interruption/failure; fail closed, never retry blindly."""
    idle(root)
    p=ws.path(root,PENDING);p.parent.mkdir(exist_ok=True)
    with p.open('xb') as f: f.write(ws.canonical({'operation':label,'note':'If interrupted, restore verified backup or review both outer and child state before human recovery.'}))
    try:
        yield
    except BaseException:
        raise
    else: p.unlink()


def sync_native(root,child):
    changes=native_delta(root,child)
    if changes: ws.transact(root,changes,lambda:verify(root,child))
    else: verify(root,child)


def preview(root,name,**opts):
    from scripts import profile_registry as registry, bootstrap, init_project
    root=ws.physical(root);idle(root)
    require(registry.config(root)['workspace']=='factory','Use extracted RC9 distribution root')
    require(bound(root) is None,'One instance — one project; extract another ZIP for a new client')
    require(not any((p/'.git').exists() or (p/'.git').is_symlink() for p in (root,*root.parents)),'Use a fresh extracted distribution outside Git checkouts')
    release_inventory(root)
    name=registry.project_name(name); dest=ws.path(root,name)
    require(not dest.exists() and not any(p.name.casefold()==name.casefold() for p in root.iterdir()),'Destination collides with existing instance asset')
    opts=dict(project_type='greenfield',delivery_mode='standard',client='',description='',cicd_provider='pending',infrastructure_strategy='pending',delivery_strategy='manual')|opts
    for k,m in (('client',200),('description',2000)):
        v=opts[k];require(isinstance(v,str) and len(v)<=m and all(ord(c)>=32 for c in v),'Invalid bounded alias/description')
    require(opts['project_type'] in ('greenfield','evolution','migration','assessment-only'),'Invalid project type')
    # Explicit internal flag is only used by this entry point; legacy initializer remains independent.
    plan=init_project.initialize(root,name,None,None,dest,dry_run=True,internal=True,**opts)
    body={'operation':'instance-create','instance':str(root),'project':name,'release':ws.identity(root),'options':opts,'plan':plan}
    return body|{'confirmation_sha256':ws.confirm(body)}


def create(root,name,confirmation,**opts):
    from scripts import bootstrap,init_project,security_policy
    root=ws.physical(root);plan=preview(root,name,**opts)
    require(confirmation==plan['confirmation_sha256'],'Confirmation mismatch; review fresh preview')
    require(security_policy.check(root) and bootstrap.doctor(root)['ready'],'Doctor failed; human repair required')
    with operation(root,'initialize'):
        result=init_project.initialize(root,name,None,None,root/name,internal=True,**plan['options'])
        require(ws.load_lock(root/name)['release']==plan['release'],'Release changed during creation')
        changes={MARK:(None,ws.canonical({'schema_version':1,'project':name})),OVERLAY:(None,ws.canonical({}))}
        ws.transact(root,changes,lambda:verify(root,root/name))
    return {'status':'discovery-ready','instance':str(root),'project_path':str(root/name),'initialization':result,'gates_approved':False,'git_initialized':False,'next':'Remain in the SAME outer Claude workspace; run /dea-start. All project paths resolve under the internal project.'}


def start(root):
    from scripts import bootstrap
    root=ws.physical(root);idle(root);child=bound(root)
    if child is None:
        info=bootstrap.start(root)
        return info|{'instance':str(root),'next':'Run /dea-doctor then /dea-init in this extracted distribution. No external destination.'} if info['workspace']['workspace']=='factory' else info
    child=project(root);verify(root,child)
    info=bootstrap.start(child)
    info['next']=('Run python -m scripts.instance run scripts.context_plan --global-discovery; choose authorized inputs and draft Discovery. Human review/activation only. Assessment-only never activates.' if info['workspace']['workspace']=='discovery' else 'Select an actual increment and story; run python -m scripts.instance run scripts.context_plan with the actual gate. Recorded gates are not validated.')
    return info|{'instance':str(root),'project_path':str(child),'same_workspace':True,'command_prefix':'python -m scripts.instance run <module>','next_scope':f'All customer paths are relative to {child.name}/. Remain in the outer Code workspace.'}


def doctor(root):
    from scripts import bootstrap
    root=ws.physical(root);idle(root)
    report=bootstrap.doctor(root);child=bound(root)
    if child is not None:
        try: child=project(root);verify(root,child); inner=bootstrap.doctor(child);report['project_doctor']=inner;report['ready']=report['ready'] and inner['ready']
        except (ValueError,OSError,RuntimeError,KeyError,TypeError) as e: report['ready']=False;report['instance_error']=str(e)
    report.update(instance=str(root),project_path=str(child) if child else None,mode='self-contained')
    return report


def activate(root,confirmation=None):
    root=ws.physical(root);idle(root);child=project(root);verify(root,child)
    plan=ws.activation(root,child,internal=True)
    body={'operation':'instance-activate','instance':str(root),'project':str(child),'child_plan':plan['confirmation_sha256'],'changes':plan['changes'],'profile':plan['profile'],'gates_approved':False}
    token=ws.confirm(body)
    if confirmation is not None:
        require(confirmation==token,'Plan changed; preview again')
        with operation(root,'activate'):
            ws.activation(root,child,plan['confirmation_sha256'],internal=True)
            sync_native(root,child)
    return body|{'confirmation_sha256':token,'applied':confirmation is not None,'next':'Restart Code at the same OUTER directory to load selected profile skills.'}


def extension(root,kind,name,source,confirmation=None):
    root=ws.physical(root);idle(root);child=project(root);verify(root,child)
    plan=ws.extension(child,kind,name,source)
    body={'operation':'instance-extension','instance':str(root),'child_plan':plan['confirmation_sha256'],'kind':kind,'name':name,'changes':plan['changes']};token=ws.confirm(body)
    if confirmation is not None:
        require(confirmation==token,'Plan changed; preview again')
        with operation(root,'extension'):
            ws.extension(child,kind,name,source,plan['confirmation_sha256']);sync_native(root,child)
    return body|{'confirmation_sha256':token,'applied':confirmation is not None,'next':'Restart Code at the same outer directory.'}


def run(root,module,args):
    root=ws.physical(root);idle(root);child=project(root);verify(root,child)
    require(module in ('pytest','ruff') or re.fullmatch(r'scripts\.[a-z][a-z0-9_]*(?:\.[a-z][a-z0-9_]*)*',module),'Use an installed Python module or project script module')
    if module.startswith('scripts.'):
        rel=module.replace('.','/')+'.py';require(ws.path(child,rel).is_file(),'Module is not present in the selected project')
        require(module not in ('scripts.instance','scripts.agent_guard','scripts.security_policy','scripts.claude_preflight','scripts.init_project','scripts.activate_profile'),'Use the documented independent human workflow')
    for value in args:
        candidate=value.split('=',1)[-1] if value.startswith('--') and '=' in value else value
        if candidate.startswith(('--','-')):continue
        pp=Path(candidate)
        require('..' not in pp.parts and '..' not in candidate.replace('\\','/').split('/'),'Parent traversal is forbidden in runner arguments')
        if pp.is_absolute() or re.match(r'^[A-Za-z]:[\\/]',candidate):
            require(pp.is_absolute() and pp.resolve().is_relative_to(child),'Runner absolute paths must remain in the internal project')
    env=os.environ.copy();env.pop('PYTHONPATH',None)
    return subprocess.call([sys.executable,'-m',module,*args],cwd=child,env=env)


def release_inventory(root, *, check=True):
    d=ws.read_json(ws.path(root,INVENTORY))
    require(set(d)=={'schema_version','files'} and d['schema_version']==1 and isinstance(d['files'],dict),'Invalid release inventory')
    files=d['files']; require(INVENTORY not in files and MARK not in files and all(isinstance(r,str) and not r.startswith(('.dea/','knowledge/private/','knowledge/inbox/','knowledge/.index/','maintenance/','extensions/')) and re.fullmatch('[a-f0-9]{64}',h) for r,h in files.items()),'Invalid release inventory entry')
    for r in files:
        parts=Path(r).parts
        require(not any(x in ('.git','.venv','.terraform','__pycache__','.pytest_cache') or x.endswith(('.pem','.tfstate','.tfplan')) or (x.startswith('.env') and x!='.env.example') for x in parts),'Private/unsafe release inventory path')
        ws.path(root,r)
    if check:
        require(all(ws.digest(root,r)==h for r,h in files.items()),'Distribution inventory drift; resolve local changes before updating')
    return files


def update(root,release,confirmation=None):
    """Apply both the outer distribution and child projection as one journaled delta."""
    from scripts import init_project,profile_registry as registry,devops,delivery_mode
    root=ws.physical(root);release=ws.physical(release);idle(root);child=project(root);verify(root,child)
    require(not (release==root or release.is_relative_to(root) or root.is_relative_to(release)),'New release must be separately extracted')
    require(bound(release) is None and not ws.path(release,LOCAL).exists(),'Use an unused official release')
    require(not ws.path(root,LOCAL).exists(),'Local maintenance overrides exist; reconcile with official release before updating')
    oldfiles=release_inventory(root);newfiles=release_inventory(release)
    plan=ws.update(release,child)
    sel=registry.config(child);dc=devops.read(child);mode=delivery_mode.selected(child)['mode']
    with tempfile.TemporaryDirectory(prefix='.dea-instance-update-',dir=root.parent) as tmp:
        stage=Path(tmp)/'project';init_project.initialize(release,sel['project'],sel['cloud'],sel['platform'],stage,delivery_mode=mode,cicd_provider=dc['provider'],infrastructure_strategy=dc['infrastructure'],delivery_strategy=dc['delivery'])
        child_changes={}
        newlock=ws.lock_data(stage,release)
        for r,(before,after) in plan['changes'].items():
            if r==ws.LOCK: data=ws.canonical(newlock)
            elif r=='.dea/revalidation.json':data=ws.canonical({'release':plan['to'],'review_required':True,'note':'Review affected gates, DEV authorization, QA evidence and CI before resuming.'})
            elif after is None:data=None
            else:data=ws.content(stage,r)
            require((ws.sha(data) if data is not None else None)==after,'Generated child delta differs from reviewed plan: '+r)
            child_changes[f'{child.name}/{r}']=(before,data)
        # Outer native extras are exactly selected profile and registered local/external skills.
        oldoverlay=overlay(root); oldmanaged=ws.load_lock(child)['managed']; childnative=native_files(child)
        newnative=native_files(stage);stage_native=set(newnative)
        for r,h in childnative.items():
            if r not in oldmanaged:
                require(r not in newnative or newnative[r]==h,'Extension collides with new native component: '+r)
                newnative[r]=h
        newbase=base_native(release);newoverlay={r:h for r,h in newnative.items() if r not in newbase}
        changes={}
        for r in sorted(set(oldfiles)|set(newfiles)|set(oldoverlay)|set(newoverlay)):
            require(not r.startswith(child.name+'/') and r!=child.name,'New distribution collides with customer project')
            before=oldoverlay.get(r,oldfiles.get(r));actual=ws.digest(root,r)
            require(actual==before,'Unmanaged outer collision or drift: '+r)
            if r in newoverlay:
                data=ws.content(stage,r) if r in stage_native else ws.content(child,r)
                require(ws.sha(data)==newoverlay[r],'Native update content mismatch')
            else:data=ws.content(release,r) if r in newfiles else None
            after=ws.sha(data) if data is not None else None
            if actual!=after:changes[r]=(actual,data)
        changes[INVENTORY]=(ws.digest(root,INVENTORY),ws.content(release,INVENTORY))
        changes[OVERLAY]=(ws.digest(root,OVERLAY),ws.canonical(newoverlay))
        changes.update(child_changes)
        body={'operation':'instance-update','instance':str(root),'candidate':str(release),'from':plan['from'],'to':plan['to'],'changes':{r:[h,ws.sha(b) if b is not None else None] for r,(h,b) in changes.items()},'requires_revalidation':True,'gates_approved':False};token=ws.confirm(body)
        if confirmation is not None:
            require(confirmation==token,'Plan changed; preview again')
            with operation(root,'update'):
                ws.transact(root,changes,lambda:verify(root,child))
        return body|{'confirmation_sha256':token,'applied':confirmation is not None,'next':'Reinstall reviewed dependencies if required, revalidate and restart Code at the same outer directory.'}


def maintenance(root,proposal,confirmation=None):
    """Reviewed local modifications to existing common agent/skill Markdown only.
    Security, scripts, metadata, profile contracts and approvals are not mutable here.
    """
    root=ws.physical(root);idle(root);child=project(root);verify(root,child)
    proposal=Path(proposal);require(proposal.is_absolute() and proposal.is_relative_to(child/'extensions'),'Use absolute reviewed proposal manifest under project extensions/')
    mapping=ws.read_json(ws.path(child,proposal.relative_to(child).as_posix()));require(isinstance(mapping,dict) and 0<len(mapping)<=50,'Invalid proposal mapping')
    base=base_native(root);baseline=release_inventory(root,check=False);lock=ws.load_lock(child);patch={};changes={}
    for r,source in mapping.items():
        require(r in base and r in lock['managed'] and r.startswith(('.claude/agents/','.claude/skills/')) and r.endswith('.md'),'Only existing common agent/skill Markdown is supported')
        require(isinstance(source,str) and source.startswith('extensions/'),'Use reviewed project-local proposal files')
        data=ws.content(child,source);old=ws.content(root,r);require(data is not None and len(data)<=2_000_000,'Invalid proposal content')
        a=old.decode('utf-8');b=data.decode('utf-8')
        if a.startswith('---'):require(b.startswith('---') and a.split('---',2)[1]==b.split('---',2)[1],'Native frontmatter must remain identical')
        patch[r]=data;changes[r]=(ws.digest(root,r),data);changes[f'{child.name}/{r}']=(ws.digest(child,r),data);lock['managed'][r]=ws.sha(data)
    lock['release']=ws.identity(root,replacements=patch);changes[f'{child.name}/{ws.LOCK}']=(ws.digest(child,ws.LOCK),ws.canonical(lock))
    overrides={r:ws.sha(patch[r]) if r in patch else ws.digest(root,r) for r in base if (ws.sha(patch[r]) if r in patch else ws.digest(root,r))!=baseline.get(r)}
    from scripts import profile_registry as registry
    if registry.config(child)['workspace']=='project':
        pending='.dea/revalidation.json';changes[f'{child.name}/{pending}']=(ws.digest(child,pending),ws.canonical({'release':lock['release'],'review_required':True,'note':'Review local maintenance impact on gates, DEV authorization, QA evidence and CI.'}))
    changes[LOCAL]=(ws.digest(root,LOCAL),ws.canonical(overrides) if overrides else None)
    if changes[LOCAL]==(None,None):del changes[LOCAL]
    body={'operation':'instance-maintenance','instance':str(root),'changes':{r:[h,ws.sha(b) if b is not None else None] for r,(h,b) in changes.items()},'local_release':lock['release'],'publish_authorized':False};token=ws.confirm(body)
    if confirmation is not None:
        require(confirmation==token,'Plan changed; preview again')
        with operation(root,'local-maintenance'):
            ws.transact(root,changes,lambda:verify(root,child))
    return body|{'confirmation_sha256':token,'applied':confirmation is not None,'next':'Restart Code, review impacted design/evidence. Reconcile overrides before upgrading; nothing is published.'}


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='action',required=True)
    for a in ('doctor','start','status'):sub.add_parser(a)
    for a in ('preview','create'):
        q=sub.add_parser(a);q.add_argument('--name',required=True);q.add_argument('--project-type',choices=['greenfield','evolution','migration','assessment-only'],default='greenfield');q.add_argument('--delivery-mode',choices=['lightweight','standard','enterprise'],default='standard');q.add_argument('--client',default='');q.add_argument('--description',default='');q.add_argument('--cicd-provider',choices=['github','azure-devops','existing','pending'],default='pending');q.add_argument('--infrastructure-strategy',choices=['terraform','existing','pending'],default='pending');q.add_argument('--delivery-strategy',choices=['controlled','manual','existing'],default='manual')
        if a=='create':q.add_argument('--confirm-plan',required=True)
    q=sub.add_parser('activate');q.add_argument('--confirm-plan')
    q=sub.add_parser('extension');q.add_argument('--kind',choices=['agents','skills'],required=True);q.add_argument('--name',required=True);q.add_argument('--source',required=True,type=Path);q.add_argument('--confirm-plan')
    q=sub.add_parser('run');q.add_argument('module');q.add_argument('args',nargs=argparse.REMAINDER)
    q=sub.add_parser('update');q.add_argument('--release',type=Path,required=True);q.add_argument('--confirm-plan')
    q=sub.add_parser('maintenance');q.add_argument('--proposal',type=Path,required=True);q.add_argument('--confirm-plan')
    a=vars(p.parse_args(argv));action=a.pop('action')
    try:
        if action=='run':return run(ROOT,**a)
        if action=='doctor':result=doctor(ROOT)
        elif action=='start':result=start(ROOT)
        elif action=='status':
            idle(ROOT);child=bound(ROOT)
            if child is None:
                from scripts import profile_registry as registry
                result=ws.identity(ROOT) if registry.config(ROOT)['workspace']=='factory' else ws.status(ROOT)
            else:
                child=project(ROOT);result=ws.status(child)|{'instance':str(ROOT),'project_path':str(child)}
                try: verify(ROOT,child)
                except (ValueError,OSError,KeyError,TypeError) as e:result['instance_error']=str(e)
        elif action=='preview':result=preview(ROOT,**a)
        else:
            confirmation=a.pop('confirm_plan',None)
            result=globals()[action](ROOT,confirmation=confirmation,**a)
        print(json.dumps(result,indent=2,ensure_ascii=True));return 2 if result.get('ready') is False else 0
    except (ValueError,OSError,RuntimeError,KeyError,TypeError,ImportError) as e:p.exit(2,f'Instance blocked: {e}\n')

if __name__=='__main__':raise SystemExit(main())
