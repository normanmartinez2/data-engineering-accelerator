from copy import deepcopy
import json
from pathlib import Path
import pytest
from scripts import release_check as r
ROOT=Path(__file__).resolve().parents[2]


def test_fixed_expected_data():
    expected=json.loads((ROOT/r.EXPECTED_INCREMENTAL).read_text())
    observed={'watermark':3,'rows':expected,'state_hash':'a'*64}
    assert r.check_incremental(observed,expected)['revenue_minor']==4250
    corrupted=deepcopy(observed);corrupted['rows']['fact_orders'][0]['customer_id']='C2'
    with pytest.raises(ValueError,match='record-level'):r.check_incremental(corrupted,expected)
    corrupted=deepcopy(observed);corrupted['rows']['dim_customer'][0]['is_current']=True
    with pytest.raises(ValueError):r.check_incremental(corrupted,expected)
    corrupted=deepcopy(observed);corrupted['watermark']=2
    with pytest.raises(ValueError):r.check_incremental(corrupted,expected)


def fake_reports(tier='local'):
    return {p:{'profile':p,'version':r.VERSION,'tier':tier,'status':'passed','common_transform_sha256':'a'*64,
               'incremental':{'state_hash':'b'*64,'replay_verified':True}} for p in r.LABS}


def test_comparison_never_authorizes_cloud():
    reports=fake_reports();result=r.compare(reports)
    assert result['local_parity_passed'] and not result['cloud_certified'] and not result['enterprise_release_authorized']


@pytest.mark.parametrize('bad',['missing','failed','partial','profile','source','state','replay','tier','physical'])
def test_comparison_rejects_incomplete(bad):
    reports=fake_reports('runtime' if bad=='physical' else 'local');a=reports['aws-glue']
    if bad=='missing':del reports['aws-glue']
    if bad=='failed':a['status']='failed'
    if bad=='partial':a['status']='partial'
    if bad=='profile':a['profile']='azure-fabric'
    if bad=='source':a['common_transform_sha256']='bad'
    if bad=='state':a['incremental']['state_hash']='bad'
    if bad=='replay':a['incremental']['replay_verified']=False
    if bad=='tier':a['tier']='runtime'
    with pytest.raises(ValueError):r.compare(reports)


def test_output_protection(tmp_path):
    (tmp_path/'existing').mkdir()
    with pytest.raises(ValueError):r.new_dir(ROOT,tmp_path/'existing')
    with pytest.raises(ValueError):r.new_dir(ROOT,ROOT/'never-create')
    assert not (ROOT/'never-create').exists()


def test_single_shared_source():
    assert (ROOT/r.CORE).is_file()
    text=(ROOT/r.CORE).read_text()
    assert 'scripts.evidence' not in text
    if (ROOT/'profiles/export-manifest.json').is_file():
        m=json.loads((ROOT/'profiles/export-manifest.json').read_text())
        assert r.CORE in m['common'] and all(r.CORE not in v for v in m['packs'].values())
        assert all(not (ROOT/'profiles'/pid/'assets'/r.CORE).exists() for pid in r.LABS)


def test_audit_rechecks_actual_bytes(tmp_path):
    from scripts.incremental.engine import open_state,apply_batch
    from scripts.run_incremental import read_batch
    from scripts import profile_registry as registry
    from scripts.evidence.integrity import digest,inventory
    proof=tmp_path/'proof';proof.mkdir();db=open_state(proof/'incremental.sqlite')
    try:
        manifest=registry._read(ROOT,r.MANIFEST)
        for i in range(1,4):result=apply_batch(db,manifest,read_batch(ROOT/f'data/samples/incremental/batch-{i}.json'))
        replay=apply_batch(db,manifest,read_batch(ROOT/'data/samples/incremental/batch-3.json'))
    finally:db.close()
    record=fake_reports()['aws-glue'];record['common_transform_sha256']=digest(ROOT/r.CORE)
    record['incremental']={'watermark':3,'state_hash':result['state_hash'],'revenue_minor':4250,'orders':3,'replay_verified':replay['replay'],'sqlite_sha256':digest(proof/'incremental.sqlite')}
    (proof/'build').mkdir();(proof/'build/fixture.txt').write_text('test artifact only')
    record['build_sha256']=inventory(proof/'build');record['pytest']={'passed':1,'skipped':0,'failed':0,'errors':0}
    from scripts.inspect_incremental import inspect
    observed=inspect(proof/'incremental.sqlite',True)
    record['checks']=[]
    for name in ('profile','policy','metadata','build-first','build-replay','batch-1','batch-2','batch-3','inspect-first','batch-replay','inspect-replay','pytest'):
        log=proof/(name+'.log')
        if name.startswith('inspect-'):content=json.dumps(observed)
        elif name=='batch-replay':content=json.dumps({'replay':True,'state_hash':observed['state_hash'],'watermark':3})
        elif name=='pytest':content='1 passed in 0.1s'
        else:content='synthetic receipt for unit test'
        log.write_bytes((content+'\r\n').encode('utf-8'))
        record['checks'].append({'name':name,'log':log.name,'exit_code':0,'log_sha256':digest(log)})
    (proof/'release-report.json').write_text(json.dumps(record))
    assert r.audit_selected(ROOT,proof)['profile']=='aws-glue'
    import shutil
    copied=tmp_path/'copied';shutil.copytree(proof,copied)
    assert r.audit_selected(ROOT,copied)['profile']=='aws-glue'
    # Text-mode LF normalization is a modification, not a valid alternative hash.
    (copied/'pytest.log').write_bytes((copied/'pytest.log').read_bytes().replace(b'\r\n',b'\n'))
    with pytest.raises(ValueError,match=r'log hash mismatch: aws-glue/pytest.log'):r.audit_selected(ROOT,copied)
    (proof/'pytest.log').write_text('modified')
    with pytest.raises(ValueError,match='log hash'):r.audit_selected(ROOT,proof)
