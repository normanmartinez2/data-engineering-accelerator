import importlib.util,os,subprocess,sys,json
from pathlib import Path
import pytest
ROOT=Path(__file__).resolve().parents[2]

def test_aws_parity_physical(tmp_path):
    if not all(importlib.util.find_spec(m) for m in ('pyspark','pyarrow')):
        if os.getenv('REQUIRE_SPARK')=='1':pytest.fail('Spark and PyArrow required for parity')
        pytest.skip('Spark/PyArrow unavailable')
    dest=tmp_path/'physical'
    p=subprocess.run([sys.executable,'-m','scripts.run_aws_reference','--destination',str(dest)],cwd=ROOT,
                     env={**os.environ,'PYTHONPATH':os.pathsep.join((str(ROOT/'src'),str(ROOT)))},capture_output=True,text=True,timeout=900)
    assert p.returncode==0,p.stdout+p.stderr
    d=json.loads((dest/'validation.json').read_text());assert d['local_parquet_data_checks_passed'] and d['logical_replay_matches'] and not d['cloud_runtime_certified']
