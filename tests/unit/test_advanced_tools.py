from pathlib import Path
import json
from zipfile import ZipFile
import pytest
from datalake.profiling import profile_file, profile_rows, numeric_summary
from datalake.transformation_validation import reconcile_snapshot, compare_schema
from datalake.benchmark import benchmark
from scripts.build_sql_bundle import build, render
from scripts.build_notebooks import notebook

ROOT = Path(__file__).resolve().parents[2]


def test_profile_customer_fixture_no_raw_values():
    p = profile_file(ROOT/'data/samples/customers.csv',keys=['customer_id'])
    assert p['sample_rows']==6
    assert p['key']['duplicate_excess']==1 and p['key']['missing_rows']==1
    assert p['columns']['email']['possible_sensitive_name']
    assert 'alice.new@example.com' not in json.dumps(p)


def test_profile_bounded_generator():
    seen=[]
    def rows():
        for i in range(20):
            seen.append(i)
            yield {'a':i}
    p=profile_rows(rows(),limit=3)
    assert p['sample_rows']==3 and p['truncated'] and len(seen)==4


def test_profile_missing_duplicate_and_types():
    p=profile_rows([{'id':'A','v':None},{'id':'A','v':'  '},{'id':'B','v':'3'},{'id':'B','v':'3'}],keys=['id'],expected={'v':'numeric','other':'string'},validators={'v':lambda v: int(v)>3})
    assert p['duplicate_rows']==1
    assert p['key']['duplicate_excess']==2
    assert p['columns']['v']['missing_pct']==50
    assert p['columns']['v']['invalid_nonmissing']==2
    assert p['missing_expected_columns']==['other']


@pytest.mark.parametrize('suffix,content', [('.json','[{"id": "a"},{"id": "b"}]'),('.jsonl','{"id":"a"}\n{"id":"b"}\n'),('.csv','id\na\nb\n')])
def test_profile_supported_formats(tmp_path,suffix,content):
    p=tmp_path/f'sample{suffix}'; p.write_text(content)
    assert profile_file(p,keys=['id'])['sample_rows']==2


@pytest.mark.parametrize('content',['a,a\nx,y\n','a,b\nx\n','a\nx,y\n'])
def test_bad_csv(tmp_path,content):
    p=tmp_path/'sample.csv'; p.write_text(content)
    with pytest.raises(ValueError): profile_file(p)


@pytest.mark.parametrize('limit',[0,100001])
def test_invalid_limit(limit):
    with pytest.raises(ValueError): profile_rows([],limit=limit)


def test_numeric_summary_explicit_authorization():
    with pytest.raises(PermissionError): numeric_summary([1,2,3])
    assert numeric_summary([1,2,3],authorized=True)['mean']==2
    assert numeric_summary([1],authorized=True)['quartiles']==[1,1,1]
    with pytest.raises(ValueError): numeric_summary([float('inf')],authorized=True)


@pytest.mark.parametrize('args,expected', [((6,3,3),True),((6,4,3),False),((0,0,0),True)])
def test_reconciliation_counts(args,expected):
    assert reconcile_snapshot(*args)['passed'] is expected


def test_reconciliation_gold():
    assert reconcile_snapshot(6,3,3,expected_gold={'ES':2,'UY':1},actual_gold={'ES':2,'UY':1})['passed']
    assert not reconcile_snapshot(6,3,3,expected_gold={'ES':2,'UY':1},actual_gold={'ES':1,'UY':2})['passed']
    assert not reconcile_snapshot(6,3,3,actual_gold={'ES':1})['passed']
    with pytest.raises(ValueError): reconcile_snapshot(6,-1,7)


def test_benchmark():
    count=[]
    result=benchmark(lambda: count.append(1),warmups=1,runs=2)
    assert len(count)==3 and result['runs']==2 and result['median_seconds']>=0
    with pytest.raises(ValueError): benchmark(lambda:None,runs=0)


def test_sql_bundle_staleness_and_generation(tmp_path):
    (tmp_path/'src/sql').mkdir(parents=True)
    (tmp_path/'src/datalake').mkdir()
    sql=tmp_path/'src/sql/a.sql'; sql.write_text('SELECT 1')
    assert not build(tmp_path,check=True)
    assert build(tmp_path) and build(tmp_path,check=True)
    assert 'SELECT 1' in render(tmp_path)
    sql.write_text('SELECT 2')
    assert not build(tmp_path,check=True)
    assert build(tmp_path) and build(tmp_path,check=True)



def test_notebook_structure():
    nbformat=pytest.importorskip('nbformat')
    for p in (ROOT/'notebooks').rglob('*.ipynb'):
        doc=nbformat.read(p,as_version=4); nbformat.validate(doc)
        assert all(not c.get('outputs') for c in doc.cells)
        for c in doc.cells:
            if c.cell_type=='code': compile(c.source,str(p),'exec')
    assert notebook()['nbformat']==4
