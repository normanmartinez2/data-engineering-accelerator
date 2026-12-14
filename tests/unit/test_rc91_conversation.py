"""Structural conversational contract and real scoped read-only command; no LLM claims."""
import json,subprocess,sys
from pathlib import Path
import yaml,pytest
from scripts import agent_guard,instance,profile_registry as registry,workspace
ROOT=Path(__file__).resolve().parents[2]
READ_ONLY={'dea-doctor','dea-start','dea-status','dea-version','dea-diff','dea-extensions','kb-search','kb-context','kb-status','kb-audit'}
MANUAL={'dea-init','dea-activate','dea-update','dea-create-agent','dea-create-skill','dea-contribute','kb-ingest','kb-review','kb-sync','kb-export','kb-rebuild'}

def test_read_only_skills_discoverable_and_human_skills_manual():
    for name in READ_ONLY|MANUAL:
        meta=yaml.safe_load((ROOT/'.claude/skills'/name/'SKILL.md').read_text(encoding='utf-8').split('---',2)[1])
        assert meta.get('disable-model-invocation',False)==(name in MANUAL)
    text=(ROOT/'CLAUDE.md').read_text(encoding='utf-8')
    for v in ('Conversational-first','scripts.instance run scripts.inception options','never fabricate','confirmation in chat never replaces'):
        assert v in text
    assert (ROOT/'docs/agentic/conversational-playbook.md').is_file()

@pytest.mark.skipif(registry.config(ROOT)['workspace']!='factory',reason='factory instance fixture')
def test_conversational_technology_query_real_runner_and_protected_actions(tmp_path):
    from test_rc9_instance import distribution
    root=distribution(tmp_path);p=instance.preview(root,'mining-analytics');instance.create(root,'mining-analytics',p['confirmation_sha256'])
    def guard(command):return agent_guard.decision({'tool_name':'Bash','cwd':str(root),'tool_input':{'command':command}},root)
    command='python -m scripts.instance run scripts.inception options';assert guard(command) is None
    result=subprocess.run([sys.executable,'-B','-m','scripts.instance','run','scripts.inception','options'],cwd=root,capture_output=True,text=True)
    assert result.returncode==0,result.stderr
    result=json.loads(result.stdout);assert all(x in json.dumps(result) for x in registry.PROFILE_IDS)
    for command in ('python -m scripts.inception options','python -m scripts.instance activate','python -m scripts.instance update --release /tmp/release','python -m scripts.instance run scripts.project_kb record-review','python -m scripts.instance run scripts.dev_run start'):
        assert guard(command),command
    assert registry.config(root/'mining-analytics')['workspace']=='discovery'
    assert not (root/'mining-analytics/docs/project/foundation/inception-review.yaml').exists() or 'approved' not in (root/'mining-analytics/docs/project/foundation/inception-review.yaml').read_text()
