"""Offline CI/CD provider selection. No Git, remote API or deployment side effects."""
import argparse
import json
from pathlib import Path
import yaml

PROVIDERS=('github','azure-devops','existing','pending')
CONFIG='config/devops.yaml'

def configuration(provider, infrastructure='terraform', delivery='controlled'):
    if provider not in PROVIDERS or infrastructure not in ('terraform','existing','pending') or delivery not in ('controlled','manual','existing'):
        raise ValueError('Invalid DevOps selection')
    return {'schema_version':1,'provider':provider,'infrastructure':infrastructure,'delivery':delivery,'environments':['dev','uat','prod']}

def read(root):
    p=Path(root)/CONFIG
    if not p.exists(): return configuration('github') # legacy RC4 import only
    d=yaml.safe_load(p.read_text(encoding='utf-8'))
    if not isinstance(d,dict) or d!=configuration(d.get('provider'),d.get('infrastructure'),d.get('delivery')): raise ValueError('Invalid DevOps configuration')
    return d

def write(root,d):
    (Path(root)/CONFIG).write_text(yaml.safe_dump(d,sort_keys=False),encoding='utf-8')

def azure_pipeline(github_ci):
    """Translate only the reviewed built-in CI steps; do not evaluate arbitrary YAML."""
    steps=yaml.load(github_ci,Loader=yaml.BaseLoader)['jobs']['validate']['steps']
    out=[{'checkout':'self','persistCredentials':False}]
    for s in steps:
        u=s.get('uses','')
        if u.startswith('actions/checkout@'): continue
        if u.startswith('actions/setup-python@'):
            out.append({'task':'UsePythonVersion@0','inputs':{'versionSpec':'3.11','addToPath':True}})
        elif u.startswith('actions/setup-java@'):
            out.append({'task':'JavaToolInstaller@0','inputs':{'versionSpec':'17','jdkArchitectureOption':'x64','jdkSourceOption':'PreInstalled'}})
        elif u.startswith('hashicorp/setup-terraform@'):
            # Pin the exact official archive checksum; no unreviewed marketplace extension.
            out.append({'bash': '''set -euo pipefail
[ "$(uname -m)" = x86_64 ]
folder="$(Agent.TempDirectory)/dea-terraform-1.10.5"
mkdir -p "$folder"
curl --fail --silent --show-error --proto '=https' --tlsv1.2 --location 'https://releases.hashicorp.com/terraform/1.10.5/terraform_1.10.5_linux_amd64.zip' -o "$folder/terraform.zip"
printf '%s  %s\n' '0566a24f5332098b15716ebc394be503f4094acba5ba529bf5eb0698ed5e2a90' "$folder/terraform.zip" | sha256sum --check --strict
unzip -o "$folder/terraform.zip" terraform -d "$folder"
"$folder/terraform" version
printf '##vso[task.prependpath]%s\n' "$folder"''','displayName':'Install checksum-pinned Terraform 1.10.5 (Linux x64)'})
        elif 'run' in s:
            item={'bash':'set -euo pipefail\n'+s['run'],'displayName':s.get('name',s['run'].splitlines()[0])[:100]}
            if 'env' in s:item['env']=s['env']
            out.append(item)
        else: raise ValueError('Unknown built-in CI step')
    out += [{'bash':'python -m scripts.delivery_artifact seal && python -m scripts.delivery_artifact verify','displayName':'Bind artifact to commit SHA'}, {'publish':'dist','artifact':'engineering-build','displayName':'Publish reviewed build artifacts'}]
    return {'trigger':{'branches':{'include':['main']}},'pr':'none','pool':{'vmImage':'ubuntu-latest'},'steps':out}

def configure_project(root,config):
    root=Path(root); provider=config['provider']; write(root,config)
    if provider=='pending':raise ValueError('Select CI/CD provider before implementation')
    ci=root/'.github/workflows/ci.yml'
    if provider in ('github','azure-devops'):
        text=ci.read_text(encoding='utf-8')
        # The same reference validation steps feed both providers.
        text+='\n      - run: python -m scripts.supply_chain_check\n'
        if config['infrastructure']=='terraform' and (root/'infrastructure/knowledge-foundation/main.tf').is_file():
            if 'hashicorp/setup-terraform@' not in text:
                text+='      - uses: hashicorp/setup-terraform@b9cd54a3c349d3f38e8881555d616ced269862dd # v3.1.2\n        with:\n          terraform_version: 1.10.5\n'
            text+='      - run: terraform -chdir=infrastructure/knowledge-foundation init -backend=false -input=false\n      - run: terraform -chdir=infrastructure/knowledge-foundation validate\n'
        ci.write_text(text,encoding='utf-8')
    if provider=='github':
        # preserve pinned actions, publish output from successful CI only
        s=ci.read_text(encoding='utf-8')
        s+='\n      - run: python -m scripts.delivery_artifact seal\n      - run: python -m scripts.delivery_artifact verify\n      - name: Publish engineering build\n        uses: actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02 # v4.6.2\n        with:\n          name: engineering-build\n          path: dist/\n          if-no-files-found: error\n'
        ci.write_text(s,encoding='utf-8')
    else:
        if provider=='azure-devops':
            pr=root/'.github/pull_request_template.md'
            if pr.is_file():
                dst=root/'.azuredevops/pull_request_template.md';dst.parent.mkdir(exist_ok=True);dst.write_bytes(pr.read_bytes());pr.unlink()
            (root/'azure-pipelines.yml').write_text('# Azure Repos: configure required Build Validation branch policy for main.\n'+yaml.safe_dump(azure_pipeline(ci.read_text(encoding='utf-8')),sort_keys=False),encoding='utf-8')
        # Do not activate competing CI/CD providers. Preserve original templates in factory.
        for p in (root/'.github/workflows').glob('*.yml'): p.unlink()
    if (root/'scripts/knowledge_publish.py').is_file() and config['delivery']=='controlled':
        from scripts.devops_templates import github_cd, azure_cd
        if provider=='github': (root/'.github/workflows/knowledge-dev.yml').write_text(github_cd(),encoding='utf-8')
        elif provider=='azure-devops': (root/'azure-pipelines-knowledge-dev.yml').write_text(azure_cd(),encoding='utf-8')
    return config

def validate(root):
    root=Path(root); d=read(root); provider=d['provider']
    from scripts.profile_registry import config as profile_config
    if profile_config(root)['workspace']=='discovery':
        if any((root/'.github/workflows').glob('*.yml')) or (root/'azure-pipelines.yml').exists():raise ValueError('Discovery cannot contain active CI workflows')
        return d
    if provider=='github' and not (root/'.github/workflows/ci.yml').is_file():raise ValueError('Missing GitHub CI')
    if provider=='azure-devops' and not (root/'azure-pipelines.yml').is_file():raise ValueError('Missing Azure Pipelines CI')
    if provider!='github' and any((root/'.github/workflows').glob('*.yml')):raise ValueError('Unexpected GitHub workflows')
    if provider!='azure-devops' and any(root.glob('azure-pipelines*.yml')):raise ValueError('Unexpected Azure pipeline')
    return d

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('action',choices=['show','validate']);a=p.parse_args();root=Path(__file__).resolve().parents[1]
    try: print(json.dumps(read(root) if a.action=='show' else validate(root),indent=2));return 0
    except (ValueError,OSError) as exc:p.exit(2,str(exc)+'\n')
if __name__=='__main__':raise SystemExit(main())
