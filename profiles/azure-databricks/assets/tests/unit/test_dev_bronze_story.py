from pathlib import Path
import pytest
from platform_runtime.dev_bronze_story import parameters, read_rows, with_audit, FIELDS
ROOT=Path(__file__).resolve().parents[2]


def test_dev_notebook_and_destination_guards():
    source,target,t=parameters('dea_retail_dev','batch-1','2026-01-01T10:00:00Z','yes')
    assert source=='/Volumes/dea_retail_dev/landing/input/customers.csv'
    assert target=='dea_retail_dev.bronze.rc3_bronze_customers'
    for catalog,batch,ts,confirmed in [('dea_retail_uat','batch-1','2026-01-01T10:00:00Z','yes'),('dea_retail_prod','batch-1','2026-01-01T10:00:00Z','yes'),('dea_retail_dev',"a' OR 1=1",'2026-01-01T10:00:00Z','yes'),('dea_retail_dev','batch-1','2026-01-01T10:00:00','yes'),('dea_retail_dev','batch-1','2026-01-01T10:00:00Z','no')]:
        with pytest.raises(ValueError):parameters(catalog,batch,ts,confirmed)
    f=ROOT/'notebooks/platform/dev_customers_bronze.py'
    compile(f.read_bytes(),str(f),'exec')
    qa=ROOT/'notebooks/platform/dev_customers_bronze_qa.py'
    compile(qa.read_bytes(),str(qa),'exec')
    assert 'from platform_runtime' not in qa.read_text()


def test_physical_bronze_transform_without_cloud(spark):
    source=str(ROOT/'data/samples/customers.csv')
    _,_,t=parameters('dea_retail_dev','batch-1','2026-01-01T10:00:00Z','yes')
    raw=read_rows(spark,source);out=with_audit(raw,source,'batch-1',t)
    assert raw.count()==out.count()==6
    assert out.select(*FIELDS).exceptAll(raw).count()==raw.exceptAll(out.select(*FIELDS)).count()==0
    assert out.select('_batch_id').distinct().first()[0]=='batch-1'
    assert out.filter("email = ' ALICE@EXAMPLE.COM '").count()==1
