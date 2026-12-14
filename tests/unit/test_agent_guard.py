import json,subprocess,sys,shutil
from pathlib import Path
import pytest
from scripts.agent_guard import decision, ROOT

@pytest.fixture
def policy_root(tmp_path):
    # The guard now loads the policy from the actual workspace. Model a real workspace.
    (tmp_path / "config").mkdir()
    shutil.copyfile(ROOT / "config/security-policy.json", tmp_path / "config/security-policy.json")
    return tmp_path

@pytest.mark.parametrize('command',['terraform -chdir=infra apply -auto-approve','terraform state rm x','aws iam create-user --user-name test','aws s3 rm s3://example --recursive','az role assignment create','databricks bundle deploy -t prod','git push origin main','git clean -fd','rm -rf docs','rm -fr docs','rm -r docs','Remove-Item docs -Recurse','Set-Content docs/project/gates.yaml x','python -m scripts.databricks_skills install --human-reviewed'])
def test_direct_shell_denied(command):
    assert decision({'tool_name':'Bash','tool_input':{'command':command}})

@pytest.mark.parametrize('command',['python -m pytest -ra','terraform -chdir=infra validate','git status --short','python -m scripts.context_plan --gate G2','python -m scripts.capabilities --profile azure-databricks'])
def test_safe_command(command):
    assert decision({'tool_name':'Bash','tool_input':{'command':command}}) is None

@pytest.mark.parametrize('path',['.claude/settings.json','docs/agentic/history/file.md','docs/project/gates.yaml','infrastructure/environments/prod/main.tf','infrastructure/modules/platform/main.tf','.env','../outside.py'])
def test_protected_edits(policy_root,path):
    tmp_path=policy_root
    assert decision({'tool_name':'Edit','cwd':str(tmp_path),'tool_input':{'file_path':path}},tmp_path)

@pytest.mark.parametrize('path',['src/datalake/customers.py','docs/project/evidence.yaml','tests/unit/test_demo.py','docs/security/notes.md','tests/fixtures/prod/sample.json','docs/iam/example.md'])
def test_normal_edits(policy_root,path):
    tmp_path=policy_root
    assert decision({'tool_name':'Edit','cwd':str(tmp_path),'tool_input':{'file_path':path}},tmp_path) is None


def test_patch(policy_root):
    tmp_path=policy_root
    assert decision({'tool_name':'apply_patch','cwd':str(tmp_path),'tool_input':{'command':'*** Begin Patch\n*** Delete File: src/a.py\n*** End Patch'}},tmp_path)
    assert not decision({'tool_name':'apply_patch','cwd':str(tmp_path),'tool_input':{'command':'*** Begin Patch\n*** Update File: src/a.py\n*** End Patch'}},tmp_path)


def test_exit_status():
    cmd=[sys.executable,'-m','scripts.agent_guard']
    for payload,code in [({'tool_name':'Bash','tool_input':{'command':'terraform apply'}},2),({'tool_name':'Bash','tool_input':{'command':'git status'}},0),({},2)]:
        p=subprocess.run(cmd,input=json.dumps(payload),text=True,capture_output=True)
        assert p.returncode==code
