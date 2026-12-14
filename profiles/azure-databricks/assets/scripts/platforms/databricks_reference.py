"""Selected Databricks adapter: local source ZIP plus installable pure Python wheel."""
import base64
import csv
import hashlib
import io
import json
from pathlib import Path
import tempfile
from scripts import profile_registry as registry
from scripts.reproducible_build import package, canonical_bytes, archive_content
from scripts.build_sql_bundle import build as build_sql_bundle

DIST = 'dea_databricks_reference-0.7.0'
WHEEL = DIST + '-py3-none-any.whl'
INFO = DIST + '.dist-info'


def validate_metadata(root):
    registry.require_active(root, 'azure-databricks')
    bundle = registry._read(root, 'databricks.yml')
    if set(bundle['targets']) != {'dev', 'uat'} or any(t.get('default') is not False for t in bundle['targets'].values()):
        raise registry.ProfileError('Only explicit non-production reference targets are allowed')
    if bundle.get('sync',{}).get('exclude') != ['**'] or set(bundle.get('variables',{})) != {'catalog','cluster_id','run_as_application_id'} or bundle.get('run_as') != {'service_principal_name':'${var.run_as_application_id}'}:
        raise registry.ProfileError('Reference sync, variables or runtime identity changed')
    job = registry._read(root, 'resources/customer_order.job.yml')['resources']['jobs']['customer_order_reference']
    tasks = job['tasks']
    if job.get('max_concurrent_runs') != 1 or job.get('schedule') or job.get('trigger') or [t['task_key'] for t in tasks] != ['bronze', 'silver', 'gold']:
        raise registry.ProfileError('Unexpected reference task graph, concurrency or trigger')
    for i, t in enumerate(tasks):
        expected = [] if i == 0 else [{'task_key': tasks[i-1]['task_key']}]
        if t.get('depends_on', []) != expected or t.get('existing_cluster_id') != '${var.cluster_id}' or t['python_wheel_task']['package_name'] != 'dea_databricks_reference' or t['python_wheel_task']['entry_point'] != 'run':
            raise registry.ProfileError('Invalid reference task dependency, compute or wheel')
        if t.get('libraries') != [{'whl':'../dist/'+WHEEL}] or t['python_wheel_task']['parameters'] != ['--stage', t['task_key'], '--catalog', '${var.catalog}', '--target', '${bundle.target}', '--confirm-synthetic', 'yes']:
            raise registry.ProfileError('Unexpected reference task parameters')
    print('Databricks reference metadata checks passed (not vendor validation).')
    return 0


def build_wheel(root, output):
    # Staged source is normalized before hashing; RECORD covers every file except itself.
    with tempfile.TemporaryDirectory() as temp:
        stage = Path(temp)
        names = []
        for pkg in ('datalake', 'platform_runtime'):
            for p in (root/'src'/pkg).rglob('*.py'):
                name = p.relative_to(root/'src').as_posix()
                dest = stage/name; dest.parent.mkdir(parents=True, exist_ok=True)
                dest.write_bytes(canonical_bytes(p.read_bytes(), name)); names.append(name)
        info = stage/INFO; info.mkdir()
        metadata = {'METADATA': 'Metadata-Version: 2.1\nName: dea-databricks-reference\nVersion: 0.7.0\nRequires-Python: >=3.10,<3.13\nSummary: Synthetic Databricks reference workload\n',
                    'WHEEL': 'Wheel-Version: 1.0\nGenerator: dea-reference\nRoot-Is-Purelib: true\nTag: py3-none-any\n',
                    'entry_points.txt': '[console_scripts]\nrun = platform_runtime.databricks_job:main\n'}
        for name, text in metadata.items():
            (info/name).write_bytes(text.encode('utf-8')); names.append(f'{INFO}/{name}')
        stream = io.StringIO(newline=''); writer = csv.writer(stream, lineterminator='\n')
        for name in sorted(names):
            data = (stage/name).read_bytes()
            digest = base64.urlsafe_b64encode(hashlib.sha256(data).digest()).rstrip(b'=').decode('ascii')
            writer.writerow([name, 'sha256='+digest, len(data)])
        rec = f'{INFO}/RECORD'; writer.writerow([rec, '', '']); (stage/rec).write_bytes(stream.getvalue().encode('utf-8')); names.append(rec)
        package(output, [(stage/name, name) for name in names])


def build(root):
    validate_metadata(root)
    build_sql_bundle(root)
    dist = root/'dist'; dist.mkdir(exist_ok=True)
    files = [(p,p.relative_to(root/'src').as_posix()) for folder in ('datalake','platform_runtime','sql') for p in (root/'src'/folder).rglob('*') if p.suffix in ('.py','.sql')]
    package(dist/'application.zip', files)
    build_wheel(root, dist/WHEEL)
    artifacts = ['application.zip', WHEEL]
    manifest = {'profile':'azure-databricks','artifact_type':'databricks-reference-wheel-and-source-zip','sha256':{n:hashlib.sha256((dist/n).read_bytes()).hexdigest() for n in artifacts}}
    (dist/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8',newline='\n')
    (dist/'content-manifest.json').write_text(json.dumps({n:archive_content(dist/n) for n in artifacts},indent=2,sort_keys=True)+'\n',encoding='utf-8',newline='\n')
    return 0


def run_local(root):
    # Real Spark + open-source Delta test, no cloud; strict fail when missing dependencies.
    import subprocess, sys, os
    dest=root/'data/local/databricks-reference'
    dest.parent.mkdir(parents=True,exist_ok=True)
    return subprocess.run([sys.executable,'-m','scripts.run_databricks_local','--destination',str(dest)],cwd=root).returncode
