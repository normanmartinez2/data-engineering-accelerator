from pathlib import Path
import shutil
import yaml
from scripts.validate_agentic import check

ROOT = Path(__file__).resolve().parents[2]
EXAMPLE = ROOT / "docs/agentic/examples/synthetic-workpack"

def copy_example(tmp_path):
    dest = tmp_path / "workpack"
    shutil.copytree(EXAMPLE, dest)
    return dest

def edit(project, key, fn):
    f = project / f"{key}.yaml"
    data = yaml.safe_load(f.read_text())
    fn(data[key])
    f.write_text(yaml.safe_dump(data))

def test_empty_templates_valid_not_ready(tmp_path):
    dest = tmp_path / "workpack"
    dest.mkdir()
    for p in (ROOT / "docs/agentic/templates").glob("*.yaml"):
        shutil.copy(p, dest)
    assert check(dest) == []
    assert check(dest, "G0")

def test_example_structure_and_gate(tmp_path):
    p = copy_example(tmp_path)
    assert not check(p)
    assert check(p, "G3")

def test_dangling_refs(tmp_path):
    p = copy_example(tmp_path)
    edit(p, "stories", lambda s: s[0]["test_refs"].append("TC-999"))
    assert any("TC-999" in e for e in check(p))

def test_dependency_cycle(tmp_path):
    p = copy_example(tmp_path)
    edit(p, "stories", lambda s: s[0]["depends_on"].append("US-001"))
    assert any("cycle" in e for e in check(p))

def test_bad_mapping_field(tmp_path):
    p = copy_example(tmp_path)
    edit(p, "mappings", lambda s: s[0]["fields"][0].update(target="missing"))
    assert any("missing" in e for e in check(p))

def test_g0_requires_approved_source_and_no_blocking_gap(tmp_path):
    p = copy_example(tmp_path)
    (p / "discovery-assessment.md").write_text("Synthetic example, no actual approval")
    assert not check(p, "G0")
    edit(p, "gaps", lambda s: s.append(dict(id="GAP-001", severity="blocking", status="open", description="Missing access", owner="Human", affected=["G0"], source_refs=[])))
    assert any("GAP-001" in e for e in check(p, "G0"))

def test_g1_no_prior_approval(tmp_path):
    p = copy_example(tmp_path)
    assert any("prior gate G0" in e for e in check(p, "G1"))
