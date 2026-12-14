import json,shutil
from pathlib import Path
import pytest
from scripts import profile_registry as registry
from scripts.context_plan import plan
ROOT=Path(__file__).resolve().parents[2]

@pytest.fixture(scope='module')
def project(tmp_path_factory):
    if registry.config(ROOT)['workspace']=='project':
        dest=tmp_path_factory.mktemp('context')/'project';shutil.copytree(ROOT,dest,ignore=shutil.ignore_patterns('.venv','.git','__pycache__','.pytest_cache','dist','logs'))
    else:
        from scripts.init_project import initialize
        dest=tmp_path_factory.mktemp('context')/'project';initialize(ROOT,'context-demo','azure','fabric',dest)
    source=dest/'docs/agentic/examples/synthetic-uc001'
    for p in source.glob('*.yaml'): shutil.copyfile(p,dest/'docs/project'/p.name)
    return dest


def test_minimal_context(project):
    result=plan(project,'G4',['create-pyspark-transformation'],'data-engineer','US-001')
    assert result['selected_story']['id']=='US-001'
    assert result['selected_story']['status']=='draft'
    assert 'BR-001' in result['selected_story']['references']['rule_refs']
    assert '.claude/skills/create-pyspark-transformation/SKILL.md' in result['task_paths']
    assert not any('history' in p or 'full-procedure' in p for p in result['bootstrap']+result['task_paths']+result['technology'])
    assert not result['missing_paths']
    assert 'discovery-assessment' not in result['candidate_skills']
    assert 'source_id' not in json.dumps(result)


@pytest.mark.parametrize('gate,skills,role,story',[('G0',['create-glue-job'],None,None),('G4',['../bad'],None,None),('G4',[],'business-analyst',None),('G4',[],None,'US-999'),('G0',[],None,'US-001'),('G4',['create-pyspark-transformation','create-pyspark-transformation'],None,None)])
def test_invalid_context_requests(project,gate,skills,role,story):
    with pytest.raises(registry.ProfileError): plan(project,gate,skills,role,story)


def test_history_exclusion(project):
    if registry.config(ROOT)['workspace']=='factory': assert not (project/'docs/agentic/history').exists()
    assert (project/'docs/agentic/end-to-end-delivery-guide.md').is_file()
    assert not (project/'docs/agentic/end-to-end-delivery-guide-v0.5.md').exists()
