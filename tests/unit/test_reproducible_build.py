from pathlib import Path
from zipfile import ZipFile, ZIP_STORED
import os
import pytest
from scripts.reproducible_build import package, archive_content


def test_platform_metadata_and_line_endings(tmp_path, monkeypatch):
    monkeypatch.delenv('SOURCE_DATE_EPOCH', raising=False)
    a,b=tmp_path/'a.py',tmp_path/'b.py'
    a.write_bytes(b'print(1)\n'); b.write_bytes(b'SELECT 1\n')
    z1,z2=tmp_path/'a.zip',tmp_path/'b.zip'
    package(z1, [(a,'a.py'),(b,'b.sql')])
    a.write_bytes(b'print(1)\r\n'); b.write_bytes(b'SELECT 1\r\n')
    a.chmod(0o755); os.utime(a,(1700000000,1700000000))
    package(z2, [(b,'b.sql'),(a,'a.py')])
    assert z1.read_bytes()==z2.read_bytes()
    with ZipFile(z2) as z:
        assert all(i.compress_type==ZIP_STORED and i.date_time==(1980,1,1,0,0,0) and i.create_system==3 and i.external_attr==0o100644<<16 for i in z.infolist())
    monkeypatch.setenv('SOURCE_DATE_EPOCH','1700000001')
    package(z2, [(b,'b.sql'),(a,'a.py')]); assert z1.read_bytes()!=z2.read_bytes(); assert archive_content(z1)==archive_content(z2)
    a.write_bytes(b'print(2)\n'); package(z2,[(a,'a.py'),(b,'b.sql')]); assert archive_content(z1)!=archive_content(z2)


@pytest.mark.parametrize('bad',['0','invalid','9999999999'])
def test_invalid_timestamp(tmp_path,monkeypatch,bad):
    monkeypatch.setenv('SOURCE_DATE_EPOCH',bad)
    with pytest.raises(ValueError): package(tmp_path/'x.zip',[])


@pytest.mark.parametrize('names',[['../a.py'],['/a.py'],['a.py','A.py'],['a\\b.py']])
def test_unsafe_names(tmp_path,names):
    f=tmp_path/'f'; f.write_bytes(b'x')
    with pytest.raises(ValueError): package(tmp_path/'x.zip',[(f,n) for n in names])
