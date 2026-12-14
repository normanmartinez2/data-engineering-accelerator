"""Human-operated local AWS synthetic certification runner; no cloud operations."""
import argparse
from datetime import datetime, timezone
import importlib.metadata
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import uuid
from scripts.evidence.integrity import digest, inventory, snapshot
from scripts.evidence.validator import validate_pair

ROOT = Path(__file__).resolve().parents[1]
MODULE = 'scripts.run_customer_orders'
SOURCE = ('data/samples/customers.csv', 'data/samples/claude-certification/orders.csv')
FIXTURE = 'docs/agentic/examples/claude-certification/expected.json'
ATTEMPTS = ('first', 'replay')


def now():
    return datetime.now(timezone.utc).isoformat()


def child_env(root):
    # Minimal inherited environment, not a sandbox: local account may still have credentials.
    allowed = {'PATH','SYSTEMROOT','WINDIR','COMSPEC','PATHEXT','TEMP','TMP','TMPDIR','USERPROFILE',
               'HOME','HOMEDRIVE','HOMEPATH','LOCALAPPDATA','APPDATA','JAVA_HOME','LANG','LC_ALL',
               'SYSTEMDRIVE','NUMBER_OF_PROCESSORS','PROCESSOR_ARCHITECTURE','USERNAME','USER','LOGNAME'}
    result = {k:v for k,v in os.environ.items() if k.upper() in allowed}
    result.update(PYTHONPATH=os.pathsep.join([str(root/'src'),str(root)]), PYSPARK_PYTHON=sys.executable,
                  PYSPARK_DRIVER_PYTHON=sys.executable, SPARK_LOCAL_IP='127.0.0.1', REQUIRE_SPARK='1',
                  PYTHONUTF8='1', PYTHONNOUSERSITE='1')
    return result


def runtime():
    if sys.version_info[:2] != (3,11):
        raise ValueError('Certification requires Python 3.11')
    java = str(Path(os.environ['JAVA_HOME'])/'bin'/('java.exe' if os.name=='nt' else 'java')) if os.environ.get('JAVA_HOME') else shutil.which('java')
    if not java or not Path(java).is_file():
        raise ValueError('Java 17 is required on PATH')
    result = subprocess.run([java,'-version'],capture_output=True,text=True,check=True,timeout=20)
    version = result.stderr + result.stdout
    import re
    if not re.search(r'version\s+"17(?:[.\s"]|$)', version):
        raise ValueError('Certification requires Java 17 on PATH')
    versions = {k:importlib.metadata.version(k) for k in ('pyspark','pyarrow','nbformat')}
    if versions['pyspark'] != '3.5.4':
        raise ValueError('Certification requires PySpark 3.5.4')
    return {'python':sys.version,'java':version.strip(),**versions}


def run_attempt(root, run_dir, name, timeout):
    output = run_dir/name
    log = run_dir/(name+'.log')
    # No shell and no arbitrary module/command provided by the caller.
    command = [sys.executable,'-m',MODULE,'--customers',str(root/SOURCE[0]),'--orders',str(root/SOURCE[1]),'--output',str(output)]
    started = now()
    with log.open('xb') as f:
        try:
            p = subprocess.run(command,cwd=root,env=child_env(root),stdout=f,stderr=subprocess.STDOUT,timeout=timeout)
            code = p.returncode
        except subprocess.TimeoutExpired:
            f.write(b'\nRunner timeout\n'); code = 124
    return {'name':name,'argv':command,'started_at':started,'ended_at':now(),'exit_code':code,
            'log_sha256':digest(log),'output_sha256':inventory(output) if output.is_dir() else {}}


def verify_receipts(root, run_dir, receipt):
    if not isinstance(receipt,dict) or receipt.get('schema_version')!=1 or not receipt.get('run_id') or receipt.get('module')!=MODULE:
        raise ValueError('Unsupported execution receipt')
    if receipt.get('source_snapshot') != snapshot(root):
        raise ValueError('Source commit or tracked file bytes differ from recorded run')
    if not all(rel in receipt['source_snapshot']['tracked_files_sha256'] for rel in (*SOURCE,FIXTURE,'scripts/run_customer_orders.py')):
        raise ValueError('Certification sources and candidate must be tracked')
    attempts = receipt.get('attempts',[])
    if not isinstance(attempts,list) or not all(isinstance(a,dict) for a in attempts) or [a.get('name') for a in attempts] != list(ATTEMPTS):
        raise ValueError('Both independent execution attempts are required')
    versions=receipt.get('runtime',{})
    if not isinstance(versions,dict) or set(versions)!={'python','java','pyspark','pyarrow','nbformat'} or not all(isinstance(v,str) and v for v in versions.values()) or not versions['python'].startswith('3.11.') or versions['pyspark']!='3.5.4':
        raise ValueError('Missing or incompatible recorded runtime metadata')
    uuid.UUID(receipt['run_id'])
    def moment(v):
        t=datetime.fromisoformat(v)
        if t.tzinfo is None: raise ValueError('Receipt timestamp must include timezone')
        return t
    previous=moment(receipt['started_at'])
    end=moment(receipt['ended_at'])
    for attempt in attempts:
        name = attempt['name']; log = run_dir/(name+'.log')
        started,finished=moment(attempt['started_at']),moment(attempt['ended_at'])
        if not previous<=started<=finished<=end: raise ValueError('Inconsistent attempt timestamps')
        previous=finished
        argv=attempt.get('argv')
        if not isinstance(argv,list) or not argv or not isinstance(argv[0],str) or argv[1:]!=['-m',MODULE,'--customers',str(root/SOURCE[0]),'--orders',str(root/SOURCE[1]),'--output',str(run_dir/name)]:
            raise ValueError('Recorded command differs from certification contract')
        if type(attempt.get('exit_code')) is not int or attempt['exit_code'] != 0:
            raise ValueError(f'Pipeline attempt did not exit successfully: {name}')
        if not log.is_file() or log.is_symlink() or not log.stat().st_size or digest(log)!=attempt.get('log_sha256'):
            raise ValueError(f'Missing, empty or modified execution log: {name}')
        recorded = attempt.get('output_sha256')
        if not recorded or inventory(run_dir/name)!=recorded:
            raise ValueError(f'Physical artifact inventory mismatch: {name}')
    return {'run_id':receipt['run_id'],'source_commit':receipt['source_snapshot']['commit'],
            'artifact_integrity_checks_passed':True,'recorded_exit_codes_zero':True,
            **validate_pair(run_dir/'first',run_dir/'replay',root/SOURCE[0],root/SOURCE[1],root/FIXTURE),
            'receipt_authenticity_attested':False}


def verify(root, run_dir):
    run_dir=Path(run_dir)
    if run_dir.is_symlink() or not run_dir.is_dir():
        raise ValueError('Missing or linked run directory')
    receipt_path=run_dir/'execution.json'
    if receipt_path.is_symlink(): raise ValueError('Linked receipt is not accepted')
    return verify_receipts(Path(root).resolve(),run_dir.resolve(),json.loads(receipt_path.read_text(encoding='utf-8')))


def run(root, destination, timeout):
    root=Path(root).resolve()
    from scripts.profile_registry import config
    if config(root).get('profile')!='aws-glue':
        raise ValueError('Run the certification only inside a generated AWS Glue project')
    if not (root/'scripts/run_customer_orders.py').is_file():
        raise ValueError('Candidate not implemented; complete approved G4 in Claude Code first')
    dest=Path(destination).expanduser().absolute()
    if dest.exists() or dest.is_symlink() or dest.resolve().is_relative_to(root) or not dest.parent.is_dir():
        raise ValueError('Choose a new independent output directory outside the repository')
    versions=runtime()
    before=snapshot(root)
    if not all(rel in before['tracked_files_sha256'] for rel in (*SOURCE,FIXTURE,'scripts/run_customer_orders.py')):
        raise ValueError('Certification sources and candidate must be tracked')
    dest=dest.resolve()
    dest.mkdir(exist_ok=False)
    receipt={'schema_version':1,'run_id':str(uuid.uuid4()),'module':MODULE,'source_snapshot':before,
             'runtime':versions,'attempts':[],'started_at':now(),'ended_at':None}
    try:
        for name in ATTEMPTS:
            attempt=run_attempt(root,dest,name,timeout)
            receipt['attempts'].append(attempt)
            if attempt['exit_code']!=0: break
    finally:
        receipt['ended_at']=now()
        with (dest/'execution.json').open('x',encoding='utf-8') as f: json.dump(receipt,f,indent=2)
    result=verify(root,dest)
    with (dest/'validation.json').open('x',encoding='utf-8') as f: json.dump(result,f,indent=2)
    return result


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__); sub=p.add_subparsers(dest='action',required=True)
    a=sub.add_parser('run');a.add_argument('--destination',type=Path,required=True);a.add_argument('--timeout',type=int,default=300)
    b=sub.add_parser('verify');b.add_argument('--run-dir',type=Path,required=True)
    args=p.parse_args(argv)
    try:
        if args.action=='run':
            if not 1<=args.timeout<=1800: raise ValueError('Timeout must be between 1 and 1800 seconds per attempt')
            result=run(ROOT,args.destination,args.timeout)
        else: result=verify(ROOT,args.run_dir)
        print(json.dumps(result,indent=2)); return 0
    except (ValueError,OSError,KeyError,TypeError,subprocess.SubprocessError,importlib.metadata.PackageNotFoundError) as e:
        p.exit(2,f'Execution evidence rejected: {e}\n')
if __name__=='__main__': raise SystemExit(main())
