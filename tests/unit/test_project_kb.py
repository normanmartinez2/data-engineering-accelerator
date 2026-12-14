"""RC6 deterministic KB contract; synthetic sources only, no Claude/cloud calls."""
from pathlib import Path
import json
from datetime import datetime, timezone
import shutil
import subprocess
import sys
import pytest
import yaml
from scripts import project_kb as kb, profile_registry as registry, increment
from scripts.agent_guard import decision

ROOT=Path(__file__).resolve().parents[2]

@pytest.fixture
def project(tmp_path):
    p=tmp_path/'customer'; (p/'config').mkdir(parents=True)
    (p/'config/project-profile.yaml').write_text(yaml.safe_dump({'schema_version':2,'workspace':'project','project':'kb-demo','cloud':'azure','platform':'native','profile':'azure-native'}))
    shutil.copyfile(ROOT/kb.CONFIG,p/kb.CONFIG)
    (p/'docs/project').mkdir(parents=True); increment.init_foundation(p)
    (p/'knowledge/inbox').mkdir(parents=True)
    wp=p/'docs/project/increments/INC-001-customers'; wp.mkdir()
    (wp/'increment.yaml').write_text('id: INC-001-customers\ndepends_on: []\n')
    (wp/'gates.yaml').write_text('gates: []\n')
    return p


def candidate(statement,quote,**kw):
    return {'category':'requirement','key':'bronze.retention','statement':statement,'line_start':1,'line_end':1,'quote':quote,'scopes':['global']}|kw


def add(p,statement,**kw):
    sid=kb.ingest(p,text=statement,kind='manual',authorized=True)['source_id']
    rid=kb.register(p,sid,[candidate(statement,statement,**kw)])['added'][0]
    return sid,rid


def confirm(p,rid,old=()): return kb.human_review(p,rid,'confirmed','Human reviewer','Synthetic approval for test',old)


def test_duplicate_sources_and_candidates(project):
    f=project/'knowledge/inbox/call.txt';f.write_text('Retention 90 days.\nNext action')
    a=kb.ingest(project,file='knowledge/inbox/call.txt',kind='transcript',authorized=True)
    b=kb.ingest(project,file='knowledge/inbox/call.txt',kind='transcript',authorized=True)
    assert a['source_id']==b['source_id'] and b['duplicate']
    c=candidate('90 days','Retention 90 days.')
    one=kb.register(project,a['source_id'],[c]); two=kb.register(project,a['source_id'],[c])
    assert two['duplicates']==one['added'] and not two['added']
    assert kb.status(project)['sources']==1 and kb.status(project)['records']['candidate']==1
    assert kb.audit(project)['ok']


def test_evidence_and_transaction(project):
    sid=kb.ingest(project,text='Actual evidence',authorized=True)['source_id']
    with pytest.raises(ValueError,match='Quote not found'):
        kb.register(project,sid,[candidate('Actual evidence','Actual evidence'),candidate('fake','fabricated')])
    assert kb.status(project)['records']['candidate']==0
    assert not (project/'knowledge/private/write.lock').exists()


def test_human_supersession_and_search(project):
    _,old=add(project,'Retention 90 days'); confirm(project,old)
    _,new=add(project,'Retention 365 days')
    assert old in kb.status(project)['conflicts'][new]
    assert [r['id'] for r in kb.search(project,'retention')]==[old]
    with pytest.raises(ValueError,match='supersede'): confirm(project,new)
    confirm(project,new,[old]); d=kb.load(project)
    assert d['records'][old]['status']=='superseded' and d['records'][new]['supersedes']==[old]
    assert [r['id'] for r in kb.search(project,'retention')]==[new]
    assert kb.rebuild(project)['indexed_records']==2
    assert kb.audit(project)['ok']


def test_scope_and_context(project):
    _,g=add(project,'Retention global'); confirm(project,g)
    _,local=add(project,'Specific retention',key='special',scopes=['INC-001-customers']);confirm(project,local)
    assert {r['id'] for r in kb.context(project,'G2','INC-001-customers')['records']}=={g,local}
    assert {r['id'] for r in kb.context(project,'discovery')['records']}=={g}
    with pytest.raises(ValueError,match='Unknown increment'): kb.context(project,'G2','INC-999-missing')


def test_approval_sync_stale_gate_and_acknowledge(project):
    _,rid=add(project,'Retention 365 days'); confirm(project,rid)
    p=project/'docs/project/foundation/architecture.md';p.write_text('Bronze retention: 90 days.\n')
    gp=project/'docs/project/increments/INC-001-customers/gates.yaml'; gp.write_text(yaml.safe_dump({'gates':[{'id':'G0','status':'approved','scope':'INC-001-customers','reviewer':'Human','decision_at':'2025-01-01T00:00:00+00:00','evidence_ref':'old'}]}))
    c=kb.propose(project,rid,'docs/project/foundation/architecture.md','90 days','365 days','retention change')
    with pytest.raises(ValueError,match='Human-approved'):kb.sync(project,c['id'])
    with pytest.raises(ValueError,match='hash mismatch'):kb.review_change(project,c['id'],'approved','Human','reviewed','bad')
    kb.review_change(project,c['id'],'approved','Human','reviewed',c['review_sha256'])
    assert kb.blockers(project,'INC-001-customers')
    before=gp.read_bytes();kb.sync(project,c['id'])
    assert '365 days' in p.read_text() and gp.read_bytes()==before
    with pytest.raises(ValueError,match='Stale approved gate'): kb.acknowledge(project,c['id'],'Human','revalidate','review minutes')
    gp.write_text('gates: []\n')
    kb.acknowledge(project,c['id'],'Human','revalidate','review minutes')
    assert not kb.blockers(project,'INC-001-customers') and kb.audit(project)['ok']


def test_stale_patch_cancel_and_protected_paths(project):
    _,rid=add(project,'Retention 365 days');confirm(project,rid)
    p=project/'docs/project/foundation/architecture.md';p.write_text('90 days')
    c=kb.propose(project,rid,'docs/project/foundation/architecture.md','90 days','365 days','review')
    kb.review_change(project,c['id'],'approved','Human','reviewed',c['review_sha256']); p.write_text('Other edits')
    with pytest.raises(ValueError,match='Stale target'):kb.sync(project,c['id'])
    assert p.read_text()=='Other edits' and not kb.audit(project)['ok']
    kb.review_change(project,c['id'],'rejected','Human','superseded patch',c['review_sha256'])
    assert not kb.blockers(project,'INC-001-customers')
    for path in ('docs/project/increments/INC-001-customers/gates.yaml','config/devops.yaml','../outside.md','docs/project/foundation/environments.yaml'):
        with pytest.raises(ValueError,match='allowlist'):kb.propose(project,rid,path,'90 days','365 days','review')


def test_refuse_unauthorized_secret_outside_and_unsupported(project):
    with pytest.raises(ValueError,match='authorization'):kb.ingest(project,text='hello')
    with pytest.raises(ValueError,match='credential'):kb.ingest(project,text='password: not-real-secret',authorized=True)
    with pytest.raises(ValueError,match='Unsafe'):kb.ingest(project,file='../outside.txt',authorized=True)
    p=project/'knowledge/inbox/photo.png';p.write_bytes(b'fake')
    with pytest.raises(ValueError,match='Unsupported'):kb.ingest(project,file='knowledge/inbox/photo.png',authorized=True)
    assert kb.status(project)['sources']==0


def test_email_and_transcript(project):
    p=project/'knowledge/inbox/client.eml';p.write_text('From: owner@example.org\nTo: team@example.org\nSubject: Retention\nContent-Type: text/plain; charset=utf-8\n\nRetain for 365 days.\n')
    sid=kb.ingest(project,file='knowledge/inbox/client.eml',kind='email',authorized=True)['source_id']
    assert any('Retain for 365 days.' in x['text'] for x in kb.source(project,sid)['lines'])


@pytest.mark.parametrize('ext,lib',[('docx','docx'),('xlsx','openpyxl'),('pptx','pptx'),('pdf','pypdf')])
def test_optional_parsers(project,ext,lib):
    pytest.importorskip(lib); p=project/f'knowledge/inbox/test.{ext}'
    if ext=='docx':
        from docx import Document
        d=Document();d.add_paragraph('Retention 365 days');d.save(p)
    elif ext=='xlsx':
        from openpyxl import Workbook
        d=Workbook();d.active['A1']='Retention 365 days';d.save(p)
    elif ext=='pptx':
        from pptx import Presentation
        d=Presentation();slide=d.slides.add_slide(d.slide_layouts[0]);slide.shapes.title.text='Retention 365 days';d.save(p)
    else:
        # Minimal PDF with a real text stream, constructed without external tooling.
        from pypdf import PdfWriter
        from pypdf.generic import DictionaryObject, NameObject, DecodedStreamObject
        w=PdfWriter();page=w.add_blank_page(200,200)
        font=DictionaryObject({NameObject('/Type'):NameObject('/Font'),NameObject('/Subtype'):NameObject('/Type1'),NameObject('/BaseFont'):NameObject('/Helvetica')})
        page[NameObject('/Resources')]=DictionaryObject({NameObject('/Font'):DictionaryObject({NameObject('/F1'):w._add_object(font)})})
        stream=DecodedStreamObject();stream.set_data(b'BT /F1 12 Tf 10 100 Td (Retention 365 days) Tj ET');page[NameObject('/Contents')]=w._add_object(stream);w.write(p)
    sid=kb.ingest(project,file=f'knowledge/inbox/test.{ext}',authorized=True)['source_id']
    assert any('Retention 365 days' in x['text'] for x in kb.source(project,sid)['lines'])


def test_tampering_detected_and_lock(project):
    sid,rid=add(project,'Retention 365 days'); d=kb.load(project);d['sources'][sid]['text']='modified'
    (project/kb.STATE).write_bytes(kb.canonical(d));assert not kb.audit(project)['ok']
    (project/'knowledge/private/write.lock').write_text('interrupted')
    with pytest.raises(ValueError,match='writer'):kb.ingest(project,text='new',authorized=True)


def test_human_only_guard():
    for cmd in ('record-review','change-review','sync','acknowledge','export'):
        assert decision({'tool_name':'Bash','tool_input':{'command':f'python -m scripts.project_kb {cmd} --id x'}})
    assert decision({'tool_name':'Edit','tool_input':{'file_path':'knowledge/private/state.json'}})
    assert not decision({'tool_name':'Bash','tool_input':{'command':'python -m scripts.project_kb status'}})


@pytest.mark.skipif(registry.config(ROOT)['workspace']!='factory',reason='factory only')
@pytest.mark.parametrize('cloud,platform',[(None,None),('aws','glue'),('azure','native'),('azure','fabric'),('azure','databricks')])
def test_all_exports(tmp_path,cloud,platform):
    from scripts.init_project import initialize
    p=tmp_path/'generated'; initialize(ROOT,'kb-test',cloud,platform,p)
    assert (p/'scripts/project_kb.py').is_file() and (p/'config/knowledge.yaml').is_file()
    assert (p/'.claude/skills/kb-ingest/SKILL.md').is_file()
    assert kb.status(p)['sources']==0 and not (p/'knowledge/private').exists()
    run=subprocess.run([sys.executable,'-m','scripts.project_kb','status'],cwd=p,capture_output=True,text=True)
    assert run.returncode==0,run.stderr
    assert json.loads(run.stdout)['sources']==0


@pytest.mark.skipif(registry.config(ROOT)['workspace']!='factory',reason='factory only')
def test_discovery_knowledge_handoff_and_stale_review(tmp_path):
    from scripts.init_project import initialize
    from scripts.activate_profile import activate
    from scripts import inception
    from test_rc4_inception import proposed,review
    p=tmp_path/'discovery'; initialize(ROOT,'kb-test',None,None,p); proposed(p)
    sid,rid=add(p,'Retention 365 days');confirm(p,rid)
    snap=review(p); assert kb.STATE in snap['source_files']
    # Any newly ingested source makes previous inception review stale.
    kb.ingest(p,text='New information',authorized=True)
    with pytest.raises(ValueError,match='review stale'):activate(ROOT,p,tmp_path/'stale')
    review(p); kb.rebuild(p); (p/'knowledge/inbox').mkdir();(p/'knowledge/inbox/raw.txt').write_text('not transferred')
    dest=tmp_path/'impl'; activate(ROOT,p,dest)
    assert kb.load(dest)==kb.load(p) and not (dest/'knowledge/inbox/raw.txt').exists() and not (dest/'knowledge/.index').exists()


def _tracked_sqlite(monkeypatch,fail_insert=False):
    """Route project_kb through connections that record themselves; optionally fail while indexing."""
    import sqlite3
    from types import SimpleNamespace
    conns=[]
    class Tracked(sqlite3.Connection):
        def __init__(self,*a,**kw): super().__init__(*a,**kw); conns.append(self)
        def executemany(self,sql,seq):
            if fail_insert: raise sqlite3.OperationalError('injected index failure')
            return super().executemany(sql,seq)
    monkeypatch.setattr(kb,'sqlite3',SimpleNamespace(connect=lambda path,**kw:sqlite3.connect(path,factory=Tracked,**kw),Error=sqlite3.Error))
    return conns


def _is_closed(conn):
    import sqlite3
    try: conn.execute('SELECT 1')
    except sqlite3.ProgrammingError: return True
    return False


def test_repeated_rebuild_and_search_then_rebuild_close_connections(project,monkeypatch):
    _,rid=add(project,'Retention 365 days'); confirm(project,rid)
    conns=_tracked_sqlite(monkeypatch)
    for _ in range(3): assert kb.rebuild(project)['indexed_records']==1
    assert [r['id'] for r in kb.search(project,'retention')]==[rid]
    assert kb.rebuild(project)['indexed_records']==1  # os.replace over an index a prior search just read
    assert [r['id'] for r in kb.search(project,'retention')]==[rid]
    assert conns and all(_is_closed(c) for c in conns)
    assert [f.name for f in (project/'knowledge/.index').iterdir()]==['knowledge.sqlite']


def test_connection_closed_and_temp_index_removed_on_failure(project,monkeypatch):
    import sqlite3
    _,rid=add(project,'Retention 365 days'); confirm(project,rid)
    kb.rebuild(project); index=project/'knowledge/.index/knowledge.sqlite'; before=index.read_bytes()
    conns=_tracked_sqlite(monkeypatch,fail_insert=True)
    with pytest.raises(sqlite3.OperationalError,match='injected index failure'): kb.rebuild(project)
    with pytest.raises(sqlite3.OperationalError,match='injected index failure'): kb.search(project,'retention')
    assert conns and all(_is_closed(c) for c in conns)
    assert index.read_bytes()==before and [f.name for f in index.parent.iterdir()]==['knowledge.sqlite']


def _seed_bulk(p):
    """120 records scoped to INC-002 that rank high, 3 scoped to INC-001 that rank low."""
    other=p/'docs/project/increments/INC-002-orders'; other.mkdir()
    (other/'increment.yaml').write_text('id: INC-002-orders\ndepends_on: []\n'); (other/'gates.yaml').write_text('gates: []\n')
    lines=[f'retention retention retention order rule {i}' for i in range(120)]+[f'customer note {i} mentions retention once among many other filler words here and there' for i in range(3)]
    sid=kb.ingest(p,text='\n'.join(lines),kind='manual',authorized=True)['source_id']
    cands=[candidate(l,l,key=f'k{i}',line_start=i+1,line_end=i+1,scopes=['INC-002-orders'] if i<120 else ['INC-001-customers']) for i,l in enumerate(lines)]
    ids=kb.register(p,sid,cands)['added']
    assert len(ids)==123
    return ids[:120],ids[120:]


def test_context_query_filters_scope_and_status_before_limit(project):
    orders,customers=_seed_bulk(project)
    assert len(kb.search(project,'retention',100,True))==100  # public search cap unchanged
    with pytest.raises(ValueError,match='Invalid result limit'): kb.search(project,'retention',101)
    got=kb.context(project,'G2','INC-001-customers',query='retention',limit=30)
    assert {r['id'] for r in got['records']}==set(customers) and not got['truncated']
    assert kb.context(project,'discovery',query='retention')['records']==[]
    full=kb.context(project,'G2','INC-002-orders',query='retention',limit=100)
    assert len(full['records'])==100 and full['truncated']  # 120 in scope, only 100 returned
    for rid in orders[:25]: kb.human_review(project,rid,'rejected','Human reviewer','Synthetic rejection for test')
    remaining=set(orders[25:])
    for limit,truncated in ((100,False),(95,False),(94,True)):
        got=kb.context(project,'G2','INC-002-orders',query='retention',limit=limit)
        assert got['truncated']==truncated and len(got['records'])==min(limit,95)
        assert {r['id'] for r in got['records']}<=remaining


def test_context_fix_leaves_ledger_and_audit_unaffected(project):
    orders,customers=_seed_bulk(project); before=(project/kb.STATE).read_bytes()
    kb.context(project,'G2','INC-001-customers',query='retention'); kb.search(project,'retention',100,True); kb.rebuild(project)
    assert (project/kb.STATE).read_bytes()==before and kb.audit(project)['ok']
    assert kb.status(project)['records']['candidate']==123
