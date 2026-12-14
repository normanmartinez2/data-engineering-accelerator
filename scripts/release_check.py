"""Human-operated release verification. Local and strict runtime tiers; never cloud certification.
Run trusted synthetic code in an isolated account. No deployment, gate approvals or credentials.
"""
import argparse
from datetime import datetime, timezone
from hashlib import sha256
import importlib.metadata
import json
import os
import re
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from scripts import profile_registry as registry
from scripts.evidence.integrity import digest, inventory
from scripts.validate_execution import child_env, runtime
from scripts.certification_evidence import verify_summary, EXPECTED
from scripts.runtime_preflight import check_dependencies

ROOT = Path(__file__).resolve().parents[1]
VERSION = '1.0.0-rc9.2'
MANIFEST = 'pipelines/examples/retail-incremental.yaml'
EXPECTED_INCREMENTAL = 'docs/agentic/examples/enterprise-release/incremental-expected.json'
CORE = 'src/platform_runtime/order_transformations.py'
# The post-run report is written after certification; never include it in the source-code binding.
POST_RUN_DOC = 'docs/agentic/validation-v1.0.0-rc9.2.md'
LABS = {'aws-glue':'scripts.run_aws_reference','azure-native':'scripts.run_synapse_local',
        'azure-fabric':'scripts.run_fabric_local','azure-databricks':'scripts.run_databricks_local'}
TERRAFORM = {'aws-glue':('infrastructure/bootstrap',*(f'infrastructure/environments/{x}' for x in ('dev','uat','prod'))),
             'azure-native':('infrastructure/azure',),'azure-databricks':('infrastructure/azure','infrastructure/unity-catalog'),
             'azure-fabric':()}
# Optional knowledge root for Azure reference builds; selected runtime includes its validation.


def write_json(path, value):
    with Path(path).open('x',encoding='utf-8',newline='\n') as f:
        json.dump(value,f,indent=2,sort_keys=True);f.write('\n')


def new_dir(root, destination):
    p=Path(destination).expanduser().absolute()
    if p.exists() or p.is_symlink() or not p.parent.is_dir() or p.resolve().is_relative_to(root.resolve()):
        raise ValueError('Use a new evidence directory outside the repository')
    p.mkdir(exist_ok=False)
    return p.resolve()


def check_incremental(observed, expected):
    """Fixed QA acceptance for every field in the persisted final synthetic rows."""
    if observed['watermark'] != 3 or set(observed['rows']) != set(expected):
        raise ValueError('Incremental dataset or watermark mismatch')
    def canonical(rows):
        return sorted(json.dumps(r,sort_keys=True,separators=(',',':')) for r in rows)
    for key in expected:
        if canonical(observed['rows'][key]) != canonical(expected[key]):
            raise ValueError(f'Incremental record-level mismatch: {key}')
    if sum(r['revenue_minor'] for r in observed['rows']['gold_country']) != 4250:
        raise ValueError('Revenue mismatch')
    return {'watermark':3,'state_hash':observed['state_hash'],'revenue_minor':4250,'orders':3}


def fingerprints(root):
    paths=sorted(p for p in (root/'dist').iterdir() if p.is_file())
    if not paths or not (root/'dist/manifest.json').is_file(): raise ValueError('Build missing manifest')
    return {p.name:digest(p) for p in paths}


def tracked_sources(root):
    # Capture actual baseline bytes, including docs/tests/fixtures, excluding generated/runtime/private data.
    skip={'.git','.venv','.terraform','__pycache__','.pytest_cache','.ruff_cache','dist','logs','local','build','.aws'}
    result={}
    for p in sorted(root.rglob('*')):
        rel=p.relative_to(root)
        if rel.as_posix()==POST_RUN_DOC or rel.parts[0] in ('maintenance','extensions') or rel.as_posix() in ('.dea/maintenance.json','.dea/transaction.json') or (rel.parts[0]=='knowledge' and rel.as_posix()!='knowledge/README.md'):continue
        if any(s in skip or s.endswith('.egg-info') for s in rel.parts): continue
        if p.is_symlink(): raise ValueError(f'Unexpected symlink in verification source: {rel}')
        if p.is_file():
            if p.name.startswith('.env') and p.name!='.env.example' or p.name.endswith(('.tfstate','.pem','.tfplan','.tfvars')):
                raise ValueError('Private credential/state file in verification workspace')
            result[rel.as_posix()]=digest(p)
    return result


def test_counts(log):
    lines=Path(log).read_text(encoding='utf-8',errors='replace').splitlines()
    totals=[line for line in lines if re.search(r'\b\d+ passed\b',line) and ' in ' in line]
    if not totals:raise ValueError('Missing pytest result summary')
    return {k:int(m.group(1)) if (m:=re.search(r'\b(\d+) '+k+r'\b',totals[-1])) else 0 for k in ('passed','skipped','failed','errors')}


def expected_sources(root, profile):
    """Recreate the deterministic selected project; do not trust claimed source hashes."""
    from scripts.init_project import initialize
    cloud,platform=next(k for k,v in registry.SELECTIONS.items() if v==profile)
    with tempfile.TemporaryDirectory(prefix='dea-source-audit-') as t:
        project=Path(t)/'project'
        initialize(root,'enterprise-'+platform,cloud,platform,project,delivery_mode='enterprise')
        return tracked_sources(project)


def selected(root, out, tier='local', *, include_tests=True):
    root=Path(root).resolve();out=Path(out).resolve(); pid=registry.require_active(root)['id']
    if tier not in ('local','runtime'): raise ValueError('Unknown tier')
    record={'version':VERSION,'profile':pid,'tier':tier,'status':'failed','cloud_certified':False,
            'assistant_execution_verified':False,'deployment_authorized':False,'checks':[],
            'python':sys.version,'started_utc':datetime.now(timezone.utc).isoformat()}
    env=child_env(root);env.pop('REQUIRE_SPARK',None)
    env.update(PYTHONDONTWRITEBYTECODE='1')
    if tier=='runtime':
        env['REQUIRE_SPARK']='1'
        if pid!='aws-glue':env['REQUIRE_DELTA']='1'
    def step(name,args,timeout=900):
        log=out/(name+'.log');entry={'name':name,'command':list(args),'log':log.name}
        record['checks'].append(entry)
        try:
            # Use a private binary spool, then publish only closed bytes. Never rewrite a finalized log.
            with tempfile.TemporaryFile(mode='w+b') as spool:
                try:
                    p=subprocess.run(args,cwd=root,env=env,stdout=spool,stderr=subprocess.STDOUT,timeout=timeout)
                finally:
                    spool.seek(0)
                    with log.open('xb') as f:
                        shutil.copyfileobj(spool,f)
                        f.flush(); os.fsync(f.fileno())
            entry['exit_code']=p.returncode
        except (OSError,subprocess.TimeoutExpired) as exc:
            entry['error']=str(exc);entry['exit_code']=None
            raise ValueError(f'{name} failed: {exc}') from exc
        finally:
            if log.is_file():entry['log_sha256']=digest(log)
        if p.returncode:raise ValueError(f'{name} failed ({p.returncode}); see {log.name}')
        return log
    def py(name,*args,timeout=900):return step(name,[sys.executable,*args],timeout)
    try:
        record['environment_inventory']={'python':sys.version,'java':shutil.which('java'),'terraform':shutil.which('terraform'),'claude':shutil.which('claude')}
        record['dependencies']=check_dependencies(pid,tier,include_tests=include_tests)
        if tier=='runtime':
            record['runtime']=runtime()
            if pid!='aws-glue':
                delta=importlib.metadata.version('delta-spark')
                if delta!='3.2.1':raise ValueError('Local runtime tier requires delta-spark 3.2.1')
                record['runtime']['delta-spark']=delta
            if TERRAFORM[pid] and not shutil.which('terraform'):raise ValueError('Terraform required for this profile')
        record['source_sha256']=tracked_sources(root)
        record['common_transform_sha256']=digest(root/CORE)
        py('profile','-m','scripts.profile','validate','--expect',pid)
        py('policy','-m','scripts.security_policy')
        py('metadata','-m','scripts.profile','run','validate-metadata')
        py('build-first','-m','scripts.profile','run','build');first=fingerprints(root)
        py('build-replay','-m','scripts.profile','run','build')
        if first!=fingerprints(root):raise ValueError('Artifact hashes differ on rebuild')
        record['build_sha256']=first
        shutil.copytree(root/'dist',out/'build')
        state='data/local/enterprise-release.sqlite'
        if (root/state).exists():raise ValueError('Use a fresh selected project; release state already exists')
        for i in range(1,4):
            py(f'batch-{i}','-m','scripts.run_incremental','--manifest',MANIFEST,'--batch',f'data/samples/incremental/batch-{i}.json','--state',state)
        first_state=json.loads(py('inspect-first','-m','scripts.inspect_incremental','--state',state,'--include-rows').read_text(encoding='utf-8'))
        expected=json.loads((root/EXPECTED_INCREMENTAL).read_text(encoding='utf-8'))
        record['incremental']=check_incremental(first_state,expected)
        replay=json.loads(py('batch-replay','-m','scripts.run_incremental','--manifest',MANIFEST,'--batch','data/samples/incremental/batch-3.json','--state',state).read_text(encoding='utf-8'))
        after=json.loads(py('inspect-replay','-m','scripts.inspect_incremental','--state',state,'--include-rows').read_text(encoding='utf-8'))
        if replay.get('replay') is not True or first_state!=after:raise ValueError('Replay changed persisted logical state')
        shutil.copyfile(root/state,out/'incremental.sqlite');record['incremental']['sqlite_sha256']=digest(out/'incremental.sqlite')
        record['incremental']['replay_verified']=True
        if include_tests:
            test_log=py('pytest','-m','pytest','-ra',timeout=7200)
            counts=test_counts(test_log)
            if not counts['passed'] or counts['failed'] or counts['errors'] or (tier=='runtime' and counts['skipped']):raise ValueError('Insufficient test coverage for tier')
            record['pytest']=counts
        else:
            record['tests_omitted_by_request']=True
        if tier=='runtime':
            if not include_tests:raise ValueError('Runtime tier cannot omit tests')
            lab=out/'physical'
            py('snapshot-lab','-m',LABS[pid],'--destination',str(lab),timeout=1800)
            report=json.loads((lab/'validation.json').read_text(encoding='utf-8'))
            if report.get('logical_replay_matches') is not True or report.get('cloud_runtime_certified') is not False:
                raise ValueError('Invalid physical lab report')
            if pid=='aws-glue':
                if report.get('local_parquet_data_checks_passed') is not True:raise ValueError('Parquet checks not observed')
                from scripts.evidence.validator import validate_pair
                actual=validate_pair(lab/'first',lab/'replay',root/'data/samples/customers.csv',root/'data/samples/claude-certification/orders.csv')
                summaries=[actual['summary']]
            else:
                if report.get('local_delta_data_checks_passed') is not True or len(report.get('runs',[]))!=2:raise ValueError('Delta checks not observed')
                summaries=[r['summary'] for r in report['runs']]
            fixture=json.loads((root/EXPECTED.relative_to(ROOT)).read_text(encoding='utf-8'))
            for s in summaries:verify_summary(s,fixture)
            record['physical']={'summary':summaries[0],'artifacts_sha256':inventory(lab),'scope':'local Spark only'}
            if pid=='azure-databricks':
                py('incremental-delta-lab','-m','scripts.run_incremental_delta','--destination',str(out/'incremental-delta'),timeout=1800)
                record['incremental_delta_sha256']=inventory(out/'incremental-delta')
            # Execute the bundled notebook, not just its JSON schema.
            py('notebook','-m','scripts.execute_notebook','--kernel','python3','--output',str(out/'executed.ipynb'),timeout=1800)
            record['notebook_sha256']=digest(out/'executed.ipynb')
            for i,folder in enumerate(TERRAFORM[pid]):
                step(f'terraform-{i}-init',['terraform',f'-chdir={folder}','init','-backend=false','-input=false'],timeout=600)
                step(f'terraform-{i}-validate',['terraform',f'-chdir={folder}','validate','-no-color'],timeout=120)
            record['terraform_scope']='init/validate only; no plan/apply' if TERRAFORM[pid] else 'not applicable; Fabric managed platform'
        # Runtime-generated lockfiles must not be confused with original sources; log/check changes.
        current=tracked_sources(root)
        unexpected={k for k in set(current)|set(record['source_sha256']) if current.get(k)!=record['source_sha256'].get(k) and not k.endswith('/.terraform.lock.hcl')}
        if unexpected:raise ValueError('Source changed during verification: '+', '.join(sorted(unexpected)[:10]))
        record['status']='passed' if include_tests else 'partial'
        if include_tests and tier=='local':record['scope_note']='Local structural/SQLite verification; runtime skips do not count as certification.'
    except (ValueError,OSError,RuntimeError,KeyError,TypeError,ImportError,subprocess.CalledProcessError) as exc:
        record['error']=str(exc)
    record['finished_utc']=datetime.now(timezone.utc).isoformat()
    write_json(out/'release-report.json',record)
    return record


def compare(reports):
    if set(reports)!=set(LABS):raise ValueError('All four distinct profiles required')
    if any(v.get('status')!='passed' or v.get('profile')!=p or v.get('version')!=VERSION for p,v in reports.items()):raise ValueError('Incomplete or failed profile verification')
    tiers={v['tier'] for v in reports.values()}
    if len(tiers)!=1:raise ValueError('Mixed evidence tiers')
    if len({v['common_transform_sha256'] for v in reports.values()})!=1:raise ValueError('Shared business code differs')
    if len({v['incremental']['state_hash'] for v in reports.values()})!=1 or any(v['incremental'].get('replay_verified') is not True for v in reports.values()):raise ValueError('Incremental logical parity failed')
    if tiers=={'runtime'}:
        if any('physical' not in v for v in reports.values()):raise ValueError('Missing physical lab')
        if len({json.dumps(v['physical']['summary'],sort_keys=True) for v in reports.values()})!=1:raise ValueError('Snapshot parity failed')
    return {'version':VERSION,'tier':tiers.pop(),'local_parity_passed':True,'cloud_certified':False,
            'assistant_execution_verified':False,'enterprise_release_authorized':False,
            'profiles':{p:{'status':v['status'],'incremental':v['incremental'],'common_transform_sha256':v['common_transform_sha256']} for p,v in reports.items()}}



def audit_selected(root, proof):
    """Re-read saved SQLite and verify actual build/log bytes. Not signed attestation."""
    from scripts.inspect_incremental import inspect
    proof=Path(proof)
    if proof.is_symlink() or not proof.is_dir():raise ValueError('Invalid proof directory')
    report_path=proof/'release-report.json'
    if report_path.is_symlink() or not report_path.is_file():raise ValueError('Missing or linked release receipt')
    r=json.loads(report_path.read_text(encoding='utf-8'))
    pid=r['profile']
    if pid not in LABS or r['version']!=VERSION or r['status']!='passed' or r['tier'] not in ('local','runtime'):
        raise ValueError('Release report does not represent a completed tier')
    required={'profile','policy','metadata','build-first','build-replay','batch-1','batch-2','batch-3','inspect-first','batch-replay','inspect-replay','pytest'}
    if r['tier']=='runtime':
        required|={'snapshot-lab','notebook'}|{f'terraform-{i}-{step}' for i,_ in enumerate(TERRAFORM[pid]) for step in ('init','validate')}
        if pid=='azure-databricks':required.add('incremental-delta-lab')
    entries=r['checks']
    if len(entries)!=len(required) or {e['name'] for e in entries}!=required:raise ValueError('Missing or duplicated process receipts')
    for e in entries:
        if e['log']!=e['name']+'.log' or e['exit_code']!=0:raise ValueError('Invalid process receipt')
        p=proof/e['log']
        if p.is_symlink() or not p.is_file():raise ValueError(f'Process log missing or linked: {pid}/{e["log"]}')
        actual_hash=digest(p)
        if actual_hash!=e['log_sha256']:raise ValueError(f'Process log hash mismatch: {pid}/{e["log"]}; expected {e["log_sha256"]}, observed {actual_hash}')
    if not r['pytest']['passed'] or r['pytest']['failed'] or r['pytest']['errors'] or (r['tier']=='runtime' and r['pytest']['skipped']):raise ValueError('Invalid test result')
    if test_counts(proof/'pytest.log')!=r['pytest']:raise ValueError('Test receipt differs from actual log summary')
    if inventory(proof/'build')!=r['build_sha256']:raise ValueError('Build artifact hash mismatch')
    db=proof/'incremental.sqlite'
    if db.is_symlink() or digest(db)!=r['incremental']['sqlite_sha256']:raise ValueError('SQLite artifact hash mismatch')
    expected=json.loads((root/EXPECTED_INCREMENTAL).read_text(encoding='utf-8'))
    observed=inspect(db,True)
    actual=check_incremental(observed,expected)
    before=json.loads((proof/'inspect-first.log').read_text(encoding='utf-8'))
    after=json.loads((proof/'inspect-replay.log').read_text(encoding='utf-8'))
    replay=json.loads((proof/'batch-replay.log').read_text(encoding='utf-8'))
    if before!=observed or after!=observed or replay.get('replay') is not True or replay.get('state_hash')!=observed['state_hash'] or replay.get('watermark')!=observed['watermark']:
        raise ValueError('Replay or inspection receipts disagree with persisted data')
    if any(r['incremental'].get(k)!=v for k,v in actual.items()) or r['incremental'].get('replay_verified') is not True:raise ValueError('Persisted state disagrees with receipt')
    if r['common_transform_sha256']!=digest(root/CORE):raise ValueError('Shared business code differs from audited release')
    if r['tier']=='runtime':
        if pid=='azure-databricks' and inventory(proof/'incremental-delta')!=r['incremental_delta_sha256']:raise ValueError('Incremental Delta artifact hash mismatch')
        if inventory(proof/'physical')!=r['physical']['artifacts_sha256'] or digest(proof/'executed.ipynb')!=r['notebook_sha256']:raise ValueError('Physical artifact hash mismatch')
    return r


def audit_matrix(root,proof,*,require_report=False):
    proof=Path(proof)
    reports={pid:audit_selected(root,proof/pid) for pid in LABS}
    for pid,report in reports.items():
        baseline=expected_sources(root,pid)
        captured=report.get('source_sha256',{})
        if captured!=baseline:
            changed=sorted(k for k in set(baseline)|set(captured) if baseline.get(k)!=captured.get(k))
            raise ValueError(f'Selected source binding mismatch: {pid}: '+', '.join(changed[:5]))
    result=compare(reports)|{'artifact_integrity_rechecked':True,'selected_source_binding_rechecked':True,'physical_delta_reexecution_performed':False,'attestation_signed':False}
    summary_path=proof/'matrix-report.json'
    if require_report:
        if summary_path.is_symlink() or not summary_path.is_file() or json.loads(summary_path.read_text(encoding='utf-8'))!=result:
            raise ValueError('Matrix summary differs from independently audited reports')
    return result


def matrix(root,out,tier):
    from scripts.init_project import initialize
    reports={}
    for (cloud,platform),pid in registry.SELECTIONS.items():
        project=out/('project-'+pid);proof=out/pid;proof.mkdir()
        initialize(root,'enterprise-'+platform,cloud,platform,project,delivery_mode='enterprise')
        reports[pid]=selected(project,proof,tier)
    try: result=audit_matrix(root,out)
    except (ValueError,KeyError,TypeError) as exc:
        result={'version':VERSION,'tier':tier,'local_parity_passed':False,'error':str(exc),'cloud_certified':False,
                'assistant_execution_verified':False,'enterprise_release_authorized':False,
                'profiles':{p:{'status':v['status'],'error':v.get('error')} for p,v in reports.items()}}
    write_json(out/'matrix-report.json',result)
    return result


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('scope',choices=['selected','matrix','audit']);p.add_argument('--tier',choices=['local','runtime'],default='local');p.add_argument('--destination',required=True);a=p.parse_args(argv)
    try:
        kind=registry.config(ROOT)['workspace']
        if a.scope=='audit':
            if kind!='factory':raise ValueError('Audit is factory-only')
            print(json.dumps(audit_matrix(ROOT,Path(a.destination).resolve(),require_report=True),indent=2));return 0
        if (a.scope=='matrix')!=(kind=='factory'):raise ValueError('Matrix is factory-only; selected is project-only')
        out=new_dir(ROOT,a.destination)
        result=matrix(ROOT,out,a.tier) if a.scope=='matrix' else selected(ROOT,out,a.tier)
        print(json.dumps(result,indent=2));return 0 if result.get('local_parity_passed') is True or result.get('status')=='passed' else 2
    except (ValueError,OSError,RuntimeError,KeyError,TypeError) as exc:p.exit(2,f'Release check blocked: {exc}\n')

if __name__=='__main__':raise SystemExit(main())
