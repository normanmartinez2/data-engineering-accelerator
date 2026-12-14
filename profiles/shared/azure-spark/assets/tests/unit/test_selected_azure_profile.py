"""Validate local profile adapters and runtime path guards without contacting a cloud."""
from pathlib import Path
from hashlib import sha256
import json
from zipfile import ZipFile
import pytest
from scripts import profile_registry as registry
from platform_runtime.snapshot import validate_paths,run_snapshot
ROOT=Path(__file__).resolve().parents[2]


def paths(profile):
    host='work@onelake.dfs.fabric.microsoft.com/lake.lakehouse/Files' if profile=='azure-fabric' else 'container@account123.dfs.core.windows.net'
    return {k:f'abfss://{host}/{k}' for k in ('source','bronze','silver','quarantine','gold')}


def test_path_guard_and_no_remote_execution():
    pid=registry.active(ROOT)['id']; p=paths(pid)
    assert validate_paths(pid,p)==('parquet' if pid=='azure-native' else 'delta')
    with pytest.raises(PermissionError): run_snapshot(None,pid,p)
    p['silver']=p['source']+'/child'
    with pytest.raises(ValueError,match='Overlapping'): validate_paths(pid,p)
    p=paths(pid);p['gold']='s3://bucket/out'
    with pytest.raises(ValueError): validate_paths(pid,p)
    p=paths(pid);p['gold']=p['bronze']+'/%2E%2E'
    with pytest.raises(ValueError): validate_paths(pid,p)


def test_azure_build_and_metadata():
    registry.run_action(ROOT,'validate-metadata');registry.run_action(ROOT,'build')
    m=json.loads((ROOT/'dist/manifest.json').read_text())
    assert m['profile']==registry.active(ROOT)['id'] and sha256((ROOT/'dist/application.zip').read_bytes()).hexdigest()==m['sha256']['application.zip']
    with ZipFile(ROOT/'dist/application.zip') as z:
        assert 'platform_runtime/snapshot.py' in z.namelist() and 'datalake/sql_bundle.py' in z.namelist()
    with pytest.raises(registry.ProfileError): registry.run_action(ROOT,'deploy')
