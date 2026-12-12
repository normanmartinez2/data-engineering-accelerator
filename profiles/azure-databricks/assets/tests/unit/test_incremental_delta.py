import os,subprocess,sys,json
from pathlib import Path
import pytest
ROOT=Path(__file__).resolve().parents[2]

def test_incremental_delta_lab(tmp_path):
    try:
        import delta,pyspark
    except ImportError:
        if os.environ.get('REQUIRE_DELTA')=='1':pytest.fail('Delta runtime mandatory')
        pytest.skip('Delta/PySpark unavailable')
    out=tmp_path/'lab';p=subprocess.run([sys.executable,'-m','scripts.run_incremental_delta','--destination',str(out)],cwd=ROOT,text=True,capture_output=True,timeout=900)
    assert p.returncode==0,p.stderr+p.stdout
    report=json.loads((out/'validation.json').read_text()); assert report['local_delta_verified'] and not report['cloud_certified']
    assert len(report['runs'])==3
    assert all(r['versions']==r['replay_versions'] for r in report['runs'])
    assert report['runs'][1]['versions']['dim_customer']>report['runs'][0]['versions']['dim_customer']
