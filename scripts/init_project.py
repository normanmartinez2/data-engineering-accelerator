"""Initialize exactly one new customer repository from the neutral factory, offline.
Never modifies the factory, existing destinations, Git, cloud resources or external skills.
"""
from pathlib import Path, PurePosixPath
import argparse
import json
import shutil
import sys
import tempfile
import yaml
from scripts import profile_registry as registry

ROOT=Path(__file__).resolve().parents[1]
MANIFEST='profiles/export-manifest.json'


def _exportable(rel):
    p=PurePosixPath(rel)
    forbidden={'.git','.venv','.terraform','__pycache__','.pytest_cache','.ruff_cache','dist','logs','local','.aws','build'}
    if not p.parts or p.is_absolute() or any(x in forbidden or x in ('.','..') or x.endswith('.egg-info') for x in p.parts):
        raise registry.ProfileError(f'Forbidden export path: {rel}')
    if p.name.startswith('.env') and p.name!='.env.example' or p.name in ('backend.hcl','CLAUDE.local.md','settings.local.json') or p.suffix in ('.pem','.tfstate','.tfplan','.pyc') or (p.suffix=='.tfvars'):
        raise registry.ProfileError(f'Forbidden private export path: {rel}')
    if rel.startswith('knowledge/') and rel != 'knowledge/README.md':
        raise registry.ProfileError('Private KB state must not be exported')
    if rel.startswith('docs/agentic/history/'):
        raise registry.ProfileError('Historical documentation is audit-only and not exportable')
    if rel.startswith('docs/project/') and rel not in ('docs/project/README.md','docs/project/CLAUDE.md'):
        raise registry.ProfileError('Private workpack must not be exported')
    if rel.startswith(('docs/discovery/meetings/','docs/discovery/assessments/')):
        raise registry.ProfileError('Private discovery must not be exported')
    if rel.startswith('docs/discovery/inputs/') and rel!='docs/discovery/inputs/README.md':
        raise registry.ProfileError('Private discovery must not be exported')
    if rel.startswith('profiles/') and (len(p.parts)<2 or p.parts[1] not in ('core.yaml','README.md',*registry.PROFILE_IDS)):
        raise registry.ProfileError(f'Non-project profile assets: {rel}')
    return rel


def _regular(root,rel):
    actual=registry._path(root,rel)
    raw=Path(root)/rel
    if any(p.is_symlink() for p in (raw,*raw.parents) if p!=Path(root).parent and p.is_relative_to(Path(root))):
        raise registry.ProfileError(f'Symbolic links are not exportable: {rel}')
    if not actual.is_file(): raise registry.ProfileError(f'Missing export asset: {rel}')
    return actual


def export_plan(root, name, cloud, platform):
    root=Path(root).resolve()
    name=registry.project_name(name); pid=registry.resolve_selection(cloud,platform)
    if registry.config(root)['workspace']!='factory': raise registry.ProfileError('Initialize from the neutral factory, not a customer project')
    registry.validate_workspace(root)
    try: data=json.loads((root/MANIFEST).read_text(encoding='utf-8'))
    except (OSError,ValueError) as exc: raise registry.ProfileError(f'Cannot load export inventory: {exc}') from exc
    if set(data)!={'schema_version','common','shared_azure','packs'} or data['schema_version']!=1 or set(data['packs'])!=set(registry.PROFILE_IDS):
        raise registry.ProfileError('Invalid export inventory')
    files={}
    def add(source,dest):
        _exportable(dest)
        if dest in files: raise registry.ProfileError(f'Conflicting export paths: {dest}')
        files[dest]=_regular(root,source)
    for rel in registry._strings(data['common'],'common export paths'): add(rel,rel)
    if cloud=='azure':
        for rel in registry._strings(data['shared_azure'],'shared Azure paths'): add(f'profiles/shared/azure-spark/assets/{rel}',rel)
    for rel in registry._strings(data['packs'][pid],'profile pack paths'): add(f'profiles/{pid}/assets/{rel}',rel)
    for filename in ('profile.yaml','README.md','capabilities.yaml'):
        rel=f'profiles/{pid}/{filename}'; add(rel,rel)
    d=registry.describe(root,pid)
    if d['external_skills']: add(d['external_skills'],d['external_skills'])
    # The manifest is explicit: selected assets only, no recursive copy of user folders.
    return {'schema_version':2,'workspace':'project','project':name,'cloud':cloud,'platform':platform,'profile':pid},files



def _bind_release(stage,root):
    if (root/'scripts/workspace.py').is_file() and not (root/'.dea/maintenance.json').exists():
        from scripts.workspace import bind
        bind(stage,root)


def initialize(root,name,cloud,platform,destination,*,dry_run=False,delivery_mode="standard",project_type='greenfield',client='',description='',cicd_provider='github',infrastructure_strategy='terraform',delivery_strategy='controlled', internal=False):
    from scripts.delivery_mode import describe
    from scripts import devops
    dc=devops.configuration(cicd_provider,infrastructure_strategy,delivery_strategy)
    describe(delivery_mode)
    root=Path(root).resolve(); dest=Path(destination).expanduser().resolve()
    if internal and (dest.parent!=root or dest.name!=name):
        raise registry.ProfileError('Internal destination must be the direct project-code child')
    if not internal and (dest==root or dest.is_relative_to(root) or root.is_relative_to(dest)):
        raise registry.ProfileError('Destination must be a new independent directory outside the factory')
    if dest.exists() or dest.is_symlink(): raise registry.ProfileError(f'Destination already exists; no files changed: {dest}')
    if not dest.parent.is_dir(): raise registry.ProfileError('Destination parent must exist')
    if cloud is None and platform is None:
        return initialize_discovery(root,name,dest,dry_run=dry_run,delivery_mode=delivery_mode,project_type=project_type,client=client,description=description,cicd_provider=cicd_provider,infrastructure_strategy=infrastructure_strategy,delivery_strategy=delivery_strategy,internal=internal)
    if project_type=='assessment-only': raise registry.ProfileError('Assessment-only requires neutral discovery')
    if cicd_provider=='pending': raise registry.ProfileError('Choose CI/CD provider for implementation')
    selection,files=export_plan(root,name,cloud,platform)
    report={'selection':selection,'devops':dc,'delivery_mode':delivery_mode,'destination':str(dest),'exported_template_files':len(files),'external_skills_installed':False,'cloud_resources_created':False,'git_initialized':False,'dry_run':dry_run}
    if dry_run: return report
    # Stage only our own new files; validate before publishing a complete directory.
    with tempfile.TemporaryDirectory(prefix='.accelerator-init-',dir=root.parent if internal else dest.parent) as temp:
        stage=Path(temp)/'project'; stage.mkdir()
        for rel,source in files.items():
            target=stage/rel; target.parent.mkdir(parents=True,exist_ok=True); shutil.copy2(source,target)
        # Factory extras support the full verification matrix; selected projects keep only their platform dependencies.
        package=stage/'pyproject.toml'
        text=package.read_text(encoding='utf-8')
        if cloud != 'aws':
            text='\n'.join(line for line in text.splitlines() if not line.startswith('aws-test = '))+'\n'
            text=text.replace(', "boto3>=1.35,<2"','')
        else:
            text='\n'.join(line for line in text.splitlines() if not line.startswith('delta = '))+'\n'
        package.write_text(text,encoding='utf-8',newline='\n')
        config=stage/'config/project-profile.yaml'; config.parent.mkdir(parents=True,exist_ok=True)
        config.write_text(yaml.safe_dump(selection,sort_keys=False),encoding='utf-8',newline='\n')
        (stage/'config/delivery-mode.yaml').write_text(yaml.safe_dump({'schema_version':1,'mode':delivery_mode}),encoding='utf-8',newline='\n')
        project=stage/'docs/project'; project.mkdir(parents=True,exist_ok=True)
        for template in sorted((stage/'docs/agentic/templates').glob('*.yaml')):
            shutil.copyfile(template,project/template.name)
        (project/'capabilities.yaml').write_text('schema_version: 1\ncapabilities: {}\n',encoding='utf-8',newline='\n')
        (project/'status.md').write_text(f'# Current project status\n\nProject: {name}\nCandidate cloud: {cloud}\nCandidate platform: {platform}\nSelected profile: {selection["profile"]}\nDelivery mode: {delivery_mode}\n\nNot started. No gates approved. Selection is a proposal, not a G2 approval. Next: G0 discovery.\n',encoding='utf-8',newline='\n')
        from scripts.increment import init_foundation
        init_foundation(stage)
        (stage/'PROJECT.md').write_text(f'# {name}\n\nCloud: `{cloud}` · Platform: `{platform}` · Profile: `{selection["profile"]}`. Delivery mode: `{delivery_mode}`.\n\nThe technology selection is not an approved architecture or deployment. Begin with CLAUDE.md, context planner and the selected profile README and authorized G0 discovery. All business requirements, rules and gates start empty. Synthetic examples are not client scope.\n',encoding='utf-8',newline='\n')
        pid=selection['profile']
        d=registry.active(stage)
        status='Reference code/IaC; runtime validation remains required.' if d['status']=='reference' else 'Engineering starter: source templates and draft plans, no provisioned platform or active deployment workflow.'
        (stage/'README.md').write_text(
            f'# {name}\n\nData Engineering Accelerator v1.0.0-rc9.2 · `{pid}` · Claude Code\n\n'
            f'Selected cloud: `{cloud}`; platform: `{platform}`; delivery mode: `{delivery_mode}`. {status} Selection is a candidate until human G2 approval.\n\n'
            '## Start in this repository\n\n'
            'Open a NEW local Claude Desktop Code session at this root (or VS Code/CLI). Prepare Python 3.11 and Java 17 for local Spark. Run `/dea-doctor` and `/dea-start`.\n\n'
            '```powershell\n.\\scripts\\setup.ps1\n.\\.venv\\Scripts\\Activate.ps1\n'
            'python -m scripts.profile show\npython -m scripts.profile validate\n'
            'python -m scripts.validate_agentic --project docs/project\npython -m pytest -ra\n```\n\n'
            'Local profile checks: `python -m scripts.profile run validate-metadata`, `python -m scripts.profile run build`, `python -m scripts.profile run run-local`. Use `REQUIRE_SPARK=1` for mandatory Spark validation. Local tests do not certify cloud runtime.\n\n'
            '## Delivery and governance\n\n'
            'Read [End-to-End Guide](docs/agentic/end-to-end-delivery-guide.md), [Technology Profile Guide](docs/agentic/technology-profile-guide.md), '
            f'[selected profile](profiles/{pid}/README.md), CLAUDE.md. Copy only authorized originals to `docs/discovery/inputs/`. Begin G0, no automatic approval or deployment. '
            'Use the shared canonical skills and only selected-profile skills. Create workpacks only for actual reviewed scope; use `python -m scripts.increment list` first. For direct initialization, `scripts.increment create --id <INC-ID> --title <TITLE>`; use `docs/agentic/incremental-dev-guide.md`. Legacy root workpack is compatibility-only. DEV execution is operator-mediated during G2–G4; never wait for G6. Create Git baseline only after inspecting staged files. '
            'Project KB: read docs/agentic/project-knowledge-guide.md and use /kb-ingest for authorized sources; keep its private ledger outside Git. Synthetic examples are not client scope. Never commit secrets, private data, state or unapproved artifacts. Review licenses and platform prerequisites. See VALIDATION.md.\n\nFor delivery modes, capability planning and the bounded local incremental/SCD example, read `docs/agentic/capability-driven-engineering.md`. Use `python -m scripts.delivery_mode` to inspect the review cadence. For independent local/runtime verification in a fresh synthetic project read `docs/agentic/enterprise-release-guide.md`.\n',encoding='utf-8',newline='\n')
        (stage/'profiles/README.md').write_text(f'# Selected technology profile: {pid}\n\nThis workspace contains only the selected profile, plus the shared Core. Read `{pid}/README.md`. Do not change cloud/platform by editing the selector; a migration requires approved design and testing.\n',encoding='utf-8',newline='\n')
        (stage/'docs/planning/current-status.md').write_text(f'# Current project status\n\n{name}: candidate `{pid}`. {status} No project gate approved. Use `python -m scripts.increment list` and the selected increment status. Next: review scope or use approved draft increments, then G0.\n',encoding='utf-8',newline='\n')
        (stage/'docs/planning/backlog.md').write_text('# Project backlog\n\nNo customer stories yet. Generate `docs/project/increments/<INC-ID>/stories.yaml` and the narrative backlog from approved requirements and design at G3. Synthetic demo and accelerator maintenance tasks are not customer scope.\n',encoding='utf-8',newline='\n')
        devops.configure_project(stage,dc)
        registry.validate_workspace(stage,expected=selection['profile'])
        _bind_release(stage,root)
        # Reserve the destination atomically; do not overwrite even an empty directory.
        try: dest.mkdir(exist_ok=False)
        except FileExistsError as exc: raise registry.ProfileError(f'Destination appeared during initialization; no files overwritten: {dest}') from exc
        # Publish only into the directory reserved by this process; exclusive file creation guards against races.
        for path in sorted(stage.rglob('*')):
            if path.is_file():
                out=dest/path.relative_to(stage); out.parent.mkdir(parents=True,exist_ok=True)
                with path.open('rb') as src,out.open('xb') as dst: shutil.copyfileobj(src,dst)
                shutil.copymode(path,out)
    return report


def initialize_discovery(root,name,destination,*,dry_run=False,delivery_mode='standard',project_type='greenfield',client='',description='',cicd_provider='github',infrastructure_strategy='terraform',delivery_strategy='controlled', internal=False):
    from scripts import inception,devops
    dc=devops.configuration(cicd_provider,infrastructure_strategy,delivery_strategy)
    from scripts.delivery_mode import describe
    from scripts.increment import init_foundation
    describe(delivery_mode); name=registry.project_name(name)
    inception.require(project_type in inception.TYPES,'Invalid project type')
    root=Path(root).resolve(); raw=Path(destination).expanduser(); dest=raw.resolve()
    inception.require(not raw.is_symlink() and not dest.exists() and dest.parent.is_dir(),'Destination must be new with existing parent')
    inception.require((dest.parent==root and dest.name==name) if internal else not(dest==root or dest.is_relative_to(root) or root.is_relative_to(dest)),'Destination must be a direct internal child or independent directory')
    inception.require(registry.config(root)['workspace']=='factory','Initialize from factory')
    registry.validate_workspace(root)
    manifest=json.loads((root/MANIFEST).read_text(encoding='utf-8'))
    # Strict subset of the explicit common inventory: methodology only, no processing stack.
    scripts={'__init__.py','profile_registry.py','profile.py','inception.py','increment.py','context_plan.py','delivery_mode.py','agent_guard.py','security_policy.py','claude_preflight.py','capabilities.py','devops.py','project_kb.py','bootstrap.py','workspace.py','instance.py'}
    def include(rel):
        if rel.startswith(('.claude/','docs/','config/')):
            return not rel.startswith('docs/agentic/examples/') and not rel.startswith('docs/agentic/validation-')
        return rel in {'knowledge/README.md','.gitignore','.gitattributes','.editorconfig','CLAUDE.md','README.md','profiles/core.yaml','profiles/README.md'} or rel in {'scripts/'+x for x in scripts}
    files={rel:_regular(root,rel) for rel in manifest['common'] if include(_exportable(rel))}
    selection={'schema_version':2,'workspace':'discovery','project':name,'cloud':None,'platform':None,'profile':None}
    report={'selection':selection,'devops':dc,'delivery_mode':delivery_mode,'project_type':project_type,'destination':str(dest),'exported_template_files':len(files),'increments':0,'cloud_resources_created':False,'git_initialized':False,'dry_run':dry_run}
    if dry_run:return report
    with tempfile.TemporaryDirectory(prefix='.dea-discovery-',dir=root.parent if internal else dest.parent) as temp:
        stage=Path(temp)/'project'; stage.mkdir()
        for rel,src in files.items():
            target=stage/rel;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,target)
        inception.write(stage/'config/project-profile.yaml',selection)
        inception.write(stage/'config/delivery-mode.yaml',{'schema_version':1,'mode':delivery_mode})
        devops.write(stage,dc)
        init_foundation(stage); inception.initialize_records(stage,project_type,client,description)
        from scripts.capabilities import describe as describe_capabilities
        candidates=[]
        for pid in registry.PROFILE_IDS:
            d=registry.describe(root,pid)
            candidates.append({k:d[k] for k in ('id','cloud','platform','runtime','storage','catalog','orchestration','deployment','status','notes')} | {'capabilities':describe_capabilities(root,pid),'runtime_certified':False})
        inception.write(stage/'docs/project/foundation/platform-candidates.yaml',{'schema_version':1,'candidates':candidates,'note':'Read-only factory reference coverage, not client fit or managed runtime certification. Other technologies may be assessed.'})
        (stage/'docs/project/project-status.md').write_text('# Project status\n\nGlobal Discovery pending. No platform selected. No increment workpack or gate approval. Next: analyze authorized inputs.\n',encoding='utf-8')
        (stage/'docs/project/roadmap.md').write_text('# Proposed roadmap\n\nNo use cases or increments identified. Draft the roadmap after discovery.\n',encoding='utf-8')
        for folder in ('meetings','assessments'):
            (stage/'docs/discovery'/folder).mkdir(); (stage/'docs/discovery'/folder/'README.md').write_text('# Authorized discovery records only.\n',encoding='utf-8')
        (stage/'README.md').write_text(f'# {name} — neutral discovery\n\n'+('This is the internal project of the RC9 instance. Remain in the outer Claude Code workspace; use /dea-start and the instance runner. ' if internal else 'Legacy standalone workspace: open this directory in a local Claude Code session. ')+f' Run /dea-doctor then /dea-start. Read docs/agentic/project-bootstrap-guide.md and CLAUDE.md. No platform, no increments, no implementation. Install PyYAML only; for optional document parsers install the packages listed in docs/agentic/project-knowledge-guide.md. Use /kb-ingest for approved project sources; use scripts.inception context/status/review-draft/check. RC9: internal instance activation uses scripts.instance activate from the outer human terminal; standalone compatibility uses scripts.workspace activate from the exact pinned release.\n',encoding='utf-8')
        (stage/'profiles/README.md').write_text('# No active technology profile\n\nAssess alternatives. Activate from the factory only after reviewed inception.\n',encoding='utf-8')
        registry.validate_workspace(stage)
        _bind_release(stage,root)
        dest.mkdir(exist_ok=False)
        for path in sorted(stage.rglob('*')):
            if path.is_file():
                out=dest/path.relative_to(stage);out.parent.mkdir(parents=True,exist_ok=True)
                with path.open('rb') as src,out.open('xb') as dst: shutil.copyfileobj(src,dst)
                shutil.copymode(path,out)
            elif path.is_dir():
                (dest/path.relative_to(stage)).mkdir(parents=True,exist_ok=True)
    return report


def _choose(prompt,options):
    for i,(key,label) in enumerate(options,1): print(f'{i}. {label} [{key}]')
    raw=input(prompt).strip().lower()
    if raw.isdigit() and 1<=int(raw)<=len(options): return options[int(raw)-1][0]
    if raw in {x[0] for x in options}: return raw
    raise registry.ProfileError('Invalid selection; no files changed')


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--discovery',action='store_true',help='Initialize without cloud or platform'); p.add_argument('--project-type',choices=['greenfield','evolution','migration','assessment-only']); p.add_argument('--client',default=''); p.add_argument('--description',default=''); p.add_argument('--delivery-mode',choices=['lightweight','standard','enterprise']); p.add_argument('--name'); p.add_argument('--cloud',choices=['aws','azure']); p.add_argument('--platform',choices=['glue','native','fabric','databricks']); p.add_argument('--destination',type=Path); p.add_argument('--dry-run',action='store_true')
    p.add_argument('--cicd-provider',choices=['github','azure-devops','existing','pending']); p.add_argument('--infrastructure-strategy',choices=['terraform','existing','pending'],default='terraform'); p.add_argument('--delivery-strategy',choices=['controlled','manual','existing'],default='controlled')
    a=p.parse_args(argv)
    try:
        from scripts.instance import bound
        if bound(ROOT) is not None: raise registry.ProfileError('Instance already bound; use scripts.instance or extract another ZIP')
        interactive=sys.stdin.isatty() and not all((a.name,a.destination,a.discovery or (a.cloud and a.platform)))
        if interactive and not a.discovery and not a.cloud and not a.platform:
            a.discovery=_choose('Start mode: ',[('discovery','Technology not decided yet'),('implementation','Technology already selected')])=='discovery'
        if a.discovery:
            if a.cloud or a.platform: raise registry.ProfileError('Discovery cannot select a cloud/platform')
        elif interactive:
            if not a.cloud: a.cloud=_choose('Cloud: ',[('aws','Amazon Web Services'),('azure','Microsoft Azure / Fabric SaaS')])
            if not a.platform: a.platform=_choose('Data platform: ',[('glue','AWS Glue')] if a.cloud=='aws' else [('native','Azure Native'),('fabric','Microsoft Fabric'),('databricks','Azure Databricks')])
        if not interactive and not all((a.name,a.destination,a.discovery or (a.cloud and a.platform))): raise registry.ProfileError('Non-interactive initialization requires --name --destination and either --discovery or --cloud --platform')
        if not a.delivery_mode: a.delivery_mode=_choose('Delivery mode: ',[('lightweight','Lightweight'),('standard','Standard'),('enterprise','Enterprise')]) if interactive else 'standard'
        if not a.name: a.name=input('Project name (lowercase slug): ').strip()
        if not a.destination: a.destination=Path(input('New project directory (must not exist): ').strip())
        if a.discovery and interactive:
            if not a.project_type: a.project_type=_choose('Project type: ',[(x,x) for x in ('greenfield','evolution','migration','assessment-only')])
            if not a.client: a.client=input('Client (optional alias): ').strip()
            if not a.description: a.description=input('Initial description (optional): ').strip()
        if not a.discovery and a.project_type=='assessment-only': raise registry.ProfileError('Assessment-only requires --discovery')
        if not a.cicd_provider: a.cicd_provider=_choose('CI/CD provider: ',[(x,x) for x in ('github','azure-devops','existing')+ (('pending',) if a.discovery else ())]) if interactive else 'github'
        kwargs={'cicd_provider':a.cicd_provider,'infrastructure_strategy':a.infrastructure_strategy,'delivery_strategy':a.delivery_strategy,'delivery_mode':a.delivery_mode,'project_type':a.project_type or 'greenfield','client':a.client,'description':a.description}
        if interactive and not a.dry_run:
            print(json.dumps(initialize(ROOT,a.name,a.cloud,a.platform,a.destination,dry_run=True,**kwargs),indent=2,ensure_ascii=False))
            if input('Create this new project? [y/N]: ').strip().lower() not in ('y','yes','s','si','sí'):
                print('Cancelled; no files changed.'); return 0
        print(json.dumps(initialize(ROOT,a.name,a.cloud,a.platform,a.destination,dry_run=a.dry_run,**kwargs),indent=2,ensure_ascii=False));return 0
    except (registry.ProfileError,OSError,EOFError,KeyboardInterrupt) as exc:
        p.exit(2,f'Initialization blocked: {exc}\n')

if __name__=='__main__': raise SystemExit(main())
