"""RC8 local Project Bootstrap: preview, explicit confirmation, read-only status and doctor.
No network, installation, Git mutation, activation or approval. Run from the selected workspace.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.metadata as md
import json
from pathlib import Path
import shutil
import sqlite3
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
VERSION = '1.0.0-rc9.2'


def physical_path(value, *, existing=False):
    """Reject UNC/device, relative, traversal, symlinks and Windows reparse points."""
    value = str(value)
    raw = Path(value)
    if value.startswith(('\\\\', '//')) or not raw.is_absolute() or '..' in raw.parts:
        raise ValueError('Use an absolute physical local path without parent traversal')
    for component in (raw, *raw.parents):
        if component.is_symlink() or getattr(component, 'is_junction', lambda: False)():
            raise ValueError('Linked paths are forbidden')
        try:
            if getattr(component.lstat(), 'st_file_attributes', 0) & 0x400:
                raise ValueError('Windows reparse points are forbidden')
        except FileNotFoundError:
            continue
    if existing and not raw.is_dir():
        raise ValueError('Parent directory must exist')
    return raw.resolve()


def package_version(name):
    try:
        return md.version(name)
    except md.PackageNotFoundError:
        return None


def doctor(root=ROOT):
    """Read-only checks; never repairs settings or installs packages."""
    root = Path(root).resolve()
    checks = {}
    def record(name, ok, detail, *, required=True):
        checks[name] = {'status': 'pass' if ok else ('fail' if required else 'warning'), 'detail': detail}
    version = sys.version_info[:2]
    record('python', (3, 11) <= version <= (3, 14), f'{sys.version.split()[0]} at {sys.executable}; factory/structural Python 3.11–3.14 (3.14 candidate; native verification pending); physical runtime 3.11')
    exe = shutil.which('python')
    same = bool(exe and Path(exe).resolve() == Path(sys.executable).resolve())
    record('hook_python_path', same, exe or 'python not on PATH; configure Desktop PATH before using Claude')
    record('git', bool(shutil.which('git')), 'Git available' if shutil.which('git') else 'Git missing; install before version control', required=False)
    record('claude_cli', bool(shutil.which('claude')), 'Claude CLI available' if shutil.which('claude') else 'CLI not on PATH; Desktop Code may still be available; verify manually', required=False)
    try:
        from contextlib import closing
        with closing(sqlite3.connect(':memory:')) as conn:
            conn.execute('CREATE VIRTUAL TABLE probe USING fts5(value)')
        record('sqlite_fts5', True, 'In-memory FTS5 probe passed')
    except sqlite3.Error as exc:
        record('sqlite_fts5', False, str(exc))
    yaml_version = package_version('PyYAML')
    record('pyyaml', bool(yaml_version and yaml_version.split('.')[0] == '6'), yaml_version or 'Install PyYAML>=6,<7 in the selected Python environment')
    packages = {name: package_version(name) for name in ('pytest','nbformat','boto3','ruff','pyspark','pyarrow','pypdf','python-docx','openpyxl','python-pptx')}
    missing = [name for name in ('pytest','nbformat','boto3') if not packages[name]]
    record('factory_verification_extras', not missing, 'Installed' if not missing else 'Missing: '+', '.join(missing)+'; human: python -m pip install -e ".[verification]" from factory', required=False)
    selection = None
    if yaml_version:
        try:
            from scripts import profile_registry as registry, security_policy
            selection = registry.config(root)
            registry.validate_workspace(root)
            record('workspace', True, selection['workspace'])
            if selection['workspace'] != 'factory':
                from scripts import workspace
                pin=workspace.status(root)
                record('release_lock', pin['status']!='drift', str(pin), required=True)
                if pin.get('revalidation_pending'): record('release_revalidation',False,'Human release revalidation required before gate/DEV checks',required=False)
            # This also makes manifest/policy drift visible before creation.
            policy_ok = security_policy.check(root)
            record('security_policy', policy_ok, 'Central policy/settings match' if policy_ok else 'Settings drift; human repair required')
            if policy_ok and same:
                from scripts.claude_preflight import smoke
                record('hook_smoke', smoke(exe, root) == 4, 'Four local allow/deny hook probes; not native Claude certification')
            else:
                record('hook_smoke', False, 'Blocked by PATH or policy check')
            if selection['workspace'] == 'project':
                record('physical_runtime_python', version == (3,11), 'Physical processing requires Python 3.11; structural checks only otherwise', required=False)
        except (ValueError, OSError, RuntimeError, TypeError, KeyError, ImportError, subprocess.TimeoutExpired) as exc:
            record('workspace_or_hook', False, str(exc))
    return {'version': VERSION, 'workspace': selection, 'checks': checks,
            'packages': packages, 'ready': all(c['status'] != 'fail' for c in checks.values()),
            'native_claude_verified': False, 'cloud_certified': False}


def preview(root, name, parent, *, project_type='greenfield', delivery_mode='standard',
            client='', description='', cicd_provider='pending', infrastructure_strategy='pending', delivery_strategy='manual'):
    from scripts import profile_registry as registry
    root = Path(root).resolve()
    if registry.config(root)['workspace'] != 'factory':
        raise ValueError('Bootstrap initialization is factory-only; open the original factory in a new session')
    from scripts.instance import bound
    if bound(root) is not None: raise ValueError('Instance already bound; extract another release for another client')
    from scripts.init_project import initialize
    if not (root/'profiles/export-manifest.json').is_file():
        raise ValueError('Factory inventory missing')
    name = registry.project_name(name)
    parent = physical_path(parent, existing=True)
    dest = physical_path(parent/name)
    if any((p/'.git').exists() or (p/'.git').is_symlink() for p in (parent, *parent.parents)):
        raise ValueError('Select a parent outside existing Git workspaces')
    for value, maximum in ((client, 200), (description, 2000)):
        if not isinstance(value, str) or len(value) > maximum or any(ord(c)<32 for c in value):
            raise ValueError('Invalid client alias/description; use bounded single-line text')
    options = dict(delivery_mode=delivery_mode, project_type=project_type, client=client, description=description,
                   cicd_provider=cicd_provider, infrastructure_strategy=infrastructure_strategy, delivery_strategy=delivery_strategy)
    report = initialize(root, name, None, None, dest, dry_run=True, **options)
    # Bind confirmation to exact normalized options, factory, manifest and destination.
    from scripts.workspace import identity
    plan = {'version':VERSION, 'factory':str(root), 'release':identity(root), 'options':options, 'plan':report,
            'inventory_sha256':hashlib.sha256((root/'profiles/export-manifest.json').read_bytes()).hexdigest()}
    plan['confirmation_sha256'] = hashlib.sha256(json.dumps(plan, sort_keys=True, ensure_ascii=False, separators=(',',':')).encode()).hexdigest()
    return plan


def create(root, name, parent, confirmation, **options):
    from scripts import security_policy
    plan = preview(root, name, parent, **options)
    if confirmation != plan['confirmation_sha256']:
        raise ValueError('Confirmation mismatch; review a fresh preview and obtain human confirmation')
    if not security_policy.check(root):
        raise ValueError('Settings drift; human repair required')
    if not doctor(root)['ready']:
        raise ValueError('Doctor failed; repair environment before creating')
    from scripts.init_project import initialize
    dest = Path(plan['plan']['destination'])
    report = initialize(root, name, None, None, dest, **plan['options'])
    result = doctor(dest)
    from scripts.workspace import load_lock
    if load_lock(dest)['release'] != plan['release']:
        result['ready']=False
        result['checks']['release_changed']={'status':'fail','detail':'Factory changed during creation; human repair required'}
    # The generator already validates the staged project; this is a separate post-create diagnostic.
    return {'version': VERSION, 'initialization':report, 'doctor':result,
            'status':'discovery-ready' if result['ready'] else 'created-needs-repair',
            'next': 'Open a NEW local Claude Desktop Code session at the destination, run /dea-doctor then /dea-start. Do not work from the factory session.',
            'gates_approved':False, 'git_initialized':False, 'cloud_resources_created':False}


def start(root=ROOT):
    """Report persisted metadata/counts only; no source text, search rebuild, approvals or writes."""
    from scripts import profile_registry as registry, security_policy, increment, inception, delivery_mode, devops, project_kb
    root = Path(root).resolve()
    selection = registry.config(root)
    registry.validate_workspace(root)
    if not security_policy.check(root):
        raise ValueError('Settings drift; run /dea-doctor and repair outside Claude')
    info = {'version':VERSION, 'workspace':selection, 'path':str(root), 'deployment_authorized':False,
            'human_approval_required':True}
    if selection['workspace']=='factory':
        return info | {'next':'Run /dea-doctor then /dea-init in this factory; use a new session for the generated workspace.'}
    from scripts import workspace
    info['release_lock']=workspace.status(root)
    if info['release_lock']['status']=='drift': raise ValueError('Managed release drift; human repair required')
    kb = project_kb.status(root)
    info.update(delivery_mode=delivery_mode.selected(root)['mode'], devops=devops.read(root),
                knowledge={'sources':kb['sources'],'records':kb['records'],'changes':kb['changes'],'conflict_records':len(kb['conflicts'])})
    if selection['workspace']=='discovery':
        data = inception.read(root, inception.PLAN)
        info.update(project_type=data['project_type'], proposed_use_cases=len(data['use_cases']), proposed_increments=len(data['increments']),
                    next='Run python -m scripts.context_plan --global-discovery; choose authorized inputs and draft Discovery. Human review/activation only. Assessment-only never activates.')
    else:
        rows=[]
        for ident, deps in increment.graph(root).items():
            wp=increment.workpack(root, ident)
            gates=increment.records(wp,'gates')
            stories=increment.records(wp,'stories')
            rows.append({'id':ident,'depends_on':deps,'recorded_gates':{g:gates.get(g,{}).get('status','not recorded') for g in registry.GATES},'story_ids':list(stories)})
        info.update(increments=rows, next='Choose an actual increment and story; run scripts.context_plan with its actual gate. Gate statuses are recorded, not independently validated. If none, obtain scope before drafting an increment.')
    if kb['changes']['approved'] or kb['changes']['applied']:
        info['knowledge_warning']='Approved/applied KB changes require scoped sync/revalidation; do not assume gate readiness.'
    return info


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='command',required=True)
    sub.add_parser('doctor'); sub.add_parser('start')
    for action in ('preview','create'):
        p=sub.add_parser(action)
        p.add_argument('--name',required=True,help='Project code: lowercase slug')
        p.add_argument('--parent',required=True,help='Existing absolute local parent folder')
        p.add_argument('--project-type',choices=['greenfield','evolution','migration','assessment-only'],default='greenfield')
        p.add_argument('--delivery-mode',choices=['lightweight','standard','enterprise'],default='standard')
        p.add_argument('--client',default='');p.add_argument('--description',default='')
        p.add_argument('--cicd-provider',choices=['github','azure-devops','existing','pending'],default='pending')
        p.add_argument('--infrastructure-strategy',choices=['terraform','existing','pending'],default='pending')
        p.add_argument('--delivery-strategy',choices=['controlled','manual','existing'],default='manual')
        if action=='create': p.add_argument('--confirm-plan',required=True)
    args=vars(parser.parse_args(argv)); action=args.pop('command')
    try:
        if action=='doctor': result=doctor(ROOT)
        elif action=='start': result=start(ROOT)
        else:
            if not (3,11)<=sys.version_info[:2]<=(3,14):
                raise ValueError('Bootstrap requires Python 3.11–3.14; run doctor')
            if action=='preview': result=preview(ROOT,**args)
            else:
                confirmation=args.pop('confirm_plan')
                result=create(ROOT,confirmation=confirmation,**args)
        print(json.dumps(result,indent=2,ensure_ascii=True))
        return 2 if result.get('ready') is False or result.get('status')=='created-needs-repair' else 0
    except (ValueError,OSError,RuntimeError,ImportError,TypeError,KeyError) as exc:
        parser.exit(2,f'Bootstrap blocked: {exc}\n')

if __name__=='__main__': raise SystemExit(main())
