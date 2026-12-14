"""RC8: version-pinned release projections and human-only in-place lifecycle.
No network, cloud, Git mutation or automatic approvals. Run writes in a human shell.
"""
from __future__ import annotations
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import tempfile
import tomllib

ROOT=Path(__file__).resolve().parents[1]
LOCK='.dea/version.lock'
EXT='.dea/extensions.json'
TX='.dea/transaction.json'


def require(ok,msg):
    if not ok: raise ValueError(msg)


def sha(data): return hashlib.sha256(data).hexdigest()
def canonical(data): return (json.dumps(data,sort_keys=True,indent=2,ensure_ascii=True)+'\n').encode()
def read_json(path): return json.loads(path.read_text(encoding='utf-8'))


def path(root,rel):
    p=PurePosixPath(rel)
    require(p.parts and not p.is_absolute() and '\\' not in rel and ':' not in rel and all(x not in ('..','.') for x in p.parts),'Unsafe relative path')
    dest=Path(root)/p
    for x in (dest,*dest.parents):
        require(not x.is_symlink() and not getattr(x,'is_junction',lambda:False)(),f'Linked path: {x}')
        try: require(not getattr(x.lstat(),'st_file_attributes',0)&0x400,f'Reparse point: {x}')
        except FileNotFoundError: pass
    return dest


def physical(root):
    from scripts.bootstrap import physical_path
    return physical_path(root,existing=True)


def content(root,rel):
    p=path(root,rel)
    require(not p.exists() or p.is_file(),f'Not a regular file: {rel}')
    return p.read_bytes() if p.exists() else None


def digest(root,rel):
    data=content(root,rel); return sha(data) if data is not None else None


def identity(factory, *, replacements=None):
    from scripts import profile_registry as registry
    factory=physical(factory)
    require(registry.config(factory)['workspace']=='factory','Use an independent factory release')
    require(not path(factory,'.dea/maintenance.json').exists(),'Maintenance checkout is not a released factory')
    registry.validate_workspace(factory)
    inv=read_json(factory/'profiles/export-manifest.json')
    from scripts.init_project import _exportable
    for r in inv['common']+inv['shared_azure']+[r for v in inv['packs'].values() for r in v]: _exportable(r)
    names=set(inv['common'])|{'profiles/export-manifest.json','scripts/init_project.py','scripts/activate_profile.py'}
    for pid,rels in inv['packs'].items():
        names.update(f'profiles/{pid}/assets/{r}' for r in rels)
        names.update(f'profiles/{pid}/{r}' for r in ('profile.yaml','README.md','capabilities.yaml'))
    names.update('profiles/shared/azure-spark/assets/'+r for r in inv['shared_azure'])
    names.add('profiles/azure-databricks/external-skills.yaml')
    replacements=replacements or {}
    require(set(replacements)<=names,'Replacement outside release identity')
    hashes={r:sha(replacements[r]) if r in replacements else digest(factory,r) for r in sorted(names)}
    require(all(hashes.values()),'Incomplete factory release inventory')
    version=tomllib.loads((factory/'pyproject.toml').read_text(encoding='utf-8'))['project']['version']
    return {'version':version,'sha256':sha(canonical(hashes))}


def managed(rel):
    # Runtime/pipeline/IaC/tests and project documentation are customer-owned after generation.
    return (rel.startswith(('.claude/agents/','.claude/skills/','.claude/rules/','scripts/','docs/agentic/'))
            or rel in ('CLAUDE.md','.claude/settings.json','config/security-policy.json','config/knowledge.yaml','profiles/core.yaml','profiles/README.md','.gitignore')) and not rel.startswith(('docs/agentic/examples/','docs/agentic/history/')) and not rel.startswith(('.claude/agents/local-','.claude/skills/local-'))


def projection(root, factory):
    from scripts import profile_registry as registry
    selection=registry.config(root)
    inv=read_json(factory/'profiles/export-manifest.json')
    paths={r for r in inv['common'] if managed(r) and path(root,r).is_file()}
    if selection['workspace']=='project':
        pid=selection['profile']; paths.update(r for r in inv['packs'][pid] if managed(r) and path(root,r).is_file())
        if selection['cloud']=='azure': paths.update(r for r in inv['shared_azure'] if managed(r) and path(root,r).is_file())
    return {r:digest(root,r) for r in sorted(paths)}


def lock_data(root,factory):
    return {'schema_version':1,'release':identity(factory),'managed':projection(root,factory)}


def bind(root,factory):
    require(not path(root,LOCK).exists(),'Release already bound')
    p=path(root,LOCK); p.parent.mkdir(exist_ok=True); p.write_bytes(canonical(lock_data(root,factory)))


def load_lock(root):
    data=read_json(path(root,LOCK))
    require(set(data)=={'schema_version','release','managed'} and data['schema_version']==1,'Invalid release lock')
    require(isinstance(data['managed'],dict) and all(managed(r) and re.fullmatch('[a-f0-9]{64}',v) for r,v in data['managed'].items()),'Invalid managed inventory')
    return data


def status(root):
    require(not path(root,TX).exists(),'Interrupted transaction: human recovery required')
    if not path(root,LOCK).exists(): return {'status':'unbound','note':'Legacy/wizard workspace; do not assume upgrade compatibility'}
    lock=load_lock(root)
    drift=[r for r,h in lock['managed'].items() if digest(root,r)!=h]
    return {'status':'drift' if drift else 'pinned','release':lock['release'],'managed_files':len(lock['managed']),'drift':drift,'extensions':extensions(root),'revalidation_pending':path(root,'.dea/revalidation.json').exists()}


def extension_records(root):
    p=path(root,EXT)
    if not p.exists(): return {'agents':{},'skills':{}}
    data=read_json(p)
    require(set(data)=={'agents','skills'},'Invalid extension registry')
    for kind,items in data.items():
        require(isinstance(items,dict),'Invalid extension list')
        for name,h in items.items():
            require(re.fullmatch(r'local-[a-z][a-z0-9-]{1,48}',name) is not None,'Invalid extension name')
            rel=f'.claude/agents/{name}.md' if kind=='agents' else f'.claude/skills/{name}/SKILL.md'
            require(re.fullmatch('[a-f0-9]{64}',h) and digest(root,rel)==h,f'Extension missing or changed: {name}')
    return data


def extensions(root):
    return {k:sorted(v) for k,v in extension_records(root).items()}


def confirm(plan): return sha(canonical(plan))


def transact(root,changes,validate):
    """Exclusive journal; per-file atomic replace; rollback on ordinary exception.
    External backup persists on abrupt process termination. No concurrency supported.
    """
    root=physical(root); marker=path(root,TX); marker.parent.mkdir(exist_ok=True)
    backup=Path(tempfile.mkdtemp(prefix='.dea-recovery-',dir=root.parent))
    try:
        with marker.open('xb') as f: f.write(canonical({'backup':str(backup),'paths':sorted(changes)}))
    except BaseException:
        backup.rmdir(); raise
    before={}; applied=[]; dirs=[]
    def write(rel,data):
        p=path(root,rel)
        mode=(p.stat().st_mode & 0o777) if p.exists() else (0o755 if rel.endswith('.sh') else 0o600 if rel.startswith(('.dea/','knowledge/')) else 0o644)
        for parent in reversed(p.parents):
            if parent.is_relative_to(root) and not parent.exists(): parent.mkdir(); dirs.append(parent)
        if data is None: p.unlink(); return
        fd,name=tempfile.mkstemp(prefix='.dea-write-',dir=p.parent)
        try:
            with os.fdopen(fd,'wb') as f: f.write(data); f.flush(); os.fsync(f.fileno())
            os.chmod(name,mode)
            os.replace(name,p)
        finally:
            if os.path.exists(name): os.unlink(name)
    try:
        for rel,(expected,data) in changes.items():
            old=content(root,rel); require((sha(old) if old is not None else None)==expected,f'Concurrent change: {rel}')
            before[rel]=old
            if old is not None:
                p=backup/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(old)
        (backup/'inventory.json').write_bytes(canonical({r:sha(b) if b is not None else None for r,b in before.items()}))
        for rel,(expected,data) in changes.items():
            require(digest(root,rel)==expected,f'Concurrent change: {rel}')
            applied.append(rel);write(rel,data)
        validate()
    except BaseException:
        for rel in reversed(applied):
            if before[rel] is None and not path(root,rel).exists(): continue
            write(rel,before[rel])
        for d in reversed(dirs):
            if d.exists() and not any(d.iterdir()): d.rmdir()
        marker.unlink();shutil.rmtree(backup);raise
    marker.unlink();shutil.rmtree(backup)


def validate(root):
    from scripts import profile_registry,security_policy
    profile_registry.validate_workspace(root);require(security_policy.check(root),'Policy drift')


def activation(factory,root,confirmation=None,*,internal=False):
    from scripts import inception, profile_registry as registry
    from scripts.activate_profile import activate
    factory=physical(factory);root=physical(root)
    require((root.parent==factory) if internal else not (root==factory or root.is_relative_to(factory) or factory.is_relative_to(root)),'Independent or explicitly bound internal project required')
    require(status(root)['status']=='pinned','Project must be pinned and clean')
    lock=load_lock(root);require(lock['release']==identity(factory),'Use exact pinned factory release')
    review=inception.reviewed(root)
    require(registry.config(root)['workspace']=='discovery','Only neutral discovery can activate')
    from scripts import increment
    require(not increment.graph(root) and not path(root,'docs/project/foundation/activation.yaml').exists(),'Discovery must have no existing increments or activation receipt')
    # Existing vetted activator runs against isolated destination; only a reviewed delta is applied.
    with tempfile.TemporaryDirectory(prefix='.dea-stage-',dir=factory.parent if internal else root.parent) as tmp:
        stage=Path(tmp)/'implementation';activate(factory,root,stage)
        require(load_lock(stage)['release']==lock['release'],'Release changed during staging')
        changes={}; preserved=[]
        allowed_replace={'config/project-profile.yaml','profiles/README.md'}
        for p in sorted(stage.rglob('*')):
            if not p.is_file(): continue
            rel=p.relative_to(stage).as_posix()
            if rel==LOCK: continue
            new=p.read_bytes(); old=content(root,rel)
            if old==new: continue
            if old is not None and rel not in allowed_replace:
                # Preserve all existing client narrative and reviewed files, including private KB.
                if rel.startswith(('docs/project/','docs/discovery/','knowledge/','docs/planning/')) or rel=='README.md':
                    require(not rel.startswith('docs/project/increments/') and rel!='docs/project/foundation/activation.yaml',f'Existing activation target: {rel}')
                    preserved.append(rel);continue
                if rel=='config/delivery-mode.yaml':
                    import yaml
                    require(yaml.safe_load(old)==yaml.safe_load(new),'Delivery mode changed')
                    preserved.append(rel);continue
                require(False,f'Activation conflict: {rel}')
            changes[rel]=(sha(old) if old is not None else None,new)
        # Lock includes the exact generated projection plus unchanged neutral core assets.
        projected=projection(stage,factory)
        projected.update({r:h for r,h in lock['managed'].items() if r not in projected})
        newlock={'schema_version':1,'release':lock['release'],'managed':projected}
        changes[LOCK]=(digest(root,LOCK),canonical(newlock))
        plan={'operation':'activate','project':str(root),'release':lock['release'],'snapshot':review['snapshot_sha256'],'profile':review['selected_profile'],'preserved':preserved,'changes':{r:[h,sha(b)] for r,(h,b) in changes.items()},'gates_approved':False,'cloud_resources_created':False}
        token=confirm(plan)
        if confirmation is not None:
            require(confirmation==token,'Plan changed; preview and confirm again')
            require(inception.reviewed(root)==review,'Review changed')
            transact(root,changes,lambda:validate(root))
        return plan|{'confirmation_sha256':token,'applied':confirmation is not None}


def update(factory,root,confirmation=None,*,baseline=None):
    from scripts import profile_registry as registry
    from scripts.init_project import initialize
    from scripts import devops,delivery_mode,inception
    factory=physical(factory);root=physical(root)
    require(not (root==factory or root.is_relative_to(factory) or factory.is_relative_to(root)),'Independent project required')
    if baseline is None:
        require(status(root)['status']=='pinned','Project must be pinned and clean')
        old=load_lock(root)
    else:
        require(not path(root,LOCK).exists(),'Already pinned; use update')
        old=baseline
    require(not path(root,'.dea/revalidation.json').exists(),'Resolve previous release revalidation first')
    target=identity(factory)
    def order(v):
        m=re.fullmatch(r'(\d+)\.(\d+)\.(\d+)(?:rc(\d+)(?:\.post(\d+))?)?',v)
        require(m is not None,'Unsupported release version format')
        return tuple(map(int,m.groups()[:3]))+(int(m.group(4)) if m.group(4) else 10**9, int(m.group(5) or 0))
    require(order(target['version'])>order(old['release']['version']),'Update requires a newer, separately versioned release')
    selection=registry.config(root);dc=devops.read(root);mode=delivery_mode.selected(root)['mode']
    with tempfile.TemporaryDirectory(prefix='.dea-update-',dir=root.parent) as tmp:
        stage=Path(tmp)/'project'; initialize(factory,selection['project'],selection['cloud'],selection['platform'],stage,delivery_mode=mode,cicd_provider=dc['provider'],infrastructure_strategy=dc['infrastructure'],delivery_strategy=dc['delivery'])
        new=lock_data(stage,factory); changes={}
        require(new['release']==target,'Release changed during staging')
        if selection['workspace']=='project':
            for filename in ('profile.yaml','capabilities.yaml'):
                rel=f"profiles/{selection['profile']}/{filename}"
                require(digest(root,rel)==digest(stage,rel),'Profile contract changed; manual migration required: '+rel)
        # Schema/runtime changes require manual migration, not an implicit upgrade.
        for rel in ('config/knowledge.yaml','profiles/core.yaml'):
            if rel=='config/knowledge.yaml': require(digest(root,rel)==digest(stage,rel),'Knowledge schema/config change requires manual migration')
        for rel in sorted(set(old['managed'])|set(new['managed'])):
            current=content(root,rel); h=sha(current) if current is not None else None
            require(h==old['managed'].get(rel),f'Unmanaged collision or drift: {rel}')
            data=content(stage,rel) if rel in new['managed'] else None
            if current!=data: changes[rel]=(h,data)
        changes[LOCK]=(digest(root,LOCK),canonical(new))
        if selection['workspace']=='project':
            changes['.dea/revalidation.json']=(None,canonical({'release':target,'review_required':True,'note':'Review affected gates, DEV authorization, QA evidence and CI before resuming.'}))
        plan={'operation':'adopt' if baseline is not None else 'update','project':str(root),'from':old['release'],'to':target,'changes':{r:[h,sha(b) if b is not None else None] for r,(h,b) in changes.items()},'requires_revalidation':True,'gates_approved':False}
        token=confirm(plan)
        if confirmation is not None:
            require(confirmation==token,'Plan changed; preview and confirm again')
            transact(root,changes,lambda:validate(root))
        return plan|{'confirmation_sha256':token,'applied':confirmation is not None}


def extension(root,kind,name,source,confirmation=None):
    import yaml
    root=physical(root); require(status(root)['status']=='pinned','Project must be pinned and clean')
    require(kind in ('agents','skills') and re.fullmatch(r'local-[a-z][a-z0-9-]{1,48}',name) is not None,'Use a local- extension name')
    source=physical(Path(source).parent)/Path(source).name
    require(source.is_relative_to(root/'extensions') and source.suffix=='.md','Use a reviewed Markdown proposal under extensions/')
    text=content(root,source.relative_to(root).as_posix()); require(text is not None and len(text)<=65536,'Invalid proposal size')
    parts=text.decode('utf-8').split('---',2); require(len(parts)==3 and not parts[0].strip(),'Frontmatter required')
    meta=yaml.safe_load(parts[1]);require(isinstance(meta,dict) and set(meta)<= {'name','description','disable-model-invocation'} and meta.get('name')==name and isinstance(meta.get('description'),str),'Extension metadata not permitted')
    if kind=='skills': require(meta.get('disable-model-invocation') is True,'Local skills must be manual')
    else:
        require('disable-model-invocation' not in meta,'Invalid agent metadata')
        # Fixed, least-privilege native agent fields; authors cannot override them.
        meta.update(tools='Read, Glob, Grep',permissionMode='default')
        text=('---\n'+yaml.safe_dump(meta,sort_keys=False,allow_unicode=True)+'---'+parts[2]).encode('utf-8')
    rel=f'.claude/agents/{name}.md' if kind=='agents' else f'.claude/skills/{name}/SKILL.md'
    ext=extension_records(root);old=content(root,rel)
    require(old is None or name in ext[kind],'Unregistered native extension collision')
    ext[kind][name]=sha(text)
    changes={rel:(sha(old) if old is not None else None,text),EXT:(digest(root,EXT),canonical(ext))}
    plan={'operation':'extension','project':str(root),'name':name,'kind':kind,'sha256':sha(text),'changes':{r:[h,sha(b)] for r,(h,b) in changes.items()}};token=confirm(plan)
    if confirmation is not None:
        require(confirmation==token,'Plan changed; preview again');transact(root,changes,lambda:validate(root))
    return plan|{'confirmation_sha256':token,'applied':confirmation is not None}


def adopt(factory,root,previous,confirmation=None):
    """Strict legacy adoption: reconstruct the exact old generated managed baseline first."""
    from scripts import profile_registry as registry,devops,delivery_mode
    from scripts.init_project import initialize
    factory=physical(factory);root=physical(root);previous=physical(previous)
    require(not path(root,LOCK).exists(),'Project already pinned')
    require(not (root==previous or root.is_relative_to(previous) or previous.is_relative_to(root)),'Independent previous release required')
    sel=registry.config(root);dc=devops.read(root);mode=delivery_mode.selected(root)['mode']
    require(sel['workspace'] in ('discovery','project'),'Customer workspace required')
    with tempfile.TemporaryDirectory(prefix='.dea-adopt-',dir=root.parent) as tmp:
        stage=Path(tmp)/'baseline';initialize(previous,sel['project'],sel['cloud'],sel['platform'],stage,delivery_mode=mode,cicd_provider=dc['provider'],infrastructure_strategy=dc['infrastructure'],delivery_strategy=dc['delivery'])
        old=lock_data(stage,previous)
        require(old['release']['version']=='1.0.0rc7','Only RC7 legacy adoption supported')
        drift=[r for r,h in old['managed'].items() if digest(root,r)!=h]
        require(not drift,'Legacy managed drift; manual migration required: '+', '.join(drift))
        return update(factory,root,confirmation,baseline=old)


def maintenance_open(root,confirmation=None):
    from scripts import profile_registry as registry
    root=physical(root);require(registry.config(root)['workspace']=='factory' and (root/'.git').exists(),'Use a separate factory Git checkout')
    rel='.dea/maintenance.json';require(not path(root,rel).exists(),'Maintenance already open')
    plan={'operation':'maintenance-open','checkout':str(root),'release':identity(root),'note':'This checkout cannot be consumed as a release; no agent permission relaxation.'}
    token=confirm(plan)
    if confirmation is not None:
        require(confirmation==token,'Plan changed; preview again');transact(root,{rel:(None,canonical(plan))},lambda:validate(root))
    return plan|{'confirmation_sha256':token,'applied':confirmation is not None}


def maintenance(root,proposal,confirmation=None):
    root=physical(root);require(path(root,'.dea/maintenance.json').is_file(),'Open a separate maintenance checkout first')
    proposal=Path(proposal);require(proposal.is_absolute() and proposal.is_relative_to(root/'maintenance'),'Use a proposal manifest under maintenance/')
    mapping=read_json(path(root,proposal.relative_to(root).as_posix()));require(isinstance(mapping,dict) and 0<len(mapping)<=100,'Invalid scoped proposal')
    changes={}
    denied={'scripts/agent_guard.py','scripts/security_policy.py','scripts/workspace.py','scripts/bootstrap.py','scripts/activate_profile.py','scripts/init_project.py','scripts/increment.py','scripts/dev_run.py'}
    for rel,source in mapping.items():
        require((rel.startswith(('.claude/agents/','.claude/skills/','docs/agentic/','scripts/','tests/unit/')) or rel in ('profiles/core.yaml','profiles/export-manifest.json','CHANGELOG.md','pyproject.toml')) and rel not in denied and not rel.startswith(('docs/agentic/examples/','docs/agentic/history/')),'Sensitive/out-of-scope target: '+rel)
        require(rel.endswith(('.md','.py','.yaml','.json','.toml')) and isinstance(source,str) and source.startswith('maintenance/'),'Use bounded reviewable text only')
        data=content(root,source);require(data is not None and len(data)<=2_000_000,'Invalid proposal file');data.decode('utf-8')
        changes[rel]=(digest(root,rel),data)
    plan={'operation':'maintenance','checkout':str(root),'changes':{r:[h,sha(b)] for r,(h,b) in changes.items()},'publish_authorized':False};token=confirm(plan)
    if confirmation is not None:
        require(confirmation==token,'Plan changed; preview again');transact(root,changes,lambda:validate(root))
    return plan|{'confirmation_sha256':token,'applied':confirmation is not None}


def revalidate(root,reviewer,evidence,confirmation=None):
    root=physical(root);rel='.dea/revalidation.json';require(path(root,rel).is_file(),'No pending release review')
    require(reviewer.strip() and evidence.strip() and len(reviewer)<=200 and len(evidence)<=500,'Human reviewer and evidence reference required')
    require(status(root)['status']=='pinned','Resolve drift first')
    pending=read_json(path(root,rel));plan={'operation':'revalidation','project':str(root),'pending':pending,'reviewer':reviewer,'evidence':evidence,'note':'Human attestation only; no gate or DEV approval created.'};token=confirm(plan)
    if confirmation is not None:
        require(confirmation==token,'Plan changed; preview again');receipt=f'.dea/reviews/{token}.json';transact(root,{receipt:(None,canonical(plan)),rel:(digest(root,rel),None)},lambda:validate(root))
    return plan|{'confirmation_sha256':token,'applied':confirmation is not None}


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__);sub=p.add_subparsers(dest='action',required=True)
    for action in ('status','version','diff','release'):
        q=sub.add_parser(action);q.add_argument('--project',type=Path,default=ROOT)
    for action in ('activate','update','extension','adopt','maintenance-open','maintenance','revalidate'):
        q=sub.add_parser(action);q.add_argument('--project',required=True,type=Path);q.add_argument('--confirm-plan')
        if action=='adopt':q.add_argument('--previous-release',required=True,type=Path)
        if action=='maintenance':q.add_argument('--proposal',required=True,type=Path)
        if action=='revalidate':q.add_argument('--reviewer',required=True);q.add_argument('--evidence',required=True)
        if action=='extension':q.add_argument('--kind',choices=['agents','skills'],required=True);q.add_argument('--name',required=True);q.add_argument('--source',required=True,type=Path)
    a=p.parse_args(argv)
    try:
        if a.action=='release':result=identity(a.project)
        elif a.action in ('status','version','diff'):result=status(physical(a.project))
        elif a.action=='activate':result=activation(ROOT,a.project,a.confirm_plan)
        elif a.action=='update':result=update(ROOT,a.project,a.confirm_plan)
        elif a.action=='adopt':result=adopt(ROOT,a.project,a.previous_release,a.confirm_plan)
        elif a.action=='maintenance-open':result=maintenance_open(a.project,a.confirm_plan)
        elif a.action=='maintenance':result=maintenance(a.project,a.proposal,a.confirm_plan)
        elif a.action=='revalidate':result=revalidate(a.project,a.reviewer,a.evidence,a.confirm_plan)
        else:result=extension(a.project,a.kind,a.name,a.source,a.confirm_plan)
        print(json.dumps(result,indent=2));return 0
    except (ValueError,OSError,KeyError,TypeError,ImportError) as e:p.exit(2,f'Workspace blocked: {e}\n')

if __name__=='__main__':raise SystemExit(main())
