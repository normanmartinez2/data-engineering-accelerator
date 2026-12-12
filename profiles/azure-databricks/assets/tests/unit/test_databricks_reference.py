from pathlib import Path
import base64,csv,hashlib,io,json,os,subprocess,sys
from zipfile import ZipFile
import pytest
from scripts import profile_registry as registry
from scripts.platforms.databricks_reference import WHEEL,build,validate_metadata
from platform_runtime.databricks_job import table,landing,validate_catalog
ROOT=Path(__file__).resolve().parents[2]


def test_catalog_guard_and_metadata():
    assert table('dea_retail_dev','gold_revenue')=='dea_retail_dev.gold.gold_revenue'
    assert landing('dea_retail_uat')=='/Volumes/dea_retail_uat/landing/input'
    for bad in ['main','dea_retail_prod','dea_retail_dev;DROP','dea_retail_dev/path']:
        with pytest.raises(ValueError): validate_catalog(bad)
    validate_metadata(ROOT)


def test_wheel_contents_and_record():
    build(ROOT)
    path=ROOT/'dist'/WHEEL
    with ZipFile(path) as z:
        assert z.testzip() is None
        assert 'platform_runtime/order_transformations.py' in z.namelist()
        assert not any(n.startswith('scripts/evidence') for n in z.namelist())
        metadata=[n for n in z.namelist() if n.endswith('/entry_points.txt')][0]
        assert b'platform_runtime.databricks_job:main' in z.read(metadata)
        record=[n for n in z.namelist() if n.endswith('/RECORD')][0]
        rows=list(csv.reader(io.StringIO(z.read(record).decode())))
        assert {r[0] for r in rows}==set(z.namelist())
        for name,digest,size in rows:
            if name==record: assert digest==size=='';continue
            raw=z.read(name)
            assert digest=='sha256='+base64.urlsafe_b64encode(hashlib.sha256(raw).digest()).rstrip(b'=').decode()
            assert int(size)==len(raw)
    first=path.read_bytes();build(ROOT);assert path.read_bytes()==first


def test_delta_roundtrip(tmp_path):
    try:
        from delta import configure_spark_with_delta_pip
        from pyspark.sql import SparkSession,types as T,functions as F
    except ImportError:
        if os.environ.get('REQUIRE_DELTA')=='1': pytest.fail('Delta/PySpark required for reference run')
        pytest.skip('Delta/PySpark not installed')
    dest=tmp_path/'delta-lab'
    result=subprocess.run([sys.executable,'-m','scripts.run_databricks_local','--destination',str(dest)],cwd=ROOT,capture_output=True,text=True,timeout=900)
    assert result.returncode==0,result.stdout+result.stderr
    report=json.loads((dest/'validation.json').read_text())
    assert report['local_delta_data_checks_passed'] and report['logical_replay_matches']
    assert len(report['runs'])==2 and all(r['summary']['silver_count']==3 for r in report['runs'])
    assert not report['cloud_runtime_certified']
