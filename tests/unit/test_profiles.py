"""Profile selection and project export: no cloud access or shell dispatch from YAML."""
from pathlib import Path
import ast,json,shutil,subprocess,sys
from hashlib import sha256
from zipfile import ZipFile
import yaml
import pytest
from scripts import profile_registry as registry
from scripts import init_project as initializer
ROOT=Path(__file__).resolve().parents[2]


def edit_yaml(root,rel,mutate):
    p=root/rel; d=yaml.safe_load(p.read_text(encoding='utf-8')); mutate(d); p.write_text(yaml.safe_dump(d,sort_keys=False),encoding='utf-8')


@pytest.fixture(scope='module',params=list(registry.SELECTIONS))
def generated(request,tmp_path_factory):
    cloud,platform=request.param; dest=tmp_path_factory.mktemp('projects')/f'example-{platform}'
    initializer.initialize(ROOT,f'example-{platform}',cloud,platform,dest)
    return cloud,platform,dest


def test_neutral_factory():
    assert registry.config(ROOT)=={'schema_version':2,'workspace':'factory','project':None,'cloud':None,'platform':None,'profile':None}
    assert registry.validate_workspace(ROOT)['status']=='factory'
    assert set(registry.available_ids(ROOT))==set(registry.PROFILE_IDS)
    for rel in ['src/glue','src/lambdas','infrastructure','scripts/platforms/aws_glue.py','.github/workflows/deploy.yml','.claude/skills/create-glue-job','dist']:
        assert not (ROOT/rel).exists(),rel
    with pytest.raises(registry.ProfileError,match='No active cloud'): registry.run_action(ROOT,'build')
    with pytest.raises(registry.ProfileError,match='No active cloud'): registry.stage_plan(ROOT,'G0')


@pytest.mark.parametrize('cloud,platform', [('aws','fabric'),('azure','glue'),('gcp','glue'),('azure','unknown'),('azure','../fabric'),(None,'fabric')])
def test_wrong_cloud_platform(cloud,platform,tmp_path):
    with pytest.raises(registry.ProfileError,match='Unsupported cloud/platform'): initializer.initialize(ROOT,'test-project',cloud,platform,tmp_path/'out')
    assert not (tmp_path/'out').exists()


@pytest.mark.parametrize('name',['../bad','bad/name','bad\\name','AA','a','CON','con','a-','abc '])
def test_bad_project_name(name,tmp_path):
    with pytest.raises(registry.ProfileError): initializer.initialize(ROOT,name,'azure','fabric',tmp_path/'out')
    assert not (tmp_path/'out').exists()


def test_dry_run_and_existing_destination(tmp_path):
    dest=tmp_path/'out'
    report=initializer.initialize(ROOT,'project-demo','azure','fabric',dest,dry_run=True)
    assert report['dry_run'] and not dest.exists() and not report['cloud_resources_created']
    dest.mkdir(); marker=dest/'protected.txt'; marker.write_text('keep')
    with pytest.raises(registry.ProfileError,match='already exists'): initializer.initialize(ROOT,'project-demo','azure','fabric',dest)
    assert list(dest.iterdir())==[marker] and marker.read_text()=='keep'
    with pytest.raises(registry.ProfileError,match='outside the factory'): initializer.initialize(ROOT,'project-demo','azure','fabric',ROOT/'new-project')


def test_generated_only_selected_assets(generated):
    cloud,platform,root=generated; pid=registry.SELECTIONS[(cloud,platform)]
    d=registry.validate_workspace(root,expected=pid)
    assert registry.available_ids(root)==(pid,)
    assert registry.config(root)['project']==f'example-{platform}'
    assert not (root/'profiles/export-manifest.json').exists() and not (root/'scripts/init_project.py').exists()
    assert not (root/'.git').exists() and not (root/'dist').exists()
    assert yaml.safe_load((root/'docs/project/gates.yaml').read_text())=={'gates':[]}
    assert yaml.safe_load((root/'docs/project/requirements.yaml').read_text())=={'requirements':[]}
    assert yaml.safe_load((root/'docs/project/use-cases.yaml').read_text())=={'use-cases':[]}
    assert d['status']=='reference'
    expected=set(registry.core(root)['skills'])|{s for ss in d['profile_skills'].values() for s in ss}
    assert {p.parent.name for p in (root/'.claude/skills').glob('*/SKILL.md')}==expected
    assert len(expected)==(27 if cloud=='aws' else 28)
    assert (root/'src/glue/customers_job.py').exists()==(cloud=='aws')
    assert (root/'src/lambdas/file_validator/handler.py').exists()==(cloud=='aws')
    assert (root/'infrastructure/modules/storage/main.tf').exists()==(cloud=='aws')
    assert (root/'platform/runtime-plan.yaml').exists()==(cloud=='azure')
    assert (root/'notebooks/platform/fabric_customers.ipynb').exists()==(platform=='fabric')
    assert (root/'src/platform_runtime/databricks_job.py').exists()==(platform=='databricks')
    assert (root/'src/platform_runtime/synapse_job.py').exists()==(platform=='native')
    assert (root/'.github/workflows/deploy.yml').exists()==(cloud=='aws')
    assert (root/'profiles/azure-databricks/external-skills.yaml').exists()==(platform=='databricks')
    for path in ('scripts/fabric_release.py','scripts/validate_fabric_reference.py','notebooks/platform/fabric_bronze.ipynb','notebooks/platform/fabric_silver.ipynb','notebooks/platform/fabric_gold.ipynb','src/platform_runtime/fabric_job.py'):
        assert (root/path).exists()==(platform=='fabric')
    for path in ('scripts/azure_native_release.py','scripts/validate_synapse_reference.py','notebooks/platform/synapse_bronze.ipynb','notebooks/platform/synapse_silver.ipynb','notebooks/platform/synapse_gold.ipynb'):
        assert (root/path).exists()==(platform=='native')
    for path in ('databricks.yml','resources/customer_order.job.yml','infrastructure/unity-catalog/main.tf','scripts/databricks_skills.py'):
        assert (root/path).exists()==(platform=='databricks')


def test_gate_routing(generated):
    cloud,platform,root=generated; pid=registry.SELECTIONS[(cloud,platform)]
    for gate in registry.GATES:
        r=registry.stage_plan(root,gate); assert r['profile']==pid and r['gate']==gate
        assert r['human_approval_required'] and r['cloud_release_blocked'] and not r['deployment_authorized']
        assert r['required_prior_gates']==list(registry.GATES[:registry.GATES.index(gate)])
        if gate=='G4':
            assert 'create-pyspark-transformation' in r['core_skill_candidates']
            assert set(r['profile_skill_candidates'])==set(registry.active(root)['profile_skills']['G4'])
        if gate=='G6': assert r['release_template'].endswith('release-readiness.md')
    with pytest.raises(registry.ProfileError,match='Unsupported local action'): registry.run_action(root,'deploy')


def test_cli_selected_metadata_and_build(generated):
    cloud,platform,root=generated
    def cli(*args):
        p=subprocess.run([sys.executable,'-m','scripts.profile',*args],cwd=root,text=True,capture_output=True); assert p.returncode==0,p.stderr+p.stdout; return p.stdout
    cli('validate');cli('run','validate-metadata');cli('run','build'); first=(root/'dist/manifest.json').read_bytes();cli('run','build')
    assert first==(root/'dist/manifest.json').read_bytes()
    if cloud=='aws':
        from scripts.reproducible_build import archive_content, canonical_bytes
        reference=ROOT/'profiles/aws-glue/reference-artifacts'
        ref=json.loads((reference/'manifest.json').read_text())
        for name,digest in ref.items():
            assert sha256((reference/name).read_bytes()).hexdigest()==digest
            assert sha256((root/'dist'/name).read_bytes()).hexdigest()==json.loads(first)[name]
            if name.endswith('.zip'):
                assert archive_content(root/'dist'/name)==archive_content(reference/name)
            else:
                assert (root/'dist'/name).read_bytes()==canonical_bytes((reference/name).read_bytes(),name)
    else:
        manifest=json.loads(first); assert manifest['artifact_type']==({'databricks':'databricks-reference-wheel-and-source-zip','fabric':'fabric-reference-notebooks-and-source-zip','native':'azure-native-reference-notebooks-and-source-zip'}.get(platform,'local-python-source-zip-not-deployable-bundle'))
        with ZipFile(root/'dist/application.zip') as z:
            assert 'datalake/customers.py' in z.namelist() and 'platform_runtime/snapshot.py' in z.namelist()
            assert 'sql/gold/customer_counts.sql' in z.namelist()
            assert not any('glue' in p or 'lambdas' in p for p in z.namelist())


def test_generated_negative_guards(generated,tmp_path):
    cloud,platform,src=generated; root=tmp_path/'copy'; shutil.copytree(src,root)
    selected=registry.active(root)['id']; conf=root/'config/project-profile.yaml'; original=conf.read_bytes()
    edit_yaml(root,'config/project-profile.yaml',lambda d:d.update(profile='azure-fabric' if selected!='azure-fabric' else 'aws-glue'))
    with pytest.raises(registry.ProfileError,match='mismatch'): registry.validate_workspace(root)
    conf.write_bytes(original); p=root/f'profiles/{selected}/profile.yaml'; before=p.read_bytes()
    edit_yaml(root,f'profiles/{selected}/profile.yaml',lambda d:d.update(status='production'))
    with pytest.raises(registry.ProfileError,match='No registered implementation'): registry.validate_workspace(root)
    p.write_bytes(before); edit_yaml(root,f'profiles/{selected}/profile.yaml',lambda d:d.update(local_actions=['deploy']))
    with pytest.raises(registry.ProfileError,match='Actions'): registry.validate_workspace(root)
    p.write_bytes(before); edit_yaml(root,f'profiles/{selected}/profile.yaml',lambda d:d['required_paths'].append('../outside'))
    with pytest.raises(registry.ProfileError,match='Invalid relative path'): registry.validate_workspace(root)
    p.write_bytes(before); edit_yaml(root,'docs/agentic/workflows/implementation.yaml',lambda d:d['skills'].append('create-glue-job'))
    with pytest.raises(registry.ProfileError,match='Non-core skill'): registry.validate_workspace(root)


def test_config_duplicate_and_missing(tmp_path):
    root=tmp_path/'out';initializer.initialize(ROOT,'project-demo','azure','fabric',root)
    p=root/'config/project-profile.yaml';p.write_text(p.read_text()+'profile: aws-glue\n')
    with pytest.raises(registry.ProfileError,match='unique strings'): registry.config(root)
    p.unlink()
    with pytest.raises(registry.ProfileError,match='Cannot load'): registry.config(root)


def test_no_private_export(tmp_path):
    factory=tmp_path/'factory';shutil.copytree(ROOT,factory,ignore=shutil.ignore_patterns('__pycache__','.pytest_cache','.venv','.git'))
    (factory/'docs/project/private.txt').write_text('private')
    (factory/'docs/discovery/inputs/private.txt').write_text('private')
    (factory/'.env').write_text('SECRET=private')
    dest=tmp_path/'out';initializer.initialize(factory,'project-demo','azure','fabric',dest)
    for rel in ['docs/project/private.txt','docs/discovery/inputs/private.txt','.env']: assert not (dest/rel).exists()
    manifest=factory/initializer.MANIFEST; d=json.loads(manifest.read_text()); d['common'].append('.env');manifest.write_text(json.dumps(d))
    with pytest.raises(registry.ProfileError,match='Forbidden private export'): initializer.initialize(factory,'project-next','azure','fabric',tmp_path/'other')


def test_external_candidates_are_not_installed(tmp_path):
    root=tmp_path/'out';initializer.initialize(ROOT,'project-demo','azure','databricks',root)
    d=registry.external_candidates(root); assert d['state']=='not-installed' and d['approved_revision'] is None
    assert not any((root/f'.claude/skills/{s["name"]}').exists() for s in d['skills'])
    edit_yaml(root,'profiles/azure-databricks/external-skills.yaml',lambda d:d.update(state='installed'))
    with pytest.raises(registry.ProfileError,match='not approved or installable'): registry.validate_workspace(root)


def test_common_core_no_sdk_imports():
    for p in [*(ROOT/'src/datalake').rglob('*.py'),ROOT/'scripts/profile_registry.py',ROOT/'scripts/init_project.py',ROOT/'scripts/validate_agentic.py']:
        for n in ast.walk(ast.parse(p.read_text())):
            banned={'boto3','botocore','awsglue','azure','databricks'}
            if isinstance(n,ast.Import): assert not {x.name.split('.')[0] for x in n.names}&banned,p
            if isinstance(n,ast.ImportFrom): assert (n.module or '').split('.')[0] not in banned,p


def test_noninteractive_cli_no_default(tmp_path):
    p=subprocess.run([sys.executable,'-m','scripts.init_project'],cwd=ROOT,capture_output=True,text=True,input='')
    assert p.returncode==2 and 'Non-interactive initialization requires' in p.stderr
    p=subprocess.run([sys.executable,'-m','scripts.profile','list'],cwd=ROOT,capture_output=True,text=True)
    assert p.returncode==0 and {d['id'] for d in json.loads(p.stdout)}==set(registry.PROFILE_IDS)


def test_generated_readme_and_profile_routing(generated):
    cloud,platform,root=generated
    pid=registry.SELECTIONS[(cloud,platform)]
    assert (root/'README.md').read_text().startswith(f'# example-{platform}\n')
    assert (root/'profiles/README.md').read_text().startswith(f'# Selected technology profile: {pid}\n')
    if platform=='fabric':
        result=registry.stage_plan(root,'G4')
        assert 'create-terraform-module' not in result['core_skill_candidates']
        assert 'create-terraform-module' in result['optional_core_skills']


def test_missing_required_asset_and_adapter(tmp_path):
    root=tmp_path/'out'; initializer.initialize(ROOT,'project-demo','azure','fabric',root)
    p=root/'platform/runtime-plan.yaml'; original=p.read_bytes();p.unlink()
    with pytest.raises(registry.ProfileError,match='Missing required asset'): registry.validate_workspace(root)
    p.write_bytes(original)
    (root/'.claude/skills/create-fabric-notebook/SKILL.md').unlink()
    with pytest.raises(registry.ProfileError,match='Missing native skill'): registry.validate_workspace(root)


def test_non_aws_no_boto3_and_no_deploy(generated):
    cloud,platform,root=generated
    assert ('boto3' in (root/'pyproject.toml').read_text()) == (cloud=='aws')
    assert ('delta = ' in (root/'pyproject.toml').read_text()) == (cloud=='azure')
    assert (root/'requirements-profile-test.txt').is_file()
    if cloud=='azure':
        assert 'delta-spark==3.2.1' in (root/'requirements-profile-test.txt').read_text()
    if cloud=='azure':
        assert not any('configure-aws-credentials' in p.read_text() for p in (root/'.github/workflows').glob('*.yml'))
        assert not (root/'docs/adr/002-storage-format.md').exists()


def test_full_build_lf_crlf(generated, tmp_path, monkeypatch):
    cloud,platform,source=generated; root=tmp_path/'project'
    shutil.copytree(source,root,ignore=shutil.ignore_patterns('__pycache__','dist'))
    monkeypatch.delenv('SOURCE_DATE_EPOCH',raising=False)
    def build():
        p=subprocess.run([sys.executable,'-m','scripts.profile','run','build'],cwd=root,text=True,capture_output=True)
        assert p.returncode==0,p.stderr+p.stdout
        return {f.name:f.read_bytes() for f in (root/'dist').iterdir() if f.is_file()}
    first=build()
    for path in (root/'src').rglob('*'):
        if path.suffix in ('.py','.sql'):
            path.write_bytes(path.read_bytes().replace(b'\r\n',b'\n').replace(b'\n',b'\r\n'))
    assert build()==first


def test_fabric_source_parity_and_release_definition(tmp_path):
    rel='src/platform_runtime/order_transformations.py'
    assert not (ROOT/'profiles/azure-fabric/assets'/rel).exists()
    dest=tmp_path/'fabric-reference';initializer.initialize(ROOT,'fabric-reference','azure','fabric',dest)
    assert (dest/rel).read_bytes()==(ROOT/rel).read_bytes()
    proc=subprocess.run([sys.executable,'-m','pytest','-q','tests/unit/test_fabric_reference.py','-k','not local_physical_delta'],cwd=dest,capture_output=True,text=True)
    assert proc.returncode==0,proc.stdout+proc.stderr


def test_native_source_parity_and_release_definition(tmp_path):
    rel='src/platform_runtime/order_transformations.py'
    assert not (ROOT/'profiles/azure-native/assets'/rel).exists()
    dest=tmp_path/'native-reference';initializer.initialize(ROOT,'native-reference','azure','native',dest)
    assert (dest/rel).read_bytes()==(ROOT/rel).read_bytes()
    proc=subprocess.run([sys.executable,'-m','pytest','-q','tests/unit/test_azure_native_reference.py','-k','not local_physical_delta'],cwd=dest,capture_output=True,text=True)
    assert proc.returncode==0,proc.stdout+proc.stderr
