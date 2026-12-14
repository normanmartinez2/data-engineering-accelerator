"""Validate skill and agent adapters in neutral or selected workspace."""
from pathlib import Path
import yaml
from scripts import profile_registry as registry
ROOT=Path(__file__).resolve().parents[2]


def test_canonical_and_adapters():
    shared=registry.core(ROOT); ids=set(shared['skills']); assert len(ids)==53
    if registry.config(ROOT)['workspace']=='project':
        d=registry.active(ROOT); ids|={s for names in d['profile_skills'].values() for s in names}
    installed={p.parent.name for p in (ROOT/'.claude/skills').glob('*/SKILL.md')}
    official=set()
    if registry.config(ROOT)['workspace']=='project' and registry.active(ROOT)['id']=='azure-databricks':
        from scripts.external_skill_integrity import verify_installed
        official=verify_installed(ROOT)
    from scripts.workspace import extensions
    assert ids|official|set(extensions(ROOT)['skills'])==installed
    for skill in ids:
        path=ROOT/f'.claude/skills/{skill}/SKILL.md'
        front=yaml.safe_load(path.read_text(encoding='utf-8').split('---',2)[1]); assert front['name']==skill and front['description']
        assert (path.parent/'references/full-procedure.md').is_file()


def test_agents_and_workflows():
    shared=registry.core(ROOT); roles=set(shared['roles']); assert len(roles)==12 and 'cloud-infrastructure' in roles
    for role in roles:
        assert (ROOT/f'.claude/agents/{role}.md').is_file()
        assert (ROOT/f'docs/agentic/roles/{role}.md').is_file()
    for p in (ROOT/'docs/agentic/workflows').glob('*.yaml'):
        data=yaml.safe_load(p.read_text(encoding='utf-8'))
        assert set(data['skills']+data.get('optional_skills',[]))<=set(shared['skills'])
        assert set(data['agents'])<=roles


def test_critical_baseline_paths():
    registry.validate_workspace(ROOT)
    for path in ['src/datalake/customers.py','src/sql/gold/customer_counts.sql','docs/agentic/end-to-end-delivery-guide.md','.github/workflows/ci.yml','docs/agentic/validation-v1.0.0-rc1.md']:
        if path=='.github/workflows/ci.yml' and registry.config(ROOT)['workspace']=='project':
            from scripts.devops import read
            if read(ROOT)['provider']!='github': continue
        assert (ROOT/path).is_file(),path
    if registry.config(ROOT)['workspace']=='project' and registry.active(ROOT)['id']=='aws-glue':
        for env in ('dev','uat','prod'): assert (ROOT/f'infrastructure/environments/{env}/main.tf').is_file()
