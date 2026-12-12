"""Independent verifier regressions; real Parquet tests require the parquet extra."""
import copy
from datetime import datetime, timezone
from decimal import Decimal
import json
from pathlib import Path
import subprocess
import sys
import uuid
import pytest
from scripts.evidence import validator
from scripts.evidence.contracts import CUSTOMER, ORDER, SCHEMAS
from scripts.evidence.oracle import expected_rows, load_csv, summary
from scripts.evidence.integrity import digest, inventory, snapshot
from scripts import validate_execution as runner
from scripts.certification_evidence import EXPECTED, verify_summary

ROOT = Path(__file__).resolve().parents[2]


def reference():
    return expected_rows(load_csv(ROOT/runner.SOURCE[0], CUSTOMER), load_csv(ROOT/runner.SOURCE[1], ORDER))


def test_independent_oracle_matches_fixed_fixture_and_exact_ids():
    expected = reference()
    assert verify_summary(summary(expected), json.loads(EXPECTED.read_text()))['summary_matches']
    assert {r['order_id']: r['amount'] for r in expected['silver_orders']} == {'O001':Decimal('12.50'), 'O002':Decimal('20.00'), 'O003':Decimal('7.50')}
    assert {r['order_id']:r['rejection_reason'] for r in expected['quarantine_orders']} == {
        'O001':'duplicate','O004':'unknown_customer','O005':'invalid_amount','O006':'unknown_customer',
        'O007':'invalid_currency','O008':'invalid_timestamp'}
    assert all(r['updated_at'].tzinfo==timezone.utc for r in expected['silver_orders'])
    assert validator.check_rows(expected,expected)['input_count']==9


@pytest.mark.parametrize('dataset,field,value',[
    ('silver_orders','customer_id','C999'),('silver_orders','amount',Decimal('10.00')),
    ('silver_orders','country','UY'),('quarantine_orders','rejection_reason','unknown_customer'),
    ('quarantine_orders','updated_at','fake'),('gold_revenue','revenue_eur',Decimal('20.01')),
    ('bronze_orders','amount','0.00'),('bronze_customers','email','changed')])
def test_wrong_values_with_same_row_counts_rejected(dataset,field,value):
    expected=reference(); actual=copy.deepcopy(expected)
    # ensure mutation differs even if test data order evolves
    row=next(r for r in actual[dataset] if r[field]!=value); row[field]=value
    with pytest.raises(ValueError,match='Record-level mismatch'):
        validator.check_rows(actual,expected)


def test_duplicate_and_missing_records_rejected():
    expected=reference(); actual=copy.deepcopy(expected)
    actual['silver_orders'][1]=actual['silver_orders'][0]
    with pytest.raises(ValueError): validator.check_rows(actual,expected)
    actual=copy.deepcopy(expected); actual.pop('gold_revenue')
    with pytest.raises(ValueError): validator.check_rows(actual,expected)


def test_ordering_invariant_and_ties_and_invalid_newer():
    customers=load_csv(ROOT/runner.SOURCE[0], CUSTOMER)
    order=dict(order_id='X',customer_id='C001',amount='3.00',currency='EUR',updated_at='2026-01-02T00:00:00Z')
    rows=[order,dict(order,amount='2.00'),dict(order,amount='2.00'),dict(order,amount='2.001',updated_at='2026-01-03T00:00:00Z')]
    a=expected_rows(customers,rows); b=expected_rows(customers,list(reversed(rows)))
    assert a['silver_orders'][0]['amount']==Decimal('2.00')
    assert summary(a)['rejects']=={'duplicate':2,'invalid_amount':1}
    # Bronze input order may differ, compare record multisets.
    validator.check_rows(a,b)


def test_summary_alone_is_not_execution_evidence(tmp_path):
    for key in ('first','replay'):
        d=tmp_path/key;d.mkdir();(d/'summary.json').write_text(EXPECTED.read_text())
    with pytest.raises(ValueError,match='five named dataset'):
        validator.validate_pair(tmp_path/'first',tmp_path/'replay',ROOT/runner.SOURCE[0],ROOT/runner.SOURCE[1])
    with pytest.raises(OSError): runner.verify(ROOT,tmp_path)


def test_real_parquet_and_schema_and_replay(tmp_path):
    pa=pytest.importorskip('pyarrow'); pq=pytest.importorskip('pyarrow.parquet')
    types={'string':pa.string(),'int64':pa.int64(),'decimal18_2':pa.decimal128(18,2),'utc_timestamp':pa.timestamp('us',tz='UTC')}
    rows=reference()
    for attempt in ('first','replay'):
        for name,schema in SCHEMAS.items():
            target=tmp_path/attempt/name;target.mkdir(parents=True)
            table=pa.Table.from_pylist(rows[name],schema=pa.schema([(k,types[v]) for k,v in schema.items()]))
            pq.write_table(table,target/'part-000.parquet')
    args=(tmp_path/'first',tmp_path/'replay',ROOT/runner.SOURCE[0],ROOT/runner.SOURCE[1])
    result=validator.validate_pair(*args)
    assert result['data_checks_passed'] and result['logical_replay_matches'] and not result['spark_engine_attested']
    path=tmp_path/'replay/gold_revenue/part-000.parquet'
    wrong=copy.deepcopy(rows['gold_revenue']); wrong[0]['revenue_eur']=Decimal('20.01')
    pq.write_table(pa.Table.from_pylist(wrong,schema=pa.schema([(k,types[v]) for k,v in SCHEMAS['gold_revenue'].items()])),path)
    with pytest.raises(ValueError,match='Record-level mismatch'):validator.validate_pair(*args)
    wrong[0]['revenue_eur']=20.01; wrong[1]['revenue_eur']=20.00
    pq.write_table(pa.Table.from_pylist(wrong),path)
    with pytest.raises(ValueError,match='Physical schema mismatch'):validator.validate_pair(*args)


def test_receipt_rejects_tampering_and_missing_attempt(tmp_path,monkeypatch):
    run_dir=tmp_path/'receipt';run_dir.mkdir()
    snap={'commit':'a'*40,'tracked_files_sha256':{k:'0'*64 for k in (*runner.SOURCE,runner.FIXTURE,'scripts/run_customer_orders.py')}}
    monkeypatch.setattr(runner,'snapshot',lambda root:snap)
    # Fixture for receipt checks only, not a Spark run. Data checks tested independently.
    monkeypatch.setattr(runner,'validate_pair',lambda *args:{'data_checks_passed':True})
    attempts=[]
    for name in runner.ATTEMPTS:
        log=run_dir/(name+'.log');log.write_text('synthetic receipt test')
        out=run_dir/name;out.mkdir();(out/'test.dat').write_text('fixture')
        attempts.append({'name':name,'exit_code':0,'log_sha256':digest(log),'output_sha256':inventory(out),
                         'argv':[sys.executable,'-m',runner.MODULE,'--customers',str(ROOT/runner.SOURCE[0]),'--orders',str(ROOT/runner.SOURCE[1]),'--output',str(out)],
                         'started_at':'2026-01-01T00:00:00+00:00','ended_at':'2026-01-01T00:00:01+00:00' if name=='replay' else '2026-01-01T00:00:00+00:00'})
    receipt={'schema_version':1,'run_id':str(uuid.uuid4()),'module':runner.MODULE,'source_snapshot':snap,'attempts':attempts, 'runtime':{'python':'3.11.0','java':'17 fixture','pyspark':'3.5.4','pyarrow':'21.0','nbformat':'5.10'}, 'started_at':'2026-01-01T00:00:00+00:00','ended_at':'2026-01-01T00:00:02+00:00'}
    assert runner.verify_receipts(ROOT,run_dir,receipt)['receipt_authenticity_attested'] is False
    bad=copy.deepcopy(receipt);bad['attempts'][1]['exit_code']=1
    with pytest.raises(ValueError,match='exit successfully'):runner.verify_receipts(ROOT,run_dir,bad)
    bad=copy.deepcopy(receipt);bad['attempts'].pop()
    with pytest.raises(ValueError,match='Both independent'):runner.verify_receipts(ROOT,run_dir,bad)
    (run_dir/'first/test.dat').write_text('changed')
    with pytest.raises(ValueError,match='inventory mismatch'):runner.verify_receipts(ROOT,run_dir,receipt)
    (run_dir/'first/test.dat').write_text('fixture');(run_dir/'first.log').write_text('changed')
    with pytest.raises(ValueError,match='modified execution log'):runner.verify_receipts(ROOT,run_dir,receipt)


def test_git_snapshot_detects_dirty_and_records_actual_bytes(tmp_path):
    import shutil
    if not shutil.which('git'):pytest.skip('git unavailable')
    def git(*args):subprocess.run(['git','-C',str(tmp_path),*args],check=True,capture_output=True)
    git('init');git('config','user.name','Synthetic Test');git('config','user.email','test@example.invalid')
    p=tmp_path/'candidate.py';p.write_text('print(1)\n');git('add','candidate.py');git('commit','-m','synthetic')
    assert snapshot(tmp_path)['tracked_files_sha256']['candidate.py']==digest(p)
    p.write_text('print(2)\n')
    with pytest.raises(ValueError,match='clean reviewed'):snapshot(tmp_path)


def test_attempt_records_real_subprocess_and_output(tmp_path):
    # Actual harmless subprocess, expressly NOT PySpark or assistant certification.
    root=tmp_path/'candidate';(root/'scripts').mkdir(parents=True)
    (root/'scripts/run_customer_orders.py').write_text('import argparse\nfrom pathlib import Path\np=argparse.ArgumentParser()\nfor k in ("customers","orders","output"):p.add_argument("--"+k)\na=p.parse_args();d=Path(a.output);d.mkdir();(d/"test.txt").write_text("hello")\nprint("test-only subprocess")\n')
    out=tmp_path/'run';out.mkdir()
    receipt=runner.run_attempt(root,out,'first',30)
    assert receipt['exit_code']==0 and 'test.txt' in receipt['output_sha256']
    assert (out/'first.log').read_text().strip()=='test-only subprocess'


def test_policy_protects_verifier():
    from scripts.agent_guard import decision
    for path in ('scripts/evidence/validator.py','scripts/validate_execution.py','tests/unit/test_execution_evidence.py','data/samples/customers.csv'):
        assert decision({'tool_name':'Edit','tool_input':{'file_path':str(ROOT/path)},'cwd':str(ROOT)})
