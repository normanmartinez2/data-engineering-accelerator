"""Local-only engineering starter for the explicitly selected Azure platform."""
from pathlib import Path
from hashlib import sha256
from scripts.reproducible_build import package, archive_content
import json
from scripts import profile_registry as registry
from scripts.build_sql_bundle import build as build_sql_bundle


def validate_metadata(root: Path):
    d=registry.require_active(root)
    plan=registry._read(root,"platform/runtime-plan.yaml")
    expected_format="parquet" if d["id"]=="azure-native" else "delta"
    if set(plan)!={"schema_version","profile","status","format","stages","environments","resource_ownership","runtime_parameters","cloud_deployment_ready"} or type(plan["schema_version"]) is not int or plan["schema_version"]!=1:
        raise registry.ProfileError("Invalid runtime plan schema")
    if plan["profile"]!=d["id"] or plan["status"]!="draft" or plan["format"]!=expected_format or plan["cloud_deployment_ready"] is not False:
        raise registry.ProfileError("Runtime plan conflicts with starter profile or attempts to authorize release")
    expected={"bronze":[],"silver":["bronze"],"quarantine":["silver"],"gold":["silver"]}
    if plan["stages"]!=expected or plan["environments"]!=["dev","uat","prod"]:
        raise registry.ProfileError("Unexpected demo DAG or environment plan")
    if plan["runtime_parameters"]!={k:None for k in ("source","bronze","silver","quarantine","gold")}:
        raise registry.ProfileError("Starter runtime plan cannot contain live storage paths")
    ownership=plan["resource_ownership"]
    if not isinstance(ownership,dict) or set(ownership)!={"platform","application"} or not all(isinstance(s,str) and s.strip() for s in ownership.values()):
        raise registry.ProfileError("Resource ownership not defined")
    # The common synthetic workpack is checked separately by CI; no gate is auto-approved.
    print(f"{d['id']}: draft platform metadata validation passed (not vendor API/schema validation)")
    return 0


def build(root: Path):
    validate_metadata(root)
    build_sql_bundle(root)
    dist=root/"dist"; dist.mkdir(exist_ok=True)
    output=dist/"application.zip"
    files=[]
    for base in ("src/datalake","src/platform_runtime"):
        files.extend((p,p.relative_to(root/"src").as_posix()) for p in (root/base).rglob("*.py"))
    files.extend((p,p.relative_to(root/"src").as_posix()) for p in (root/"src/sql").rglob("*.sql"))
    package(output, files)
    manifest={"profile":registry.active(root)["id"],"artifact_type":"local-python-source-zip-not-deployable-bundle","sha256":{output.name:sha256(output.read_bytes()).hexdigest()}}
    (dist/"manifest.json").write_text(json.dumps(manifest,indent=2)+"\n",encoding="utf-8",newline="\n")
    (dist/"content-manifest.json").write_text(json.dumps({output.name:archive_content(output)},indent=2,sort_keys=True)+"\n",encoding="utf-8",newline="\n")
    print(json.dumps(manifest,indent=2)); return 0


def run_local(root: Path):
    # Only the common synthetic Spark program. Do not write to Azure or simulate a managed runtime.
    import subprocess,sys
    proc=subprocess.run([sys.executable,"-m","scripts.run_uc001"],cwd=root,check=False)
    return proc.returncode
