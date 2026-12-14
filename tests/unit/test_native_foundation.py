import json,shutil,subprocess,sys
from pathlib import Path
import pytest
from scripts import profile_registry as registry, security_policy, capabilities
from scripts.agent_guard import decision
from scripts.claude_preflight import smoke
from scripts.certification_evidence import verify_summary, compare_runs,EXPECTED
ROOT=Path(__file__).resolve().parents[2]


def test_policy_deterministic_and_hook_subprocess():
    assert security_policy.check(ROOT)
    assert smoke(sys.executable,ROOT)==4
    assert smoke(shutil.which('python'),ROOT)==4
    hooks=security_policy.render(security_policy.load(ROOT))['hooks']['PreToolUse']
    assert 'mcp__.*' in hooks[0]['matcher']
    assert hooks[0]['hooks'][0]['onFailure']=='block'


def test_mcp_default_denial_exact_review():
    payload={'tool_name':'mcp__vendor__list_items','tool_input':{}}
    assert decision(payload)
    policy=security_policy.load(ROOT);policy['mcp_allowed_read_tools']=['mcp__vendor__list_items']
    assert not decision(payload,policy=policy)
    assert decision({'tool_name':'mcp__vendor__delete_items','tool_input':{}},policy=policy)


def test_bad_policy_is_blocked(tmp_path):
    (tmp_path/'config').mkdir();(tmp_path/'config/security-policy.json').write_text('{}')
    with pytest.raises(ValueError):security_policy.load(tmp_path)


def test_native_skill_paths_and_scope():
    assert (ROOT/'CLAUDE.md').is_file()
    assert not (ROOT/'AGENTS.md').exists()
    assert not (ROOT/'.codex').exists() and not (ROOT/'.agents').exists()
    from scripts.workspace import extensions
    local=extensions(ROOT)
    assert len(list((ROOT/'.claude/agents').glob('*.md')))==12+len(local['agents'])
    official=set(local['skills'])
    if registry.config(ROOT)['workspace']=='project' and registry.active(ROOT)['id']=='azure-databricks':
        from scripts.external_skill_integrity import verify_installed
        official|=verify_installed(ROOT)
    for p in (ROOT/'.claude/skills').glob('*/SKILL.md'):
        if p.parent.name in official: continue
        assert (p.parent/'references/full-procedure.md').is_file()
    for pack in (ROOT/'profiles').glob('*/assets'):
        assert not (pack/'.agents').exists() and not (pack/'.codex').exists()


@pytest.mark.parametrize('pid',registry.available_ids(ROOT))
def test_capability_catalog(pid):
    d=capabilities.describe(ROOT,pid); assert set(d)==set(capabilities.CAPABILITIES)
    result=capabilities.assess(ROOT,pid,{'batch_ingestion':'required','cdc':'required','streaming_ingestion':'optional'})
    assert not result['reference_coverage'] and not result['deployment_authorized']
    assert any(r['capability']=='cdc' for r in result['required_gaps'])
    result=capabilities.assess(ROOT,pid,{'batch_ingestion':'required'})
    assert result['reference_coverage'] is True  # concrete batch reference assets exist in all profiles
    if pid=='azure-native':
        assert not capabilities.assess(ROOT,pid,{'catalog':'required','delta_merge':'required'})['reference_coverage']
    assert not result['runtime_certified']
    assert not capabilities.assess(ROOT,pid,{})['reference_coverage']
    with pytest.raises(registry.ProfileError):capabilities.assess(ROOT,pid,{'unknown':'required'})
    with pytest.raises(registry.ProfileError):capabilities.assess(ROOT,pid,{'cdc':'implemented'})


def test_certification_fixture_and_summary_negative():
    import csv
    from decimal import Decimal
    expected=json.loads(EXPECTED.read_text())
    rows=list(csv.DictReader((ROOT/'data/samples/claude-certification/orders.csv').open()))
    assert len(rows)==expected['input_count']
    # Fixture consistency independent of the not-yet-built implementation.
    selected={r['order_id']:r for r in rows if r['order_id'] in expected['silver_order_ids']}
    assert sum(Decimal(r['amount']) for r in selected.values())==Decimal('40.00')
    assert sum(expected['rejects'].values())==expected['quarantine_count']
    assert not verify_summary(expected,expected)['spark_execution_verified']
    bad=json.loads(json.dumps(expected));bad['gold'][0]['revenue_eur']='20.01'
    with pytest.raises(ValueError):verify_summary(bad,expected)


def test_compare_actual_observations_only():
    a={'task_id':'T','model':'example','settings_id':'x','input_sha256':'test','metric_source':'test fixture','evidence_ref':'synthetic','input_tokens':100,'output_tokens':None}
    b={**a,'input_tokens':80}
    result=compare_runs(a,b)
    assert result['metrics']['input_tokens']['delta']==-20 and result['metrics']['output_tokens'] is None
    with pytest.raises(ValueError):compare_runs(a,{**b,'model':'different'})
    with pytest.raises(ValueError):compare_runs(a,{**b,'input_tokens':-1})
