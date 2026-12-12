"""Fabric reference local actions. Build only; cloud item requests are a separate human step."""
import json,sys,subprocess,tempfile
from pathlib import Path
from hashlib import sha256
from scripts import profile_registry as registry
from scripts.reproducible_build import package,archive_content
from scripts.build_sql_bundle import build as build_sql_bundle
from scripts.fabric_release import notebook,as_json,STAGES

def validate_metadata(root):
    registry.require_active(root,'azure-fabric')
    p=registry._read(root,'platform/fabric-items-plan.yaml')
    if p!={'schema_version':1,'kind':'fabric-reference-create-only','profile':'azure-fabric','status':'reference','stages':list(STAGES),'dependencies':{'bronze':[],'silver':['bronze'],'gold':['silver']},'targets':['dev','uat'],'lakehouse_schemas':False,'deployment_enabled':False,'runtime_certified':False}: raise registry.ProfileError('Unexpected Fabric reference plan')
    q=registry._read(root,'platform/runtime-plan.yaml')
    if q['cloud_deployment_ready'] is not False or q['status']!='reference' or q['profile']!='azure-fabric' or q['environments']!=['dev','uat'] or q['format']!='delta' or any(v is not None for v in q['runtime_parameters'].values()): raise registry.ProfileError('Unexpected Fabric runtime plan')
    for stage in STAGES:
        if json.loads((root/f'notebooks/platform/fabric_{stage}.ipynb').read_text(encoding='utf-8'))!=notebook(root,stage): raise registry.ProfileError(f'Stale generated notebook: {stage}')
    print('Fabric reference metadata checks passed (offline; not vendor validation).');return 0

def build(root):
    validate_metadata(root);build_sql_bundle(root)
    dist=root/'dist';dist.mkdir(exist_ok=True)
    files=[(p,p.relative_to(root/'src').as_posix()) for folder in ('datalake','platform_runtime','sql') for p in (root/'src'/folder).rglob('*') if p.suffix in ('.py','.sql')]
    package(dist/'application.zip',files)
    with tempfile.TemporaryDirectory() as t:
        base=Path(t); assets=[]
        for stage in STAGES:
            p=base/f'fabric_{stage}.ipynb';p.write_bytes(as_json(notebook(root,stage)));assets.append((p,p.name))
        package(dist/'fabric-notebooks.zip',assets)
    names=['application.zip','fabric-notebooks.zip']
    (dist/'manifest.json').write_bytes(as_json({'profile':'azure-fabric','artifact_type':'fabric-reference-notebooks-and-source-zip','sha256':{n:sha256((dist/n).read_bytes()).hexdigest() for n in names}}))
    (dist/'content-manifest.json').write_bytes(as_json({n:archive_content(dist/n) for n in names}));return 0

def run_local(root):
    dest=root/'data/local/fabric-reference';dest.parent.mkdir(parents=True,exist_ok=True)
    return subprocess.run([sys.executable,'-m','scripts.run_fabric_local','--destination',str(dest)],cwd=root).returncode
