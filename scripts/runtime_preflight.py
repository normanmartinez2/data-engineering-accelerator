"""Dependency inventory for the factory and selected release tier; no network or installation."""
import argparse
import importlib.metadata as md
import json
import shutil
import sys


def check_dependencies(profile, tier, *, include_tests=True):
    if tier not in ('local','runtime') or profile not in ('aws-glue','azure-databricks','azure-fabric','azure-native'):
        raise ValueError('Unknown profile or verification tier')
    packages = ['PyYAML'] + (['pytest'] if include_tests else [])
    if profile == 'aws-glue' and include_tests: packages.append('boto3')
    if profile == 'azure-native' and include_tests: packages.append('nbformat')
    if tier == 'runtime':
        packages += ['pyspark','pyarrow','nbformat','nbclient','ipykernel']
        if profile != 'aws-glue': packages.append('delta-spark')
    versions, missing = {}, []
    for name in dict.fromkeys(packages):
        try: versions[name] = md.version(name)
        except md.PackageNotFoundError: missing.append(name)
    if missing:
        raise ValueError(f'Dependency preflight ({profile}/{tier}): missing {", ".join(missing)}. Install .[verification] for local; .[test,verification,spark,parquet,notebook] plus .[delta] for Azure/factory in Python 3.11 for runtime.')
    return versions


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--profile',choices=['aws-glue','azure-databricks','azure-fabric','azure-native'],required=True)
    p.add_argument('--tier',choices=['local','runtime'],default='local'); a=p.parse_args()
    try:
        versions=check_dependencies(a.profile,a.tier)
        if a.tier=='runtime':
            from scripts.validate_execution import runtime
            runtime()
            if a.profile!='azure-fabric' and not shutil.which('terraform'): raise ValueError('Terraform executable missing')
        print(json.dumps({'profile':a.profile,'tier':a.tier,'python':sys.version,'packages':versions,'java':shutil.which('java'),'terraform':shutil.which('terraform'),'claude':shutil.which('claude')},indent=2))
    except (ValueError,OSError) as exc: p.exit(2,f'Preflight blocked: {exc}\n')
if __name__=='__main__': main()
