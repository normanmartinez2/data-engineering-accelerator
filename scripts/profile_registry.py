"""Strict, local-only technology selection. No dynamic imports from descriptors."""
from pathlib import Path, PurePosixPath
import re
import yaml

ROOT = Path(__file__).resolve().parents[1]
SELECTIONS = {('aws','glue'): 'aws-glue', ('azure','native'): 'azure-native',
              ('azure','fabric'): 'azure-fabric', ('azure','databricks'): 'azure-databricks'}
PROFILE_IDS = tuple(SELECTIONS.values())
GATES = tuple(f'G{i}' for i in range(7))
ACTIONS = ('validate-metadata','build','run-local')
PROFILE_FIELDS = {'schema_version','id','status','cloud','platform','runtime','storage','catalog',
                  'orchestration','deployment','profile_skills','required_paths','local_actions','external_skills','notes'}
CORE_FIELDS = {'schema_version','skills','roles','shared_paths','stage_workflows','release_template'}
CONFIG_FIELDS = {'schema_version','workspace','project','cloud','platform','profile'}

class ProfileError(ValueError):
    """Invalid selection, asset or unsupported operation."""


def _path(root, rel):
    if not isinstance(rel,str) or not rel or '\\' in rel or ':' in rel:
        raise ProfileError(f'Invalid relative path: {rel!r}')
    p=PurePosixPath(rel)
    if p.is_absolute() or '..' in p.parts or not p.parts:
        raise ProfileError(f'Invalid relative path: {rel!r}')
    root=Path(root).resolve()
    actual=(root/rel).resolve()
    if not actual.is_relative_to(root):
        raise ProfileError(f'Path escapes repository: {rel!r}')
    return actual


class _UniqueLoader(yaml.SafeLoader):
    pass


def _mapping(loader,node):
    result={}
    for key_node,value_node in node.value:
        key=loader.construct_object(key_node)
        if not isinstance(key,str) or key in result:
            raise ProfileError('YAML mapping keys must be unique strings')
        result[key]=loader.construct_object(value_node)
    return result


_UniqueLoader.add_constructor(yaml.resolver.BaseResolver.DEFAULT_MAPPING_TAG,_mapping)


def _read(root,rel,fields=None,version=1):
    try:
        data=yaml.load(_path(root,rel).read_text(encoding='utf-8'),Loader=_UniqueLoader)
    except (OSError,yaml.YAMLError) as exc:
        raise ProfileError(f'Cannot load {rel}: {exc}') from exc
    if not isinstance(data,dict):
        raise ProfileError(f'Expected a mapping in {rel}')
    if fields is not None and (set(data)!=fields or type(data.get('schema_version')) is not int or data['schema_version']!=version):
        raise ProfileError(f'Invalid schema or fields in {rel}')
    return data


def _strings(value,label):
    if not isinstance(value,list) or not all(isinstance(s,str) and s.strip() for s in value) or len(value)!=len(set(value)):
        raise ProfileError(f'Expected unique nonempty strings: {label}')
    return value


def _names(value,label):
    result=_strings(value,label)
    if not all(re.fullmatch(r'[a-z][a-z0-9-]*',s) for s in result):
        raise ProfileError(f'Invalid name: {label}')
    return result


def project_name(name):
    if not isinstance(name,str) or not re.fullmatch(r'[a-z][a-z0-9-]{2,62}',name) or name.endswith('-'):
        raise ProfileError('Project name must be 3–63 lowercase letters/digits/hyphens, beginning with a letter and ending alphanumerically')
    if name in {'con','prn','aux','nul'} or re.fullmatch(r'(?:com|lpt)[1-9]',name):
        raise ProfileError('Project name is reserved on Windows')
    return name


def resolve_selection(cloud,platform):
    if not isinstance(cloud,str) or not isinstance(platform,str) or (cloud,platform) not in SELECTIONS:
        raise ProfileError(f'Unsupported cloud/platform: {cloud!r}/{platform!r}; choose aws/glue or azure/native, azure/fabric, azure/databricks')
    return SELECTIONS[(cloud,platform)]


def config(root=ROOT):
    data=_read(root,'config/project-profile.yaml',CONFIG_FIELDS,version=2)
    if data['workspace']=='factory':
        if any(data[k] is not None for k in ('project','cloud','platform','profile')):
            raise ProfileError('Factory must have no active project or default cloud')
    elif data['workspace']=='discovery':
        project_name(data['project'])
        if any(data[k] is not None for k in ('cloud','platform','profile')):
            raise ProfileError('Discovery must remain technology neutral')
    elif data['workspace']=='project':
        project_name(data['project'])
        if data['profile']!=resolve_selection(data['cloud'],data['platform']):
            raise ProfileError('Cloud/platform/profile mismatch')
    else:
        raise ProfileError('Unknown workspace kind')
    return data


def available_ids(root=ROOT):
    return tuple(i for i in PROFILE_IDS if _path(root,f'profiles/{i}/profile.yaml').is_file())


def core(root=ROOT):
    data=_read(root,'profiles/core.yaml',CORE_FIELDS)
    _names(data['skills'],'core.skills'); _names(data['roles'],'core.roles')
    for p in _strings(data['shared_paths'],'core.shared_paths')+[data['stage_workflows'],data['release_template']]:
        _path(root,p)
    return data


def describe(root,profile_id):
    if not isinstance(profile_id,str) or profile_id not in PROFILE_IDS:
        raise ProfileError(f'Unknown profile: {profile_id!r}')
    if profile_id not in available_ids(root):
        raise ProfileError(f'Profile {profile_id} is not present in this workspace; create a new project from the factory')
    data=_read(root,f'profiles/{profile_id}/profile.yaml',PROFILE_FIELDS)
    if data['id']!=profile_id or data['status']!='reference':
        raise ProfileError(f'No registered implementation for identity/status of {profile_id}')
    if resolve_selection(data['cloud'],data['platform'])!=profile_id:
        raise ProfileError('Descriptor cloud/platform mismatch')
    for k in ('runtime','storage','catalog','orchestration','deployment','notes'):
        if not isinstance(data[k],str) or not data[k].strip(): raise ProfileError(f'Invalid {profile_id}.{k}')
    if not isinstance(data['profile_skills'],dict) or not set(data['profile_skills'])<=set(GATES):
        raise ProfileError('Invalid profile skill stage')
    skills=[s for gate,entries in data['profile_skills'].items() for s in _names(entries,gate)]
    if set(skills)&set(core(root)['skills']): raise ProfileError('Profile skills duplicate common skills')
    for p in _strings(data['required_paths'],'required_paths'): _path(root,p)
    if set(_strings(data['local_actions'],'local_actions'))!=set(ACTIONS): raise ProfileError('Actions do not match registered adapter')
    external='profiles/azure-databricks/external-skills.yaml' if profile_id=='azure-databricks' else None
    if data['external_skills']!=external: raise ProfileError('Unexpected external skill manifest')
    return data


def active(root=ROOT):
    selection=config(root)
    if selection['workspace']!='project':
        raise ProfileError('No active cloud. Initialize a project using scripts.init_project; no default or fallback is allowed.')
    return describe(root,selection['profile'])


def require_active(root=ROOT,expected=None):
    data=active(root)
    if expected is not None and data['id']!=expected:
        raise ProfileError(f'Expected {expected}, found {data["id"]}')
    return data


def _skill(root,name):
    for prefix in ('.claude/skills',):
        if not _path(root,f'{prefix}/{name}/SKILL.md').is_file():
            raise ProfileError(f'Missing native skill: {prefix}/{name}')


def _workflows(root,shared):
    stages={}
    for p in sorted(_path(root,shared['stage_workflows']).glob('*.yaml')):
        d=_read(root,p.relative_to(Path(root)).as_posix()); gate=d.get('gate')
        if gate not in GATES or gate in stages: raise ProfileError(f'Invalid workflow gate: {p.name}')
        for field in ('skills','optional_skills'):
            if not set(_names(d.get(field,[]),field))<=set(shared['skills']): raise ProfileError(f'Non-core skill in common workflow {p.name}')
        if not set(_names(d.get('agents',[]),'agents'))<=set(shared['roles']): raise ProfileError(f'Unknown workflow role in {p.name}')
        stages[gate]=d
    if set(stages)!=set(GATES[:-1]): raise ProfileError('Missing/extra G0–G5 workflows')
    return stages


def external_candidates(root,profile_id='azure-databricks'):
    d=describe(root,profile_id)
    if d['external_skills'] is None: return None
    data=_read(root,d['external_skills'],{'schema_version','provider','source','state','approved_revision','review_required','skills','installation_policy'})
    if (data['provider']!='Databricks' or data['source']!='https://github.com/databricks/databricks-agent-skills'
        or data['state']!='not-installed' or data['approved_revision'] is not None or data['review_required'] is not True):
        raise ProfileError('External skills are not approved or installable by this registry')
    if not isinstance(data['skills'],list) or not data['skills']: raise ProfileError('Missing external candidates')
    for item in data['skills']:
        if not isinstance(item,dict) or set(item)!={'name','purpose'} or not isinstance(item['purpose'],str) or not item['purpose'].strip():
            raise ProfileError('Invalid external candidate')
    _names([item['name'] for item in data['skills']],'external skills')
    if not isinstance(data['installation_policy'],str) or not data['installation_policy'].strip(): raise ProfileError('Missing external review policy')
    return data


def validate_core(root=ROOT, *, discovery=False):
    shared=core(root)
    for rel in shared['shared_paths']+[shared['stage_workflows'],shared['release_template']]:
        if discovery and (rel.startswith(('src/','notebooks')) or rel.startswith('scripts/') and rel not in ('scripts/security_policy.py','scripts/claude_preflight.py')): continue
        if not _path(root,rel).exists(): raise ProfileError(f'Missing required asset: {rel}')
    for skill in shared['skills']: _skill(root,skill)
    for role in shared['roles']:
        for rel in (f'docs/agentic/roles/{role}.md',f'.claude/agents/{role}.md'):
            if not _path(root,rel).is_file(): raise ProfileError(f'Missing role or subagent: {rel}')
    _workflows(Path(root),shared)
    return shared


def validate_workspace(root=ROOT,expected=None):
    root=Path(root).resolve(); selection=config(root); shared=validate_core(root,discovery=selection['workspace']=='discovery')
    from scripts.capabilities import describe as describe_capabilities
    for pid in available_ids(root): describe_capabilities(root,pid)
    if selection['workspace']=='discovery':
        if expected is not None or available_ids(root): raise ProfileError('Discovery cannot contain an active platform')
        if any((root/p).exists() for p in ('src','notebooks','infrastructure','pipelines','platform','resources','databricks.yml','scripts/dev_run.py')): raise ProfileError('Unexpected implementation asset in discovery')
        from scripts.workspace import extensions
        if {p.stem for p in (root/'.claude/agents').glob('*.md')} != set(shared['roles'])|set(extensions(root)['agents']): raise ProfileError('Unexpected native agent')
        if {p.parent.name for p in (root/'.claude/skills').glob('*/SKILL.md')}!=set(shared['skills'])|set(extensions(root)['skills']): raise ProfileError('Discovery skill set mismatch')
        for p in ('docs/project/foundation/inception.yaml','docs/project/foundation/inception-review.yaml','docs/project/foundation/platform-candidates.yaml','scripts/inception.py'):
            if not _path(root,p).is_file(): raise ProfileError(f'Missing discovery asset: {p}')
        return {'id':None,'status':'discovery','cloud':None}
    if selection['workspace']=='factory':
        if expected is not None: raise ProfileError('No active profile in factory')
        if set(available_ids(root))!=set(PROFILE_IDS): raise ProfileError('Factory missing profiles')
        for profile in PROFILE_IDS:
            d=describe(root,profile); pack=_path(root,f'profiles/{profile}/assets')
            for rel in d['required_paths']:
                if not _path(pack,rel).exists() and not _path(root,rel).exists() and not (profile.startswith('azure-') and _path(root/'profiles/shared/azure-spark/assets',rel).exists()): raise ProfileError(f'Missing pack asset: {profile}/{rel}')
            for s in [s for entries in d['profile_skills'].values() for s in entries]: _skill(pack,s)
            if d['external_skills']: external_candidates(root,profile)
        return {'id':None,'status':'factory','cloud':None}
    data=require_active(root,expected)
    if available_ids(root)!=(data['id'],): raise ProfileError('Project contains non-selected descriptors')
    from scripts import devops
    dc=devops.validate(root)
    for rel in data['required_paths']:
        if rel.startswith('.github/workflows/') and dc['provider']!='github': continue
        if not _path(root,rel).exists(): raise ProfileError(f'Missing required asset: {rel}')
    specific=[s for entries in data['profile_skills'].values() for s in entries]
    for skill in specific: _skill(root,skill)
    installed={p.parent.name for p in (root/'.claude/skills').glob('*/SKILL.md')}
    official=set()
    if data['id']=='azure-databricks':
        from scripts.external_skill_integrity import verify_installed
        try: official=verify_installed(root)
        except (ValueError,OSError,TypeError,KeyError) as exc: raise ProfileError(f'External skill integrity error: {exc}') from exc
    from scripts.workspace import extensions
    if {p.stem for p in (root/'.claude/agents').glob('*.md')} != set(shared['roles'])|set(extensions(root)['agents']): raise ProfileError('Unexpected native agent')
    if set(shared['skills']+specific)|official|set(extensions(root)['skills']) != installed: raise ProfileError('Missing or unexpected native skill')
    if data['external_skills']: external_candidates(root,data['id'])
    if data['id']!='aws-glue':
        for rel in ('src/glue','src/lambdas','scripts/platforms/aws_glue.py','.github/workflows/deploy.yml','.claude/skills/create-glue-job','.claude/skills/create-lambda'):
            if (root/rel).exists(): raise ProfileError(f'Unexpected AWS asset in non-AWS project: {rel}')
    return data


def stage_plan(root,gate):
    root=Path(root).resolve()
    if gate not in GATES: raise ProfileError('Invalid gate')
    data=require_active(root); shared=core(root); w=_workflows(root,shared).get(gate,{})
    ext=external_candidates(root,data['id']) if data['external_skills'] else None
    from scripts.external_skill_integrity import verify_installed
    official=verify_installed(root) if ext else set()
    common=list(w.get('skills',[])); optional=list(w.get('optional_skills',[]))
    if data['platform']=='fabric' and 'create-terraform-module' in common:
        common.remove('create-terraform-module'); optional.append('create-terraform-module')
    return {'profile':data['id'],'cloud':data['cloud'],'platform':data['platform'],'gate':gate,'profile_status':data['status'],
            'required_prior_gates':list(GATES[:GATES.index(gate)]),'roles':w.get('agents',['devops-engineer','security-reviewer','qa-engineer']),
            'core_skill_candidates':common,'optional_core_skills':optional,
            'profile_skill_candidates':data['profile_skills'].get(gate,[]),
            'external_skill_candidates_not_installed':[x['name'] for x in ext['skills'] if x['name'] not in official] if ext else [],
            'external_skills_verified': sorted(official),
            'release_template':shared['release_template'] if gate=='G6' else None,
            'provider_implementation_blocked':False,'cloud_release_blocked':True,'human_approval_required':True,'deployment_authorized':False,
            'note':'Advisory routing only. No automatic cloud release, runtime certification or approval.'}


def run_action(root,action):
    root=Path(root).resolve(); data=require_active(root); validate_workspace(root)
    if action not in data['local_actions']: raise ProfileError(f'Unsupported local action: {action}')
    if data['id']=='aws-glue':
        from scripts.platforms import aws_glue as adapter
    elif data['id']=='azure-databricks':
        from scripts.platforms import databricks_reference as adapter
    elif data['id']=='azure-fabric':
        from scripts.platforms import fabric_reference as adapter
    elif data['id']=='azure-native':
        from scripts.platforms import azure_native_reference as adapter
    else: raise ProfileError('No reviewed adapter registered')
    return {'validate-metadata':adapter.validate_metadata,'build':adapter.build,'run-local':adapter.run_local}[action](root)
