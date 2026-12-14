"""Neutral project discovery, reviewed scope and non-destructive profile handoff (offline)."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import sys
import yaml
from scripts import profile_registry as registry

ROOT = Path(__file__).resolve().parents[1]
BASE = 'docs/project/foundation'
PLAN = BASE + '/inception.yaml'
REVIEW = BASE + '/inception-review.yaml'
TYPES = ('greenfield', 'evolution', 'migration', 'assessment-only')
NOTES = ('discovery.md', 'architecture.md', 'security.md')
EXTENSIONS = {'.md', '.txt', '.csv', '.json', '.yaml', '.yml', '.pdf', '.docx', '.xlsx', '.pptx', '.png', '.jpg', '.jpeg'}


def require(ok, message):
    if not ok:
        raise registry.ProfileError(message)


def text(value):
    return isinstance(value, str) and bool(value.strip()) and value.strip().lower() not in ('tbd', 'pending', 'unknown')


def read(root, rel):
    return registry._read(root, rel)


def write(path, data):
    with Path(path).open('x', encoding='utf-8', newline='\n') as f:
        yaml.safe_dump(data, f, sort_keys=False, allow_unicode=True)


def initialize_records(root, project_type, client='', description=''):
    require(project_type in TYPES, 'Invalid project type')
    base = Path(root)/BASE
    write(base/'inception.yaml', {'schema_version':1, 'project_type':project_type, 'client':client,
        'description':description, 'objectives':[], 'stakeholders':[], 'sources':[], 'gaps':[],
        'use_cases':[], 'technology':{'options':[], 'selected':None, 'rationale':None}, 'increments':[]})
    write(base/'inception-review.yaml', {'decision':None, 'reviewer':None, 'reviewed_at':None, 'snapshot_sha256':None})


def snapshot(root):
    """Hash exact bytes of explicit handoff inputs, never credentials, Git or arbitrary files."""
    from scripts.increment import safe_file, digest
    root = Path(root).resolve()
    paths = [PLAN, BASE+'/platform-candidates.yaml', *(BASE+'/'+n for n in NOTES), 'docs/project/roadmap.md', 'docs/project/project-status.md']
    if (root/'config/devops.yaml').exists(): paths.append('config/devops.yaml')
    from scripts import project_kb
    if (root/project_kb.CONFIG).is_file() and (root/project_kb.STATE).is_file():
        project_kb.load(root)
        require(not project_kb.blockers(root,'global'),'Resolve approved/applied knowledge changes before inception review')
        paths.append(project_kb.STATE)
    for folder in ('docs/discovery/inputs', 'docs/discovery/meetings', 'docs/discovery/assessments'):
        base = root/folder
        if not base.exists(): continue
        require(not base.is_symlink(), 'Linked discovery folder forbidden')
        for p in sorted(base.rglob('*')):
            require(not p.is_symlink(), 'Linked discovery input forbidden')
            if p.is_file():
                require(p.suffix.lower() in EXTENSIONS and all(not x.startswith('.') for x in p.relative_to(base).parts), f'Unsupported discovery file: {p.name}')
                paths.append(p.relative_to(root).as_posix())
    require(len(paths)<=1000, 'Discovery snapshot exceeds 1000 files')
    require(len({x.casefold() for x in paths})==len(set(paths)), 'Case-insensitive path collision in discovery')
    files = {}; total = 0
    for rel in sorted(set(paths)):
        p = safe_file(root, rel); total += p.stat().st_size
        require(total<=512*1024*1024, 'Discovery snapshot exceeds 512 MiB')
        files[rel]=digest(p)
    # Bind metadata and mode to prevent cross-project approval reuse.
    envelope={'selection':registry.config(root), 'delivery':read(root,'config/delivery-mode.yaml'), 'files':files}
    return {'files':files,'sha256':hashlib.sha256(json.dumps(envelope,sort_keys=True,separators=(',',':')).encode()).hexdigest()}


def indexed(items, pattern, label):
    require(isinstance(items,list), f'{label} must be a list')
    out={}
    for item in items:
        require(isinstance(item,dict) and isinstance(item.get('id'),str) and re.fullmatch(pattern,item['id']), f'Invalid {label} ID')
        require(item['id'] not in out, f'Duplicate {label} ID')
        out[item['id']]=item
    return out


def refs(values, allowed, label, empty=False):
    require(isinstance(values,list) and (empty or bool(values)) and all(isinstance(v,str) for v in values), f'{label}: list of references required')
    require(len(set(values))==len(values) and set(values)<=set(allowed), f'{label}: unknown or duplicate reference')


def assess(root):
    """Validate proposed global decisions. Never approve; return topologically ordered drafts."""
    from scripts.increment import ID
    root=Path(root); p=read(root,PLAN); s=snapshot(root)
    require(p.get('schema_version')==1 and p.get('project_type') in TYPES,'Invalid inception schema/type')
    require(text(p.get('description')), 'Project description required')
    for name in NOTES:
        body=(root/BASE/name).read_text(encoding='utf-8').strip().splitlines()
        require(any(line.strip() and not line.startswith('#') and not line.strip().startswith('Draft. Record approved shared decisions') for line in body),f'Complete foundation/{name} with evidence or explicitly documented unknowns')
    for k in ('objectives','stakeholders'):
        require(isinstance(p.get(k),list) and p[k] and all(text(x) for x in p[k]), f'{k} required')
    sources=indexed(p.get('sources'),r'SRC-[0-9]+','source')
    require(bool(sources),'At least one authorized source required')
    for item in sources.values():
        path=item.get('path')
        require(isinstance(path,str) and path in s['files'] and path.startswith(('docs/discovery/inputs/','docs/discovery/meetings/')) and not path.endswith('/README.md'), 'Source must reference an actual discovery input/meeting')
        require(text(item.get('locator')) and item.get('authorized') is True, 'Source locator and authorized declaration required')
    gaps=indexed(p.get('gaps'),r'GAP-[0-9]+','gap')
    for item in gaps.values():
        require(text(item.get('description')) and text(item.get('owner')) and type(item.get('blocking')) is bool and item.get('status') in ('open','resolved'), 'Invalid gap')
        require(not(item['blocking'] and item['status']=='open'), 'Blocking discovery gap remains open')
        if item['status']=='resolved': require(text(item.get('resolution')), 'Resolved gap needs resolution')
    cases=indexed(p.get('use_cases'),r'UC-[0-9]{3,}','use case')
    require(bool(cases), 'Identify at least one use case')
    priorities=[]
    for item in cases.values():
        require(all(text(item.get(k)) for k in ('title','objective','owner','priority_reason')), 'Use case needs title/objective/owner/priority rationale')
        require(type(item.get('priority')) is int and item['priority']>0, 'Positive integer priority required')
        priorities.append(item['priority']); refs(item.get('source_refs'),sources,'Use case sources')
    require(len(priorities)==len(set(priorities)), 'Use case priorities must be unique')
    tech=p.get('technology'); require(isinstance(tech,dict), 'Technology assessment required')
    options=tech.get('options'); require(isinstance(options,list) and options, 'At least one technology option required')
    ids=[]
    for opt in options:
        require(isinstance(opt,dict) and text(opt.get('profile')) and all(text(opt.get(k)) for k in ('fit','constraints','tradeoffs')), 'Technology option needs profile/fit/constraints/tradeoffs')
        ids.append(opt['profile'])
    require(len(set(ids))==len(ids),'Duplicate technology options')
    selected=tech.get('selected'); require(selected is None or isinstance(selected,str) and selected in ids,'Selection must be assessed')
    require(text(tech.get('rationale')), 'Technology decision rationale required')
    if p['project_type']!='assessment-only':
        require(selected in registry.PROFILE_IDS,'Select a supported profile for implementation; otherwise remain in assessment')
        from scripts.devops import read as read_devops
        require(read_devops(root)['provider']!='pending','Select CI/CD provider before approval')
    increments=indexed(p.get('increments'),ID,'increment')
    if p['project_type']=='assessment-only': require(not increments,'Assessment-only has no implementation increments')
    else: require(bool(increments),'Propose at least one increment')
    for item in increments.values():
        require(text(item.get('title')) and text(item.get('outcome')), 'Increment title and outcome required')
        refs(item.get('use_case_refs'),cases,'Increment use cases'); refs(item.get('depends_on'),increments,'Increment dependencies',True)
    ordered=[]; visiting=set(); done=set()
    def visit(i):
        require(i not in visiting,'Increment dependency cycle')
        if i not in done:
            visiting.add(i)
            for d in increments[i]['depends_on']: visit(d)
            visiting.remove(i); done.add(i); ordered.append(increments[i])
    for i in increments: visit(i)
    return {'project_type':p['project_type'],'selected_profile':selected,'increments':ordered,'use_cases':list(cases.values()),'snapshot_sha256':s['sha256'],'source_files':s['files'],'approval_granted':False}


def reviewed(root):
    from scripts.increment import safe_file, stamp
    safe_file(root,REVIEW)
    result=assess(root); r=read(root,REVIEW)
    require(r.get('decision')=='approved' and text(r.get('reviewer')), 'Human inception review required')
    require(stamp(r.get('reviewed_at'))<=datetime.now(timezone.utc), 'Review timestamp is in the future')
    require(r.get('snapshot_sha256')==result['snapshot_sha256'],'Inception review stale: inputs or decisions changed')
    return {**result,'review_verified':True}


def activated_cases(root):
    from scripts.increment import safe_file, digest
    rel=BASE+'/activation.yaml'
    receipt=read(root,rel); review=read(root,REVIEW)
    require(receipt.get('profile')==registry.config(root)['profile'], 'Activation profile mismatch')
    require(review.get('decision')=='approved' and review.get('snapshot_sha256')==receipt.get('discovery_snapshot_sha256'), 'Activation review mismatch')
    require(digest(safe_file(root,PLAN))==receipt.get('source_files',{}).get(PLAN), 'Global inception catalog changed: human change review required; no automatic reactivation')
    return indexed(read(root,PLAN)['use_cases'],r'UC-[0-9]{3,}','use case')


def context(root):
    require(registry.config(root)['workspace']=='discovery','Global discovery context requires neutral workspace')
    return {'phase':'global-discovery','profile':None,'increment':None,'bootstrap':['CLAUDE.md','config/project-profile.yaml','docs/project/project-status.md',PLAN],
        'task_paths':[BASE+'/platform-candidates.yaml','docs/discovery/inputs/','docs/discovery/meetings/','docs/discovery/assessments/',BASE+'/discovery.md',BASE+'/architecture.md',BASE+'/security.md','docs/project/roadmap.md'],
        'skills':['discovery-assessment','analyze-source-system','requirements-engineering','create-use-case','architecture-review','review-security','analyze-dependencies','create-adr'],
        'roles':['business-analyst','data-architect','security-reviewer','delivery-planner','cloud-infrastructure'], 'human_review_required':True,'deployment_authorized':False,
        'knowledge_context': {'command':'python -m scripts.project_kb context --gate discovery --increment global --query <terms>', 'guide':'docs/agentic/project-knowledge-guide.md'} if (Path(root)/'config/knowledge.yaml').is_file() else None}


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('command',choices=['context','status','options','review-draft','check'])
    a=p.parse_args(argv)
    try:
        require(registry.config(ROOT)['workspace']=='discovery','Run from a neutral discovery project')
        if a.command=='context': result=context(ROOT)
        elif a.command=='options': result=read(ROOT,BASE+'/platform-candidates.yaml')
        elif a.command=='status':
            data=read(ROOT,PLAN); result={'phase':'global-discovery','profile':None,'project_type':data['project_type'],'proposed_use_cases':len(data['use_cases']),'proposed_increments':len(data['increments']),'implementation_increments':0}
        else: result=assess(ROOT) if a.command=='review-draft' else reviewed(ROOT)
        print(json.dumps(result,indent=2,ensure_ascii=False,default=str)); return 0
    except (ValueError,OSError,KeyError,TypeError,yaml.YAMLError) as exc: p.exit(2,f'Inception blocked: {exc}\n')

if __name__=='__main__': raise SystemExit(main())
