"""Read-only progressive context planner. Outputs paths and IDs, never workpack text."""
import argparse
import json
from pathlib import Path
import re
import yaml
from scripts import profile_registry as registry


def plan(root, gate, skills=(), role=None, story=None, increment=None):
    root = Path(root).resolve()
    route = registry.stage_plan(root, gate)
    workpack = 'docs/project'
    if increment:
        from scripts.increment import workpack as resolve_increment
        workpack = resolve_increment(root, increment).relative_to(root).as_posix()
    candidates = set(route['core_skill_candidates'] + route['optional_core_skills'] + route['profile_skill_candidates'])
    if gate in ('G2','G4','G5','G6'):
        candidates.update(route.get('external_skills_verified',[]))
    if len(set(skills)) != len(skills) or not set(skills) <= candidates:
        raise registry.ProfileError('Choose unique skills from the active gate and profile candidates')
    if role and role not in route['roles']:
        raise registry.ProfileError('Role not assigned to this gate')
    stage_inputs = {
        'G0': ['sources.yaml', 'gaps.yaml'],
        'G1': ['sources.yaml', 'gaps.yaml', 'requirements.yaml', 'rules.yaml', 'use-cases.yaml'],
        'G2': ['capabilities.yaml', 'requirements.yaml', 'rules.yaml', 'use-cases.yaml', 'datasets.yaml', 'mappings.yaml', 'pipelines.yaml'],
        'G3': ['requirements.yaml', 'use-cases.yaml', 'stories.yaml', 'test-cases.yaml', 'pipelines.yaml'],
        'G4': ['stories.yaml', 'test-cases.yaml', 'requirements.yaml', 'rules.yaml', 'use-cases.yaml', 'datasets.yaml', 'mappings.yaml', 'pipelines.yaml', 'evidence.yaml'],
        'G5': ['stories.yaml', 'test-cases.yaml', 'requirements.yaml', 'rules.yaml', 'use-cases.yaml', 'datasets.yaml', 'mappings.yaml', 'pipelines.yaml', 'evidence.yaml'],
        'G6': ['stories.yaml', 'test-cases.yaml', 'evidence.yaml', 'gaps.yaml'],
    }
    selection = None
    if story:
        if gate not in ('G3','G4','G5','G6') or not re.fullmatch(r'US-[0-9]+', story):
            raise registry.ProfileError('Use a valid story ID for G3–G6')
        records = registry._read(root, f'{workpack}/stories.yaml').get('stories', [])
        matches = [r for r in records if isinstance(r,dict) and r.get('id')==story]
        if len(matches)!=1:
            raise registry.ProfileError('Story not found uniquely in current workpack')
        record = matches[0]
        selection = {'id':story, 'status':record.get('status'), 'owner_role':record.get('owner_role'),
                     'references':{k:v for k,v in record.items() if k.endswith('_refs') and isinstance(v,list)}}
        if role and role != record.get('owner_role'):
            selection['note'] = 'Role differs from story owner; review assignment before writing.'
    from scripts.delivery_mode import selected
    delivery = selected(root)
    required = ['config/delivery-mode.yaml','CLAUDE.md','config/project-profile.yaml','docs/standards/context-loading.md',f'{workpack}/status.md',f'{workpack}/gates.yaml']
    task = [f'{workpack}/{x}' for x in stage_inputs[gate]]
    if increment:
        required += ['docs/project/project-status.md','docs/project/foundation/architecture.md',f'{workpack}/increment.yaml']
        if (root/'docs/project/foundation/activation.yaml').is_file(): required += ['docs/project/foundation/inception.yaml','docs/project/foundation/activation.yaml']
        if gate=='G0': task += ['docs/project/foundation/discovery.md']
        if gate in ('G2','G3','G4','G5','G6'):
            task += ['docs/project/foundation/security.md','docs/project/foundation/environments.yaml', f'{workpack}/validation-plan.yaml']
        if gate in ('G3','G4','G5','G6'):
            task += [f'{workpack}/dev-authorization.yaml',f'{workpack}/qa-reviews.yaml']
    if role:
        task.append(f'docs/agentic/roles/{role}.md')
    task.extend(f'.claude/skills/{s}/SKILL.md' for s in skills)
    workflow = next((p.relative_to(root).as_posix() for p in (root/'docs/agentic/workflows').glob('*.yaml') if yaml.safe_load(p.read_text(encoding='utf-8')).get('gate')==gate),None)
    if workflow: task.append(workflow)
    if gate=='G6': task.append(route['release_template'])
    return {'increment':increment,'workpack':workpack,'delivery_mode':delivery['mode'],'review_sessions':delivery['review_sessions'],'gate':gate,'profile':route['profile'],'bootstrap':required,'task_paths':task,
            'technology':[f'profiles/{route["profile"]}/capabilities.yaml',f'profiles/{route["profile"]}/README.md','docs/standards/platform-boundaries.md'],
            'knowledge_context': {'command':f'python -m scripts.project_kb context --gate {gate} --increment {increment or "global"} --query <terms>', 'guide':'docs/agentic/project-knowledge-guide.md'} if (root/'config/knowledge.yaml').is_file() else None,
            'candidate_skills':sorted(candidates),'candidate_roles':route['roles'],'selected_story':selection,
            'missing_paths':[p for p in required+task if not (root/p).is_file()],
            'on_demand':['docs/agentic/end-to-end-delivery-guide.md','docs/agentic/artifact-catalog.md','docs/agentic/quality-gates.md','selected skill references and scoped CLAUDE.md'],
            'excluded':['docs/agentic/history/','historical validation reports','other platform profiles','unrelated skills','private source contents (unless authorized)'],
            'instructions':'Read only matching records and their dependencies. This plan is advisory, never an approval or execution. Check actual human gates and allowed paths before changes.'}


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--gate',choices=registry.GATES); p.add_argument('--global-discovery',action='store_true')
    p.add_argument('--skill',action='append',default=[])
    p.add_argument('--role');p.add_argument('--story');p.add_argument('--increment')
    args=p.parse_args(argv)
    try:
        if args.global_discovery:
            from scripts.inception import context
            if args.gate or args.increment or args.story or args.skill or args.role: raise registry.ProfileError('Global discovery is separate from increment gate context')
            print(json.dumps(context(registry.ROOT),indent=2,ensure_ascii=False));return 0
        if not args.gate: raise registry.ProfileError('Specify --gate or --global-discovery')
        if (registry.ROOT/'docs/project/foundation/environments.yaml').is_file() and not args.increment:
            raise registry.ProfileError('RC3 project: select an explicit --increment INC-...')
        result=plan(registry.ROOT,args.gate,args.skill,args.role,args.story,args.increment)
        print(json.dumps(result,indent=2,ensure_ascii=False));return 0
    except (registry.ProfileError,OSError,ValueError) as exc:
        p.exit(2,f'Context blocked: {exc}\n')

if __name__=='__main__': raise SystemExit(main())
