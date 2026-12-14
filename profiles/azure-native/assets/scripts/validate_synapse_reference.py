"""Independent QA: read pinned actual Delta versions from an authorized QA Spark session."""
import argparse,json
from pathlib import Path
import re
from datetime import datetime
from scripts.evidence.contracts import SCHEMAS,CUSTOMER,ORDER,MAX_ROWS
from scripts.evidence.oracle import expected_rows,load_csv,summary
from scripts.evidence.validator import check_rows
from scripts.certification_evidence import EXPECTED,verify_summary
ROOT=Path(__file__).resolve().parents[1]

def validate_tables(spark,account,target):
    from delta.tables import DeltaTable
    from pyspark.sql import functions as F
    # Independent path construction, no candidate imports.
    if target not in ('dev','uat') or not isinstance(account,str) or not re.fullmatch(r'dea[a-z0-9]{3,18}(?:dev|uat)',account) or not account.endswith(target):
        raise ValueError('Dedicated storage account required')
    root=f'abfss://curated@{account}.dfs.core.windows.net/dea_reference'
    spark.conf.set('spark.sql.session.timeZone','UTC')
    expected=expected_rows(load_csv(ROOT/'data/samples/customers.csv',CUSTOMER),load_csv(ROOT/'data/samples/claude-certification/orders.csv',ORDER))
    fixed=json.loads(EXPECTED.read_text(encoding='utf-8')); verify_summary(summary(expected),fixed)
    actual={}; versions={}
    types={'string':'string','decimal18_2':'decimal(18,2)','utc_timestamp':'timestamp','int64':'bigint'}
    for name,contract in SCHEMAS.items():
        path=f'{root}/{name}'
        version=int(DeltaTable.forPath(spark,path).history(1).first()['version']); versions[name]=version
        df=spark.read.format('delta').option('versionAsOf',version).load(path)
        if len(df.schema.fields)!=len(contract) or {x.name:x.dataType.simpleString() for x in df.schema}!={k:types[v] for k,v in contract.items()}:
            raise ValueError(f'Schema mismatch: {name}')
        for k,v in contract.items():
            if v=='utc_timestamp': df=df.withColumn(k,F.date_format(k,"yyyy-MM-dd'T'HH:mm:ss.SSSSSS'Z'"))
        rows=[x.asDict() for x in df.limit(MAX_ROWS+1).collect()]
        if len(rows)>MAX_ROWS: raise ValueError('Synthetic row bound exceeded')
        for row in rows:
            for k,v in contract.items():
                if v=='utc_timestamp' and row[k] is not None: row[k]=datetime.fromisoformat(row[k].replace('Z','+00:00'))
        actual[name]=rows
    observed=check_rows(actual,expected);verify_summary(observed,fixed)
    return {'data_checks_passed':True,'summary':observed,'delta_versions':versions,'storage_account':account,'target':target,'approval_granted':False,'runtime_certified':False}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--account',required=True);p.add_argument('--target',choices=['dev','uat'],required=True);p.add_argument('--output',required=True);a=p.parse_args()
    from pyspark.sql import SparkSession
    result=validate_tables(SparkSession.builder.getOrCreate(),a.account,a.target)
    with open(a.output,'x',encoding='utf-8') as stream: json.dump(result,stream,indent=2)
if __name__=='__main__':main()
