"""Human-only offline activation: create a new implementation repository from reviewed discovery."""
import argparse
import json
from pathlib import Path
import shutil
import tempfile
from scripts import profile_registry as registry, inception, devops
from scripts.init_project import initialize
from scripts.increment import create, digest, safe_file

ROOT=Path(__file__).resolve().parents[1]


def activate(factory, source, destination, *, dry_run=False):
    factory=Path(factory).resolve(); source=Path(source).resolve(); raw=Path(destination).expanduser(); dest=raw.resolve()
    inception.require(not raw.is_symlink() and not dest.exists() and dest.parent.is_dir(),'Destination must be new with existing parent')
    inception.require(all(not(dest==r or dest.is_relative_to(r) or r.is_relative_to(dest)) for r in (factory,source)),'Destination must be independent of factory and discovery')
    inception.require(registry.config(source)['workspace']=='discovery','Source must be neutral discovery')
    registry.validate_workspace(source)
    plan=inception.reviewed(source)
    inception.require(plan['project_type']!='assessment-only','Assessment-only does not activate implementation')
    selection=registry.config(source); mode=inception.read(source,'config/delivery-mode.yaml')['mode']
    cloud,platform=next(k for k,v in registry.SELECTIONS.items() if v==plan['selected_profile'])
    dc=devops.read(source)
    report={'devops':dc,'project':selection['project'],'profile':plan['selected_profile'],'destination':str(dest),'snapshot_sha256':plan['snapshot_sha256'],'draft_increments':[i['id'] for i in plan['increments']],'dry_run':dry_run,'cloud_resources_created':False,'gates_approved':False,'source_modified':False}
    if dry_run: return report
    with tempfile.TemporaryDirectory(prefix='.dea-activation-',dir=dest.parent) as temp:
        stage=Path(temp)/'project'; initialize(factory,selection['project'],cloud,platform,stage,delivery_mode=mode,cicd_provider=dc['provider'],infrastructure_strategy=dc['infrastructure'],delivery_strategy=dc['delivery'])
        # Only the reviewed source snapshot is copied; no scripts/settings/.git/credentials from source.
        for rel,expected in plan['source_files'].items():
            original=safe_file(source,rel); target=stage/rel; target.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(original,target)
            if rel=="knowledge/private/state.json": target.chmod(0o600)
            inception.require(digest(target)==expected,f'Source changed during transfer: {rel}')
        # Preserve review and verify source again before publishing.
        shutil.copyfile(safe_file(source,inception.REVIEW),stage/inception.REVIEW)
        inception.require(inception.reviewed(source)==plan and digest(stage/inception.REVIEW)==digest(safe_file(source,inception.REVIEW)),'Review changed during transfer')
        # Binding to snapshot is a receipt, not a cloud or gate approval.
        inception.write(stage/'docs/project/foundation/activation.yaml',{'schema_version':1,'discovery_snapshot_sha256':plan['snapshot_sha256'],'profile':plan['selected_profile'],'source_files':plan['source_files'],'gates_approved':False})
        for item in plan['increments']:
            create(stage,item['id'],item['title'],item['depends_on'],use_case_refs=item['use_case_refs'])
        registry.validate_workspace(stage,expected=plan['selected_profile'])
        # Atomic directory reservation + exclusive writes; source untouched. Never overwrite another repo.
        dest.mkdir(exist_ok=False)
        for path in sorted(stage.rglob('*')):
            if path.is_file():
                target=dest/path.relative_to(stage); target.parent.mkdir(parents=True,exist_ok=True)
                with path.open('rb') as src,target.open('xb') as out: shutil.copyfileobj(src,out)
                if path.relative_to(stage).as_posix()=='knowledge/private/state.json': target.chmod(0o600)
                shutil.copymode(path,target)
    return report


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--source',required=True,type=Path);p.add_argument('--destination',required=True,type=Path);p.add_argument('--dry-run',action='store_true'); a=p.parse_args(argv)
    try: print(json.dumps(activate(ROOT,a.source,a.destination,dry_run=a.dry_run),indent=2));return 0
    except (ValueError,OSError,KeyError,TypeError) as exc: p.exit(2,f'Activation blocked: {exc}\n')

if __name__=='__main__': raise SystemExit(main())
