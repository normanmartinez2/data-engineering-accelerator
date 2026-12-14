"""RC9.2 static registration and event contract, not model or cloud validation."""
import json
from pathlib import Path
import pytest,yaml
from scripts import profile_registry as registry
ROOT=Path(__file__).resolve().parents[2]
SKILLS={'observability-assessment','observability-design','operational-event-modeling','pipeline-instrumentation','monitoring-and-alerting','observability-testing','incident-analysis'}
ROLE='observability-engineer'
BASE='docs/agentic/observability/'

def test_observability_registration_and_least_privilege():
    core=registry.core(ROOT)
    assert SKILLS<=set(core['skills']) and ROLE in core['roles']
    meta=yaml.safe_load((ROOT/f'.claude/agents/{ROLE}.md').read_text(encoding='utf-8').split('---',2)[1])
    assert set(meta['tools'].split(', '))=={'Read','Glob','Grep'} and meta['permissionMode']=='default'
    for name in SKILLS:
        f=ROOT/'.claude/skills'/name/'SKILL.md'
        d=yaml.safe_load(f.read_text(encoding='utf-8').split('---',2)[1]);assert d['name']==name and not d.get('disable-model-invocation',False)
        assert (f.parent/'references/full-procedure.md').is_file()
    for file in ('discovery','requirements','design','planning','implementation','validation'):
        d=yaml.safe_load((ROOT/f'docs/agentic/workflows/{file}.yaml').read_text());assert ROLE in d['agents'] and SKILLS.intersection(d.get('optional_skills',[]))
        assert d['stop_for_human_review'] is True and d['deploy_allowed'] is False
    assert 'not a new structural gate checker' in (ROOT/'docs/agentic/quality-gates.md').read_text(encoding='utf-8')

@pytest.mark.skipif(registry.config(ROOT)['workspace']!='factory',reason='factory export test')
@pytest.mark.parametrize('cloud,platform',list(registry.SELECTIONS))
def test_export_registration(cloud,platform):
    from scripts.init_project import export_plan
    _,files=export_plan(ROOT,'observability-test',cloud,platform)
    assert f'.claude/agents/{ROLE}.md' in files
    assert all(f'.claude/skills/{n}/SKILL.md' in files for n in SKILLS)
    assert BASE+'operational-event.schema.json' in files and 'docs/agentic/observability-guide.md' in files

def test_event_contract_examples_and_negative_cases():
    js=pytest.importorskip('jsonschema',reason='install jsonschema for full event-contract validation')
    schema=json.loads((ROOT/(BASE+'operational-event.schema.json')).read_text());example=json.loads((ROOT/(BASE+'example-event.json')).read_text())
    js.Draft202012Validator.check_schema(schema);v=js.Draft202012Validator(schema,format_checker=js.FormatChecker());v.validate(example)
    for change in ({'event_timestamp':'not-a-date'},{'event_timestamp':'2026-01-01T01:00:00+01:00'},{'metrics':{'records_read':'unknown'}},{'password':'secret'},{'status':'FAILED'},{'job_run_id':None},{'duration_ms':-1},{'attempt':0}):
        assert not v.is_valid(example|change),change
    missing=example.copy();del missing['correlation_id'];assert not v.is_valid(missing)
    assert v.is_valid(example|{'metrics':{'records_read':None}})
