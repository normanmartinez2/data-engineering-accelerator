"""Independent increment workpacks and story-level readiness. No approval or cloud mutation."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import shutil
import sys
import yaml
from scripts import profile_registry as registry

ROOT = Path(__file__).resolve().parents[1]
BASE = 'docs/project/increments'
LEVELS = ('unit', 'dev-story', 'dev-pipeline', 'dev-use-case')
ID = r'INC-[0-9]{3,}-[a-z0-9]+(?:-[a-z0-9]+)*'


def require(ok, message):
    if not ok:
        raise ValueError(message)


def load(path):
    data = yaml.safe_load(Path(path).read_text(encoding='utf-8-sig'))
    require(isinstance(data, dict), f'Expected mapping: {Path(path).name}')
    return data


def write(path, data):
    with Path(path).open('x', encoding='utf-8', newline='\n') as f:
        yaml.safe_dump(data, f, sort_keys=False)


def text(value):
    return isinstance(value, str) and bool(value.strip()) and value.strip().lower() not in ('tbd', 'pending', 'unknown')


def stamp(value):
    t = datetime.fromisoformat(str(value).replace('Z', '+00:00'))
    require(t.tzinfo is not None, 'Timestamp must include timezone')
    return t


def safe_file(root, rel):
    require(isinstance(rel, str) and '\\' not in rel and ':' not in rel, 'Use a relative POSIX file path')
    p = PurePosixPath(rel)
    require(bool(p.parts) and not p.is_absolute() and '..' not in p.parts, 'Unsafe relative path')
    target = Path(root).resolve()
    for part in p.parts:
        target = target / part
        require(not target.is_symlink(), 'Symlinks are not allowed')
    require(target.is_file(), f'Missing file: {rel}')
    return target


def digest(path):
    with Path(path).open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def workpack(root, ident):
    require(isinstance(ident, str) and len(ident) <= 100 and re.fullmatch(ID, ident), 'Invalid increment ID; e.g. INC-001-customers')
    base = Path(root).resolve() / BASE
    p = base / ident
    require(not any(x.is_symlink() for x in (base, base.parent, p)), 'Linked workpack not allowed')
    require(p.is_dir(), f'Unknown increment: {ident}')
    require(load(p/'increment.yaml').get('id') == ident, 'Increment identity mismatch')
    return p


def init_foundation(root):
    p = Path(root) / 'docs/project'
    (p/'increments').mkdir(exist_ok=True)
    (p/'foundation').mkdir(exist_ok=True)
    for name in ('discovery', 'architecture', 'security'):
        f = p/'foundation'/f'{name}.md'
        if not f.exists(): f.write_text(f'# Project foundation — {name}\n\nDraft. Record approved shared decisions and references here.\n', encoding='utf-8')
    f = p/'foundation/environments.yaml'
    if not f.exists():
        write(f, {'schema_version': 1, 'LOCAL': {'status': 'available'}, 'DEV': {'status': 'not_ready', 'profile': registry.config(root)['profile'], 'reviewer': None, 'reviewed_at': None, 'readiness': {}, 'resources': {}}, 'UAT': {'status': 'unconfigured'}, 'PROD': {'status': 'unconfigured'}})
    for name, title in [('project-status.md', 'Project status'), ('roadmap.md', 'Increment roadmap')]:
        f = p/name
        if not f.exists(): f.write_text(f'# {title}\n\nNo increment started. Use `scripts.increment list`.\n', encoding='utf-8')


def graph(root):
    base = Path(root)/BASE
    records = {}
    for p in sorted(base.iterdir()) if base.is_dir() else []:
        if p.is_dir():
            wp = workpack(root, p.name)
            deps = load(wp/'increment.yaml').get('depends_on')
            require(isinstance(deps, list) and all(isinstance(d,str) for d in deps) and len(set(deps)) == len(deps), 'Invalid increment dependencies')
            records[p.name] = deps
    visiting, done = set(), set()
    def visit(i):
        require(i in records, f'Unknown increment dependency: {i}')
        require(i not in visiting, f'Increment dependency cycle: {i}')
        if i not in done:
            visiting.add(i)
            for d in records[i]: visit(d)
            visiting.remove(i); done.add(i)
    for i in records: visit(i)
    return records


def create(root, ident, title, depends_on=(), *, use_case_refs=()):
    root = Path(root).resolve()
    require(registry.config(root)['workspace'] == 'project', 'Create increments in a generated project, not the factory')
    require(isinstance(ident,str) and len(ident)<=100 and re.fullmatch(ID, ident), 'Invalid increment ID')
    require(text(title), 'Title required')
    init_foundation(root)
    records = graph(root)
    require(ident not in records and len(set(depends_on)) == len(depends_on) and set(depends_on) <= records.keys(), 'Existing increment or invalid dependency')
    if (root/'docs/project/foundation/activation.yaml').is_file():
        from scripts.inception import activated_cases, refs
        refs(list(use_case_refs),activated_cases(root),'Increment use cases')
    elif use_case_refs:
        require(all(isinstance(x,str) and re.fullmatch(r'UC-[0-9]{3,}',x) for x in use_case_refs),'Invalid use case references')
    p = root/BASE/ident
    p.mkdir(exist_ok=False)
    for template in sorted((root/'docs/agentic/templates').glob('*.yaml')):
        shutil.copyfile(template, p/template.name)
    write(p/'capabilities.yaml', {'schema_version':1,'capabilities':{}})
    write(p/'increment.yaml', {'id':ident,'title':title,'depends_on':list(depends_on),**({'use_case_refs':list(use_case_refs)} if use_case_refs else {})})
    write(p/'validation-plan.yaml', {'target':'unreviewed','reviewer':None,'reviewed_at':None,'uat_required':None,'uat_reason':None,'stories':{}})
    write(p/'dev-authorization.yaml', {'reviewer':None,'reviewed_at':None,'expires_at':None,'max_runs':0,'workloads':{},'environment_sha256':None})
    write(p/'qa-reviews.yaml', {'reviews':[]})
    write(p/'uat-review.yaml', {'review':None})
    (p/'status.md').write_text(f'# {ident}: {title}\n\nDraft. Start at G0. No gates approved.\n',encoding='utf-8')
    return p.relative_to(root).as_posix()


def records(wp, name):
    items = load(wp/f'{name}.yaml').get(name)
    require(isinstance(items,list) and all(isinstance(x,dict) and isinstance(x.get('id'),str) for x in items), f'Invalid {name} records')
    result = {x['id']:x for x in items}
    require(len(result)==len(items), f'Duplicate {name} IDs')
    return result


def approved(wp, through):
    gates = records(wp,'gates')
    for i in range(through+1):
        g = gates.get(f'G{i}',{})
        require(g.get('status')=='approved' and g.get('scope')==wp.name and all(text(g.get(k)) for k in ('reviewer','evidence_ref')), f'Human G{i} approval required')
        require(stamp(g.get('decision_at'))<=datetime.now(timezone.utc), f'G{i} decision is in the future')


def plan(root, ident):
    wp = workpack(root,ident); p = load(wp/'validation-plan.yaml')
    require(p.get('target') in ('dev','local') and text(p.get('reviewer')), 'Human-reviewed validation plan required')
    require(stamp(p.get('reviewed_at'))<=datetime.now(timezone.utc), 'Validation plan date invalid')
    require(isinstance(p.get('uat_required'),bool) and text(p.get('uat_reason')), 'Explicit UAT decision and reason required')
    stories = records(wp,'stories')
    require(bool(stories) and isinstance(p.get('stories'),dict) and set(p['stories'])==set(stories), 'Validation plan must cover every story')
    all_levels=set()
    for sid, spec in p['stories'].items():
        require(isinstance(spec,dict) and set(spec)=={'artifacts','levels','replay_required'}, f'{sid}: invalid validation plan fields')
        arts=spec['artifacts']; levels=spec['levels']
        require(isinstance(arts,list) and arts and all(isinstance(a,str) for a in arts) and len(set(arts))==len(arts), f'{sid}: artifact paths required')
        require(all(a.startswith(('src/','notebooks/','pipelines/','resources/','infrastructure/','metadata/','tests/','scripts/','platform/')) for a in arts), f'{sid}: only engineering artifact paths allowed')
        # Files may not exist at planning time; verify actual bytes at execution/review.
        for a in arts:
            require('\\' not in a and ':' not in a and '..' not in PurePosixPath(a).parts, 'Unsafe artifact path')
        require(isinstance(levels,dict) and 'unit' in levels and set(levels)<=set(LEVELS) and isinstance(spec['replay_required'],bool), f'{sid}: invalid test levels')
        for level, ids in levels.items():
            require(isinstance(ids,list) and ids and len(set(ids))==len(ids) and set(ids)<=set(stories[sid]['test_refs']), f'{sid}/{level}: invalid test refs')
        require(set().union(*map(set,levels.values()))==set(stories[sid]['test_refs']), f'{sid}: not all planned tests covered')
        all_levels.update(levels)
    if p['target']=='dev':
        require(set(LEVELS)<=all_levels,'DEV increment needs story, pipeline and use-case validation')
    else:
        require(all_levels=={'unit'} and not p['uat_required'],'Local-only increment cannot claim DEV or UAT validation')
    return p


def artifact_hashes(root, spec):
    return {rel:digest(safe_file(root,rel)) for rel in spec['artifacts']}


def qa_artifact(root, wp, review):
    rel=review.get('artifact_ref')
    require(isinstance(rel,str) and rel.startswith(wp.relative_to(root).as_posix()+'/qa/'), 'Independent evidence must be inside increment qa/')
    require(digest(safe_file(root,rel))==review.get('artifact_sha256'), 'QA evidence hash mismatch')


def review_draft(root, ident, sid, level, artifact, attempt=None):
    """Compute exact hashes and references; never grant a review or fabricate evidence."""
    root=Path(root).resolve(); wp=workpack(root,ident); spec=plan(root,ident)['stories'][sid]
    require(level in spec['levels'],'Level not planned for story')
    require(artifact.startswith(wp.relative_to(root).as_posix()+'/qa/'),'Use independent evidence in increment qa/')
    review={'story':sid,'level':level,'result':'unreviewed','reviewer':None,'reviewed_at':None,
            'source_sha256':artifact_hashes(root,spec),'test_refs':spec['levels'][level],
            'artifact_ref':artifact,'artifact_sha256':digest(safe_file(root,artifact)),
            'execution_environment':None if level=='unit' else 'DEV','checks':[]}
    if level!='unit':
        from scripts.dev_run import verify_run
        v=verify_run(root,ident,attempt)
        require(v['plan']['story']==sid and v['plan']['level']==level and v['plan']['source_sha256']==review['source_sha256'],'Run does not match planned story, level or revision')
        review.update(attempt=attempt,receipt_sha256=v['receipt_sha256'])
    return review


def story_check(root, ident, sid, _chain=()):
    root=Path(root).resolve(); wp=workpack(root,ident); p=plan(root,ident)
    from scripts.project_kb import blockers
    require(not blockers(root,ident),'Knowledge changes require sync/revalidation before story acceptance')
    approved(wp,3)
    stories=records(wp,'stories'); require(sid in stories, 'Unknown story')
    require(sid not in _chain, 'Story dependency cycle')
    s=stories[sid]; spec=p['stories'][sid]
    require(s['status']=='done', f'{sid}: human-reviewed story must be marked done')
    require(all(stories.get(d,{}).get('status')=='done' for d in s['depends_on']), f'{sid}: dependencies not done')
    for dep in s['depends_on']: story_check(root,ident,dep,(*_chain,sid))
    current=artifact_hashes(root,spec)
    reviews=load(wp/'qa-reviews.yaml').get('reviews')
    require(isinstance(reviews,list), 'Invalid QA reviews')
    evidence=records(wp,'evidence')
    for level, tests in spec['levels'].items():
        candidates=[r for r in reviews if r.get('story')==sid and r.get('level')==level]
        require(bool(candidates), f'{sid}/{level}: independent review missing')
        r=candidates[-1]
        require(r.get('result')=='passed' and text(r.get('reviewer')) and stamp(r.get('reviewed_at'))<=datetime.now(timezone.utc), f'{sid}/{level}: passing human review required')
        require(r.get('source_sha256')==current and set(r.get('test_refs',[]))==set(tests), f'{sid}/{level}: stale artifacts or wrong tests')
        qa_artifact(root,wp,r)
        require(r.get('execution_environment') in (('LOCAL','DEV') if level=='unit' and p['target']=='dev' else ('LOCAL',) if level=='unit' else ('DEV',)), f'{sid}/{level}: incorrect execution environment')
        checks={'code-review','tests'} if level=='unit' else {'physical-data','schema','reconciliation'}
        if level!='unit' and spec['replay_required']: checks.add('replay')
        require(checks<=set(r.get('checks',[])), f'{sid}/{level}: missing required QA checks')
        for tid in tests:
            matches=[e for e in evidence.values() if e['story_ref']==sid and e['test_ref']==tid]
            require(matches and matches[-1]['result']=='passed', f'{sid}/{tid}: latest test evidence not passed')
        if level!='unit':
            from scripts.dev_run import verify_run
            run=verify_run(root,ident,r.get('attempt'))
            require(run['plan']['story']==sid and run['plan']['level']==level and run['plan']['source_sha256']==current and run['status']=='succeeded', f'{sid}/{level}: missing matching successful DEV run')
            require(r.get('receipt_sha256')==run['receipt_sha256'],'QA review must bind the exact run receipt')
            require(stamp(r['reviewed_at'])>=stamp(run['observed_at']), 'QA review predates observed run')
            # Later attempts invalidate earlier acceptance of the same story/level.
            from scripts.dev_run import read as read_receipt
            accepted_request=read_receipt(wp/'runs'/r['attempt']/'request.json')
            for f in (wp/'runs').glob('RUN-*/request.json'):
                req=read_receipt(f)
                if req['plan']['story']==sid and req['plan']['level']==level and req['attempt']!=r['attempt']:
                    require(stamp(req['requested_at'])<=stamp(accepted_request['requested_at']),f'{sid}/{level}: newer DEV attempt requires review')
    return {'story':sid,'ready':True,'human_approval_granted':False,'cloud_certification':False}


def check_gate(root, ident, gate):
    from scripts.validate_agentic import check
    from scripts.delivery_mode import gate_requirements
    root=Path(root).resolve(); wp=workpack(root,ident); n=int(gate[1]); errors=check(wp,gate)
    from scripts.workspace import status as workspace_status
    try:
        pin=workspace_status(root)
        if pin['status']=='drift': errors.append('Managed release drift; human repair required')
        if pin.get('revalidation_pending'): errors.append('Release update requires human revalidation')
    except (ValueError,OSError,TypeError,KeyError) as exc: errors.append(str(exc))
    errors.extend(gate_requirements(root,gate,project=wp))
    from scripts.project_kb import blockers
    errors.extend(blockers(root,ident))
    try:
        deps=graph(root)[ident]
        if (root/'docs/project/foundation/activation.yaml').is_file():
            from scripts.inception import activated_cases, refs
            metadata=load(wp/'increment.yaml'); links=metadata.get('use_case_refs')
            refs(links,activated_cases(root),'Global use case links')
            if n>=1:
                local=records(wp,'use-cases')
                require(set(links)==local.keys(),'Refine exactly the linked global use cases in local use-cases.yaml using the same IDs')
                if n>=3:
                    for sid,story in records(wp,'stories').items():
                        refs(story.get('use_case_refs'),links,f'{sid}: linked use cases')
        if n>=1: approved(wp,n-1)
        if n>=3:
            for dep in deps:
                approved(workpack(root,dep),5)
                dependency_errors=check_gate(root,dep,'G5')
                require(not dependency_errors, f'{dep}: upstream acceptance is stale or incomplete')
            p=plan(root,ident)
        if n>=4:
            for sid in p['stories']:
                try: story_check(root,ident,sid)
                except (ValueError,OSError,KeyError,TypeError) as e: errors.append(str(e))
        if n>=5 and p['uat_required']:
            r=load(wp/'uat-review.yaml').get('review')
            require(isinstance(r,dict) and r.get('result')=='passed' and text(r.get('reviewer')), 'Independent UAT review required')
            require(stamp(r.get('reviewed_at'))<=datetime.now(timezone.utc),'Invalid UAT review date')
            require(r.get('source_sha256')=={sid:artifact_hashes(root,spec) for sid,spec in p['stories'].items()},'Stale UAT review')
            qa_artifact(root,wp,r)
    except (ValueError,OSError,KeyError,TypeError) as exc: errors.append(str(exc))
    return errors


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__); sub=p.add_subparsers(dest='command',required=True)
    c=sub.add_parser('create'); c.add_argument('--id',required=True); c.add_argument('--title',required=True); c.add_argument('--depends-on',action='append',default=[]); c.add_argument('--use-case',action='append',default=[])
    sub.add_parser('list')
    q=sub.add_parser('review-draft');q.add_argument('--id',required=True);q.add_argument('--story',required=True);q.add_argument('--level',choices=LEVELS,required=True);q.add_argument('--artifact',required=True);q.add_argument('--attempt')
    for cmd in ('check','story-check','status'):
        q=sub.add_parser(cmd); q.add_argument('--id',required=True)
        if cmd=='check': q.add_argument('--gate',choices=registry.GATES,required=True)
        if cmd=='story-check': q.add_argument('--story',required=True)
    a=p.parse_args(argv)
    try:
        if a.command=='create': out={'workpack':create(ROOT,a.id,a.title,a.depends_on,use_case_refs=a.use_case)}
        elif a.command=='list': out={'increments':graph(ROOT)}
        elif a.command=='status':
            wp=workpack(ROOT,a.id); out={'id':a.id,'gates':records(wp,'gates'),'stories':{k:v['status'] for k,v in records(wp,'stories').items()}}
        elif a.command=='story-check': out=story_check(ROOT,a.id,a.story)
        elif a.command=='review-draft': out=review_draft(ROOT,a.id,a.story,a.level,a.artifact,a.attempt)
        else:
            errors=check_gate(ROOT,a.id,a.gate); out={'ready':not errors,'errors':errors,'approval_granted':False}; print(json.dumps(out,indent=2,default=str)); return 2 if errors else 0
        print(json.dumps(out,indent=2,default=str)); return 0
    except (ValueError,OSError,KeyError,TypeError,yaml.YAMLError) as exc: p.exit(2,f'Increment blocked: {exc}\n')

if __name__=='__main__': raise SystemExit(main())
