from pathlib import Path
from zipfile import ZipFile
ROOT = Path(__file__).resolve().parents[2]

def test_packaging_deterministic(tmp_path,monkeypatch):
    import shutil
    import scripts.build_artifacts as b
    shutil.copytree(ROOT/'src',tmp_path/'src',ignore=shutil.ignore_patterns('__pycache__'))
    shutil.copytree(ROOT/'profiles',tmp_path/'profiles')
    shutil.copytree(ROOT/'config',tmp_path/'config')
    monkeypatch.setattr(b,'ROOT',tmp_path)
    b.main()
    first=(tmp_path/'dist/manifest.json').read_bytes()
    b.main()
    assert (tmp_path/'dist/manifest.json').read_bytes()==first
    with ZipFile(tmp_path/'dist/datalake.zip') as archive:
        names=set(archive.namelist())
        assert {'datalake/sql_executor.py','datalake/sql_bundle.py','datalake/customers.py','datalake/transformations/customer_analytics.py'}<=names
        assert b'gold/customer_counts.sql' in archive.read('datalake/sql_bundle.py')
    sql=tmp_path/'src/sql/gold/customer_counts.sql'; sql.write_text('SELECT 2')
    b.main()
    assert (tmp_path/'dist/manifest.json').read_bytes()!=first
    # Verify import without source tree: generated zip works with pure-Python modules.
    import subprocess,sys
    proc=subprocess.run([sys.executable,'-c','from datalake.sql_bundle import SQL_ASSETS; assert SQL_ASSETS["gold/customer_counts.sql"]=="SELECT 2"; import datalake.sql_executor'],cwd=tmp_path,env={**__import__('os').environ,'PYTHONPATH':str(tmp_path/'dist/datalake.zip')},capture_output=True,text=True)
    assert proc.returncode==0,proc.stderr

