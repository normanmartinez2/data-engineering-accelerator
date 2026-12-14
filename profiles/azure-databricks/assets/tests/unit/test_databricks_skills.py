from pathlib import Path
import subprocess,shutil,json
import pytest
from scripts.databricks_skills import collect,install,ORIGIN
from scripts.external_skill_integrity import verify_installed
from scripts import profile_registry as registry
ROOT=Path(__file__).resolve().parents[2]


def test_review_install_and_drift(tmp_path):
    upstream=tmp_path/'upstream';upstream.mkdir()
    def git(*args):return subprocess.check_output(['git','-C',str(upstream),*args],stderr=subprocess.PIPE).decode().strip()
    git('init');git('config','user.email','test@example.invalid');git('config','user.name','Synthetic test');git('remote','add','origin',ORIGIN)
    folder=upstream/'skills/databricks-jobs';folder.mkdir(parents=True);(folder/'SKILL.md').write_text('Synthetic installer test, not official skill content.',encoding='utf-8')
    (upstream/'LICENSE').write_text('Synthetic test license',encoding='utf-8');(upstream/'NOTICE').write_text('Synthetic notice',encoding='utf-8')
    git('add','.');git('commit','-m','synthetic fixture');revision=git('rev-parse','HEAD')
    review,files,notices=collect(upstream,revision,['databricks-jobs'],['databricks-jobs'])
    with pytest.raises(ValueError): collect(upstream,revision,['unknown'],['databricks-jobs'])
    copy=tmp_path/'project';shutil.copytree(ROOT,copy,ignore=shutil.ignore_patterns('dist','.venv','.git','__pycache__','.pytest_cache'))
    install(copy,review,files,notices); assert verify_installed(copy)=={'databricks-jobs'}
    assert registry.validate_workspace(copy)['id']=='azure-databricks'
    assert registry.stage_plan(copy,'G4')['external_skills_verified']==['databricks-jobs']
    with pytest.raises(ValueError,match='Existing lock'): install(copy,review,files,notices)
    (copy/'.claude/skills/databricks-jobs/SKILL.md').write_text('changed')
    with pytest.raises(registry.ProfileError,match='integrity'): registry.validate_workspace(copy)
