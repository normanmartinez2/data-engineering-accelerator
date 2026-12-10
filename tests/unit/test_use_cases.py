"""Synthetic validator tests; approvals in tmp fixtures are test data, never project approvals."""
from pathlib import Path
import shutil
import yaml
import pytest
from scripts.validate_agentic import check

ROOT = Path(__file__).resolve().parents[2]
EXAMPLE = ROOT / 'docs/agentic/examples/synthetic-uc001'


@pytest.fixture
def pack(tmp_path):
    p = tmp_path / 'pack'
    shutil.copytree(EXAMPLE, p)
    return p


def change(p, key, fn):
    path = p / f'{key}.yaml'
    value = yaml.safe_load(path.read_text(encoding='utf-8'))
    fn(value[key])
    path.write_text(yaml.safe_dump(value), encoding='utf-8')


def approved_fixture(p):
    # Fabricated values only in test's temp directory, no production or demo signoff.
    for key in ('requirements','rules','datasets','mappings','pipelines'):
        change(p,key,lambda items: [r.update(status='approved') for r in items])
    change(p,'use-cases',lambda rows: rows[0].update(status='approved',approved_by='TEST FIXTURE',approved_at='2026-01-01T00:00:00+00:00'))
    change(p,'gates',lambda rows: rows.extend(dict(id=f'G{i}',status='approved',reviewer='TEST FIXTURE',decision_at='2026-01-01',evidence_ref='fixture only',scope='synthetic unit test') for i in range(3)))
    for f in ('requirements-summary.md','architecture-review.md','dependencies.md','implementation-plan.md','definition-of-done-review.md'):
        (p/f).write_text('Synthetic validator test fixture',encoding='utf-8')
    change(p,'stories',lambda rows: rows[0].update(status='ready'))


def test_draft_valid_not_ready(pack):
    assert not check(pack)
    assert any('No approved records: use-cases' in e for e in check(pack,'G1'))


def test_legacy_valid_without_catalog(tmp_path):
    p=tmp_path/'legacy'
    shutil.copytree(ROOT/'docs/agentic/examples/synthetic-workpack',p)
    assert not check(p)


@pytest.mark.parametrize('field,value,expected',[
    ('id','bad','invalid ID'),('requirement_refs',['FR-999'],'FR-999'),
    ('rule_refs',['BR-999'],'BR-999'),('dataset_refs',['DS-999'],'DS-999'),
    ('pipeline_refs',['PL-999'],'PL-999'),('depends_on',['UC-001'],'cycle'),
    ('depends_on',['UC-999'],'UC-999'),('status','done','invalid status'),
    ('acceptance','invalid','expected list'),('requirement_refs',[{}],'expected list'),
])
def test_invalid_uc(pack,field,value,expected):
    change(pack,'use-cases',lambda rows: rows[0].update({field:value}))
    assert any(expected in e for e in check(pack))


def test_duplicate_uc(pack):
    change(pack,'use-cases',lambda rows: rows.append(rows[0].copy()))
    assert any('Duplicate ID: UC-001' in e for e in check(pack))


def test_dangling_backref(pack):
    change(pack,'stories',lambda rows: rows[0].update(use_case_refs=['UC-999']))
    assert any('unknown use case ID UC-999' in e for e in check(pack))


def test_approval_is_structural_not_authenticated(pack):
    change(pack,'use-cases',lambda rows: rows[0].update(status='approved'))
    assert any('missing human approval identity' in e for e in check(pack))
    assert any('timestamp' in e for e in check(pack))
    assert any('not approved' in e for e in check(pack))


def test_approved_gates_require_links_and_evidence(pack):
    approved_fixture(pack)
    assert not check(pack,'G1')
    assert not check(pack,'G2')
    assert not check(pack,'G3')
    assert any('Missing latest passing evidence' in e for e in check(pack,'G4'))
    change(pack,'gates',lambda rows: rows.append(dict(id='G3',status='approved',reviewer='TEST FIXTURE',decision_at='2026-01-01',evidence_ref='fixture only',scope='synthetic test')))
    change(pack,'evidence',lambda rows: rows.extend(dict(id=f'EV-{i:03d}',story_ref='US-001',test_ref=f'TC-{i:03d}',result='passed',command='synthetic validator test',executed_at='2026-01-01',artifact_ref='fixture only') for i in range(1,4)))
    assert not check(pack,'G4')
    change(pack,'test-cases',lambda rows: rows[1].update(use_case_refs=[]))
    assert any('no linked planned test for FR-002' in e for e in check(pack,'G2'))


def test_uncovered_requirement(pack):
    approved_fixture(pack)
    change(pack,'use-cases',lambda rows: rows[0].update(requirement_refs=['FR-001']))
    assert any('No approved use case for FR-002' in e for e in check(pack,'G1'))


def test_missing_ready_uc_story(pack):
    approved_fixture(pack)
    change(pack,'stories',lambda rows: rows[0].update(use_case_refs=[]))
    assert any('no linked ready story' in e for e in check(pack,'G3'))
