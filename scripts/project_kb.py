"""RC6 project knowledge: offline deterministic storage, review and bounded document sync.
Semantic extraction is provided by the assistant as evidence-linked candidate JSON.
Local files/hashes and reviewer names are not an authentication or security boundary.
"""
import argparse
from contextlib import closing, contextmanager
from datetime import datetime, timezone
import hashlib
from io import BytesIO
import json
from pathlib import Path
import os
import re
import sqlite3
import tempfile
from email import policy
from email.parser import BytesParser
import zipfile
import yaml

ROOT = Path(__file__).resolve().parents[1]
STATE = 'knowledge/private/state.json'
CONFIG = 'config/knowledge.yaml'
CATEGORIES = {'fact','decision','requirement','stakeholder','risk','assumption','action','question','meeting'}
MAX_BYTES = 10 * 1024 * 1024
MAX_STATE = 50 * 1024 * 1024
SECRET = re.compile(r'(?i)-----BEGIN [A-Z ]*PRIVATE KEY-----|\b(?:password|client_secret|api[_ -]?key|access[_ -]?token)\s*[:=]\s*["\']?[^\s"\']{6,}|\b(?:sk-ant-|ghp_|github_pat_|AKIA)[A-Za-z0-9_-]{12,}')
KEY = re.compile(r'[a-z0-9][a-z0-9._-]{0,119}\Z')
INC = re.compile(r'INC-[0-9]{3,}-[a-z0-9]+(?:-[a-z0-9]+)*\Z')


def need(ok, msg):
    if not ok: raise ValueError(msg)


def sha(data): return hashlib.sha256(data).hexdigest()
def now(): return datetime.now(timezone.utc).isoformat()
def canonical(obj): return (json.dumps(obj, ensure_ascii=False, sort_keys=True, indent=2)+'\n').encode()


def safe(root, rel):
    root = Path(root).resolve(); p = Path(rel)
    need(not p.is_absolute() and p.parts and '..' not in p.parts and '\\' not in str(rel) and ':' not in str(rel), 'Unsafe relative path')
    q = root
    for part in p.parts:
        q = q / part
        need(not q.is_symlink() and not (q.exists() and getattr(q.lstat(),'st_file_attributes',0)&0x400), 'Linked paths forbidden')
    need(q.resolve().is_relative_to(root), 'Path outside project')
    return q


def config(root):
    from scripts.profile_registry import config as profile
    selection = profile(root)
    need(selection['workspace'] in ('discovery','project'), 'Use a generated project, not the factory')
    p = safe(root, CONFIG)
    d = yaml.safe_load(p.read_text(encoding='utf-8'))
    need(d == {'schema_version':1,'storage':'local-private','source_limit_bytes':MAX_BYTES,'model_processing':'explicit-user-authorization'}, 'Invalid KB configuration')
    return selection['project']


def blank(project):
    return {'schema_version':1,'project':project,'sources':{},'records':{},'changes':{},'events':[]}


def load(root):
    project = config(root); p = safe(root,STATE)
    if not p.exists(): return blank(project)
    need(p.is_file() and p.stat().st_size <= MAX_STATE,'Invalid/oversized knowledge state')
    d = json.loads(p.read_text(encoding='utf-8'))
    need(isinstance(d,dict) and set(d)==set(blank(project)) and d['schema_version']==1 and d['project']==project, 'Wrong project or state schema')
    need(all(isinstance(d[k],dict) for k in ('sources','records','changes')) and isinstance(d['events'],list), 'Invalid KB collections')
    return d


def atomic(path, data):
    path.parent.mkdir(parents=True,exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix='.kb-',dir=path.parent)
    try:
        with os.fdopen(fd,'wb') as f: f.write(data); f.flush(); os.fsync(f.fileno())
        os.replace(tmp,path)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)


@contextmanager
def transaction(root):
    config(root); p = safe(root,STATE); p.parent.mkdir(parents=True,exist_ok=True)
    lock = safe(root,'knowledge/private/write.lock')
    try: fd = os.open(lock,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
    except FileExistsError: raise ValueError('KB writer active or interrupted; human inspect before removing lock')
    try:
        os.close(fd); d=load(root); yield d
        payload=canonical(d); need(len(payload)<=MAX_STATE,'KB capacity exceeded')
        atomic(p,payload)
    finally: lock.unlink()


def clean(text,limit=MAX_BYTES):
    need(isinstance(text,str) and text.strip() and len(text.encode())<=limit,'Empty or oversized text')
    text=text.replace('\r\n','\n').replace('\r','\n').replace('\x00','')
    need(not SECRET.search(text),'Possible credential detected; redact source before ingestion')
    need(text.strip(),'Empty normalized text')
    return text


def extract(path,raw):
    ext=path.suffix.lower()
    if ext in {'.txt','.md','.csv','.json','.yaml','.yml','.log','.vtt','.srt'}:
        return raw.decode('utf-8-sig')
    if ext=='.eml':
        msg=BytesParser(policy=policy.default).parsebytes(raw)
        body=msg.get_body(preferencelist=('plain',))
        need(body is not None,'EML needs a plain-text body; export sanitized text manually')
        return '\n'.join(f'{k}: {msg.get(k, "")}' for k in ('From','To','Date','Subject','Message-ID'))+'\n\n'+body.get_content()
    if ext in {'.docx','.xlsx','.pptx'}:
        with zipfile.ZipFile(BytesIO(raw)) as z:
            need(len(z.infolist())<=5000 and sum(i.file_size for i in z.infolist())<=40*1024*1024,'Office archive expansion limit')
    try:
        if ext=='.pdf':
            from pypdf import PdfReader
            r=PdfReader(BytesIO(raw)); need(not r.is_encrypted and len(r.pages)<=200,'Encrypted/oversized PDF')
            pages=[p.extract_text() or '' for p in r.pages]
            return '\n'.join(f'[Page {i}]\n'+t for i,t in enumerate(pages,1)) if any(t.strip() for t in pages) else ''
        if ext=='.docx':
            from docx import Document
            d=Document(BytesIO(raw)); return '\n'.join([p.text for p in d.paragraphs]+[' | '.join(c.text for c in r.cells) for t in d.tables for r in t.rows])
        if ext=='.xlsx':
            from openpyxl import load_workbook
            w=load_workbook(BytesIO(raw),read_only=True,data_only=True,keep_links=False)
            try:
                rows=[]; count=0
                for s in w:
                    need(s.max_column is not None and s.max_row is not None and s.max_column<=200 and s.max_row<=10000,'Workbook exceeds bounded dimensions')
                    rows.append('[Sheet '+s.title+']')
                    for row in s.iter_rows(values_only=True):
                        count+=len(row); need(count<=100000,'Workbook cell limit'); rows.append(' | '.join('' if c is None else str(c) for c in row))
                return '\n'.join(rows)
            finally: w.close()
        if ext=='.pptx':
            from pptx import Presentation
            return '\n'.join(f'[Slide {i}]\n'+'\n'.join(s.text for s in slide.shapes if s.has_text_frame) for i,slide in enumerate(Presentation(BytesIO(raw)).slides,1))
        if ext=='.msg':
            raise ValueError('Export MSG to EML or sanitized TXT; native MSG not supported')
    except ImportError as e: raise ValueError('Optional parser missing: install .[knowledge] or export UTF-8 text') from e
    raise ValueError('Unsupported source format; export approved UTF-8 text (no OCR)')


def ingest(root, *, file=None, text=None, label=None, kind='document', classification='internal', authorized=False):
    need(authorized,'Explicit authorization to ingest required')
    need(classification in ('internal','confidential'),'Only approved internal/confidential information; secrets prohibited')
    need(kind in ('document','email','chat','transcript','manual','connector-export'),'Invalid source kind')
    need((file is None)!=(text is None),'Specify exactly one file or text')
    config(root)
    if file is not None:
        p=safe(root,file); need(p.is_relative_to(safe(root,'knowledge/inbox')) and p.is_file(),'Place authorized source in knowledge/inbox')
        need(p.stat().st_size<=MAX_BYTES,'Source too large'); raw=p.read_bytes(); need(len(raw)<=MAX_BYTES,'Source too large')
        # Avoid parsing known duplicate inputs. Preserve first provenance, register later aliases.
        content_hash=sha(raw); name=label or p.name
        d=load(root); existing=d['sources'].get('SRC-'+content_hash)
        normalized=existing['text'] if existing else extract(p,raw)
        need(sha(p.read_bytes())==content_hash,'Source changed while extracting')
    else:
        normalized=text; content_hash=sha(text.encode()); name=label or 'manual input'
    normalized=clean(normalized); name=clean(name,1000); sid='SRC-'+content_hash
    with transaction(root) as d:
        if sid in d['sources']:
            s=d['sources'][sid]; need(s['classification']==classification,'Duplicate classification differs; human resolve')
            alias={'label':name,'kind':kind}
            if alias not in s['aliases']: s['aliases'].append(alias)
            return {'source_id':sid,'duplicate':True,'record_count':sum(r['source_id']==sid for r in d['records'].values())}
        d['sources'][sid]={'id':sid,'sha256':content_hash,'text_sha256':sha(normalized.encode()),'text':normalized,'label':name,'kind':kind,'classification':classification,'ingested_at':now(),'aliases':[{'label':name,'kind':kind}]}
        d['events'].append({'event':'ingest','id':sid,'at':now()})
    return {'source_id':sid,'duplicate':False,'lines':len(normalized.splitlines()),'next':'Extract candidates from numbered source text; do not infer approval.'}


def source(root,sid):
    s=load(root)['sources'][sid]; return {k:v for k,v in s.items() if k!='text'}|{'lines':[{'line':i,'text':x} for i,x in enumerate(s['text'].splitlines(),1)]}


def scope(root, values):
    need(isinstance(values,list) and values and len(set(values))==len(values),'Explicit unique scopes required')
    for x in values:
        need(x=='global' or (isinstance(x,str) and INC.fullmatch(x) and safe(root,'docs/project/increments/'+x+'/increment.yaml').is_file()),'Unknown increment scope')
    need('global' not in values or len(values)==1,'Global scope must stand alone')
    return sorted(values)


def overlaps(a,b): return 'global' in a or 'global' in b or bool(set(a)&set(b))


def conflicts(d,r):
    return sorted(x['id'] for x in d['records'].values() if x['id']!=r['id'] and x['key']==r['key'] and overlaps(x['scopes'],r['scopes']) and x['statement'].casefold().strip()!=r['statement'].casefold().strip() and x['status'] in ('candidate','confirmed','disputed'))


def register(root,sid,candidates):
    need(isinstance(candidates,list) and 0<len(candidates)<=200,'Expected 1–200 candidate objects')
    added=[]; skipped=[]
    with transaction(root) as d:
        s=d['sources'][sid]; lines=s['text'].splitlines()
        for c in candidates:
            need(isinstance(c,dict) and set(c)=={'category','key','statement','line_start','line_end','quote','scopes'},'Invalid candidate fields')
            need(c['category'] in CATEGORIES and isinstance(c['key'],str) and KEY.fullmatch(c['key']),'Invalid category/key')
            a,b=c['line_start'],c['line_end']; need(type(a)==type(b)==int and 1<=a<=b<=len(lines) and b-a<100,'Invalid evidence line range')
            q=clean(c['quote'],12000); need(q in '\n'.join(lines[a-1:b]),'Quote not found in referenced source range')
            statement=clean(c['statement'],4000); scopes=scope(root,c['scopes'])
            record={'source_id':sid,'category':c['category'],'key':c['key'],'statement':statement,'line_start':a,'line_end':b,'quote':q,'scopes':scopes}
            rid='KB-'+sha(canonical(record));
            if rid in d['records']: skipped.append(rid); continue
            d['records'][rid]=record|{'id':rid,'status':'candidate','created_at':now(),'reviews':[],'supersedes':[]}
            added.append(rid)
            d['events'].append({'event':'candidate','id':rid,'at':now()})
        return {'added':added,'duplicates':skipped,'conflicts':{rid:conflicts(d,d['records'][rid]) for rid in added}}


def human_review(root,rid,decision,reviewer,reason,supersedes=()):
    reviewer=clean(reviewer,200); reason=clean(reason,4000)
    need(decision in ('confirmed','disputed','rejected'),'Invalid review decision')
    with transaction(root) as d:
        r=d['records'][rid]; need(r['status'] in ('candidate','disputed'),'Only candidate/disputed records can be reviewed')
        active={x for x in conflicts(d,r) if d['records'][x]['status']=='confirmed'}
        if decision=='confirmed':
            need(set(supersedes)==active and len(set(supersedes))==len(supersedes),'Explicitly supersede every conflicting confirmed record')
            for old in supersedes:
                previous=d['records'][old]
                need(previous['scopes']==r['scopes'],'Cannot supersede a broader/different scope; resolve manually with matching scope')
                need(not any(ch['record_id']==old and ch['status'] in ('approved','applied') for ch in d['changes'].values()),'Resolve existing approved/applied changes before supersession')
                previous['status']='superseded'; previous['reviews'].append({'reviewer':reviewer,'reason':reason,'at':now(),'decision':'superseded','by':rid})
        else: need(not supersedes,'Supersession only on confirmation')
        r['status']=decision; r['supersedes']=list(supersedes); r['reviews'].append({'reviewer':reviewer,'reason':reason,'at':now(),'decision':decision})
        d['events'].append({'event':'record-review','id':rid,'decision':decision,'at':now()})
    return {'id':rid,'status':decision}


def target(root,rel):
    # Only narrative documents, never control YAML, evidence, status, code, ADR approval state or runtime grants.
    pattern=r'docs/project/(?:foundation/(?:architecture|security|discovery)\.md|increments/INC-[0-9]{3,}-[a-z0-9-]+/(?:architecture-review|requirements-summary|source-inventory|discovery-assessment|backlog|implementation-plan|dependencies)\.md)'
    need(re.fullmatch(pattern,rel),'Target not in narrative change allowlist')
    p=safe(root,rel); need(p.is_file() and p.stat().st_size<=MAX_BYTES,'Existing bounded Markdown target required'); return p


def proposal_payload(c):
    return {k:c[k] for k in ('record_id','target','before_sha256','after_sha256','old','new','scopes','reason')}


def propose(root,rid,rel,old,new,reason):
    old=clean(old,20000); new=clean(new,20000); reason=clean(reason,4000); need(old!=new,'No change')
    p=target(root,rel)
    with transaction(root) as d:
        r=d['records'][rid]; need(r['status'] in ('candidate','confirmed','disputed'),'Record not eligible')
        data=p.read_bytes(); text=data.decode('utf-8'); need(text.count(old)==1,'Exact old text must occur once')
        changed=text.replace(old,new,1).encode(); need(len(changed)<=MAX_BYTES,'Target exceeds limit')
        scopes=['global'] if '/foundation/' in rel else [rel.split('/')[3]]
        need(overlaps(scopes,r['scopes']) and (scopes!=['global'] or r['scopes']==['global']),'Record scope cannot authorize target')
        c={'record_id':rid,'target':rel,'before_sha256':sha(data),'after_sha256':sha(changed),'old':old,'new':new,'scopes':scopes,'reason':reason}
        cid='CHG-'+sha(canonical(c));
        if cid not in d['changes']: d['changes'][cid]=c|{'id':cid,'status':'pending','created_at':now(),'reviews':[]}
        return {'id':cid,'status':d['changes'][cid]['status'],'review_sha256':sha(canonical(c)),'target':rel}


def review_change(root,cid,decision,reviewer,reason,review_hash):
    reviewer=clean(reviewer,200); reason=clean(reason,4000)
    need(decision in ('approved','rejected'),'Invalid change decision')
    with transaction(root) as d:
        c=d['changes'][cid]; need(c['status']=='pending' or (c['status']=='approved' and decision=='rejected'),'Change is not pending or cancellable')
        need(review_hash==sha(canonical(proposal_payload(c))),'Review hash mismatch')
        if c['status']=='approved':
            need(sha(target(root,c['target']).read_bytes())!=c['after_sha256'],'Already applied; use revalidation workflow')
        if decision=='approved':
            need(d['records'][c['record_id']]['status']=='confirmed','Confirm source record first')
            need(sha(target(root,c['target']).read_bytes())==c['before_sha256'],'Stale target; propose again')
        c['status']=decision; c['reviews'].append({'decision':decision,'reviewer':reviewer,'reason':reason,'review_sha256':review_hash,'at':now()})
        d['events'].append({'event':'change-review','id':cid,'at':now(),'decision':decision})
    return {'id':cid,'status':decision}


def affected_approvals(root,scopes):
    from scripts import increment as inc
    result=[]
    for ident in sorted(inc.graph(root)):
        if not overlaps(scopes,[ident]): continue
        for gate,record in inc.records(inc.workpack(root,ident),'gates').items():
            if record.get('status')=='approved':
                result.append({'increment':ident,'gate':gate,'decision_at':str(record.get('decision_at'))})
    return result


def sync(root,cid):
    with transaction(root) as d:
        c=d['changes'][cid]; need(c['status']=='approved','Human-approved change required')
        need(d['records'][c['record_id']]['status']=='confirmed','Source record no longer confirmed')
        need(c['reviews'][-1]['review_sha256']==sha(canonical(proposal_payload(c))),'Approved patch changed')
        p=target(root,c['target']); raw=p.read_bytes(); current=sha(raw)
        prior=affected_approvals(root,c['scopes'])
        if current!=c['after_sha256']:
            need(current==c['before_sha256'],'Stale target; no overwrite')
            text=raw.decode('utf-8'); need(text.count(c['old'])==1,'Patch anchor mismatch')
            new=text.replace(c['old'],c['new'],1).encode(); need(sha(new)==c['after_sha256'],'Patch hash mismatch')
            atomic(p,new)
        c['status']='applied'; c['applied_at']=now(); c['affected_approvals']=prior; d['events'].append({'event':'sync','id':cid,'at':now()})
    return {'id':cid,'status':'applied','requires_revalidation':True,'target':c['target']}


def acknowledge(root,cid,reviewer,reason,evidence):
    reviewer=clean(reviewer,200); reason=clean(reason,4000); evidence=clean(evidence,1000)
    with transaction(root) as d:
        c=d['changes'][cid]; need(c['status']=='applied','Apply change first')
        need(sha(target(root,c['target']).read_bytes())==c['after_sha256'],'Target drifted after sync')
        from scripts import increment as inc
        for item in c['affected_approvals']:
            current=inc.records(inc.workpack(root,item['increment']),'gates').get(item['gate'],{})
            if current.get('status')=='approved':
                need(inc.stamp(current.get('decision_at'))>inc.stamp(c['applied_at']) and inc.stamp(current.get('decision_at'))<=datetime.now(timezone.utc) and inc.text(current.get('reviewer')) and inc.text(current.get('evidence_ref')), 'Stale approved gate: '+item['increment']+'/'+item['gate']+'; human must reset or freshly review')
        c['status']='revalidated'; c['reviews'].append({'decision':'revalidated','reviewer':reviewer,'reason':reason,'evidence_ref':evidence,'at':now()})
        d['events'].append({'event':'revalidation-ack','id':cid,'at':now()})
    return {'id':cid,'status':'revalidated','gate_approval_granted':False}


def blockers(root,increment):
    if not (Path(root)/CONFIG).exists(): return []
    d=load(root)
    return ['KB change '+c['id']+' requires sync/revalidation: '+c['target'] for c in d['changes'].values() if c['status'] in ('approved','applied') and overlaps(c['scopes'],[increment])]


def status(root):
    d=load(root)
    return {'sources':len(d['sources']),'records':{s:sum(r['status']==s for r in d['records'].values()) for s in ('candidate','confirmed','disputed','superseded','rejected')},'changes':{s:sum(c['status']==s for c in d['changes'].values()) for s in ('pending','approved','applied','revalidated','rejected')},'conflicts':{r['id']:v for r in d['records'].values() if r['status'] in ('candidate','confirmed','disputed') and (v:=conflicts(d,r))}}


def rebuild(root):
    d=load(root); p=safe(root,'knowledge/.index/knowledge.sqlite'); p.parent.mkdir(parents=True,exist_ok=True)
    fd,tmp=tempfile.mkstemp(dir=p.parent,prefix='.kb-index-'); os.close(fd)
    try:
        # closing() releases the handle before os.replace (Windows cannot replace an open file);
        # the inner `with db` keeps commit-on-success / rollback-on-error semantics.
        with closing(sqlite3.connect(tmp)) as db, db:
            db.execute('CREATE VIRTUAL TABLE records USING fts5(id UNINDEXED, content)')
            db.executemany('INSERT INTO records VALUES (?,?)',[(r['id'],r['key']+' '+r['statement']+' '+r['quote']) for r in d['records'].values()])
            db.execute('CREATE TABLE metadata (digest TEXT)'); db.execute('INSERT INTO metadata VALUES (?)',(sha(canonical(d)),))
        os.replace(tmp,p)
    finally:
        if os.path.exists(tmp): os.unlink(tmp)
    return {'indexed_records':len(d['records'])}


def _matches(root,query,include_candidates,accept=None):
    """All ranked matches after status (and optional scope) filtering; deliberately uncapped."""
    words=re.findall(r'\w+',query,flags=re.UNICODE); need(0<len(words)<=30,'Use 1–30 search terms')
    d=load(root); rebuild(root); p=safe(root,'knowledge/.index/knowledge.sqlite')
    with closing(sqlite3.connect(p)) as db:
        need(db.execute('SELECT digest FROM metadata').fetchone()[0]==sha(canonical(d)),'Concurrent update; retry search')
        ids=db.execute('SELECT id FROM records WHERE records MATCH ? ORDER BY rank,id',(' OR '.join('"'+w+'"' for w in words),)).fetchall()
    allowed={'confirmed','candidate','disputed'} if include_candidates else {'confirmed'}
    rs=[d['records'][i[0]] for i in ids if d['records'][i[0]]['status'] in allowed]
    return [r for r in rs if accept(r)] if accept else rs


def search(root,query,limit=20,include_candidates=False):
    need(type(limit)==int and 1<=limit<=100,'Invalid result limit')
    return _matches(root,query,include_candidates)[:limit]


def context(root,gate,increment='global',story=None,query=None,limit=30):
    need(gate in ('discovery','G0','G1','G2','G3','G4','G5','G6'),'Invalid gate')
    scopes=scope(root,[increment]); need(type(limit)==int and 1<=limit<=100,'Invalid result limit')
    def accept(r): return (r['scopes']==['global'] if increment=='global' else overlaps(r['scopes'],scopes)) and r['status'] in ('confirmed','candidate','disputed')
    # Scope/status filters run before the public limit, so `truncated` reflects the filtered set.
    rs=[r for r in load(root)['records'].values() if accept(r)] if not query else _matches(root,query,True,accept)
    if not query: rs.sort(key=lambda r:(r['status']!='confirmed',r['id']))
    return {'gate':gate,'increment':increment,'story':story,'records':rs[:limit],'truncated':len(rs)>limit,'blockers':blockers(root,increment),'note':'Candidate/disputed records are not approved requirements. Filter further by actual story.'}


def audit(root):
    d=load(root); errors=[]
    for sid,s in d['sources'].items():
        if sid!='SRC-'+s['sha256'] or sha(s['text'].encode())!=s['text_sha256']: errors.append('Source integrity: '+sid)
    for rid,r in d['records'].items():
        core={k:r[k] for k in ('source_id','category','key','statement','line_start','line_end','quote','scopes')}
        s=d['sources'].get(r['source_id']); a,b=r['line_start'],r['line_end']
        if rid!='KB-'+sha(canonical(core)) or not s or not 1<=a<=b<=len(s['text'].splitlines()) or r['quote'] not in '\n'.join(s['text'].splitlines()[a-1:b]): errors.append('Evidence integrity: '+rid)
    latest={}
    for cid,c in d['changes'].items():
        if c['status'] in ('applied','revalidated'):
            old=latest.get(c['target']);
            if old is None or c['applied_at']>old['applied_at']: latest[c['target']]=c
    for cid,c in d['changes'].items():
        if cid!='CHG-'+sha(canonical(proposal_payload(c))) or c['record_id'] not in d['records']: errors.append('Change integrity: '+cid)
        if c['status']=='approved' or (c['status'] in ('applied','revalidated') and latest.get(c['target'])==c):
            try:
                expected=c['before_sha256'] if c['status']=='approved' else c['after_sha256']
                if sha(target(root,c['target']).read_bytes())!=expected: errors.append('Target drift: '+cid)
            except (OSError,ValueError): errors.append('Target missing/unsafe: '+cid)
    return {'ok':not errors,'errors':errors,'status':status(root)}


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__); sub=p.add_subparsers(dest='cmd',required=True)
    q=sub.add_parser('ingest'); g=q.add_mutually_exclusive_group(required=True); g.add_argument('--file'); g.add_argument('--text'); q.add_argument('--label'); q.add_argument('--kind',default='document'); q.add_argument('--classification',default='internal'); q.add_argument('--authorized',action='store_true')
    q=sub.add_parser('source'); q.add_argument('--id',required=True)
    q=sub.add_parser('register'); q.add_argument('--source',required=True); q.add_argument('--file',required=True)
    q=sub.add_parser('record-review'); q.add_argument('--id',required=True); q.add_argument('--decision',required=True); q.add_argument('--reviewer',required=True); q.add_argument('--reason',required=True); q.add_argument('--supersedes',action='append',default=[])
    q=sub.add_parser('propose'); q.add_argument('--id',required=True); q.add_argument('--file',required=True)
    q=sub.add_parser('change'); q.add_argument('--id',required=True)
    q=sub.add_parser('change-review'); q.add_argument('--id',required=True); q.add_argument('--decision',required=True); q.add_argument('--reviewer',required=True); q.add_argument('--reason',required=True); q.add_argument('--hash',required=True)
    q=sub.add_parser('sync'); q.add_argument('--id',required=True)
    q=sub.add_parser('acknowledge'); q.add_argument('--id',required=True); q.add_argument('--reviewer',required=True); q.add_argument('--reason',required=True); q.add_argument('--evidence',required=True)
    q=sub.add_parser('search'); q.add_argument('--query',required=True); q.add_argument('--limit',type=int,default=20); q.add_argument('--include-candidates',action='store_true')
    q=sub.add_parser('context'); q.add_argument('--gate',required=True); q.add_argument('--increment',default='global'); q.add_argument('--story'); q.add_argument('--query'); q.add_argument('--limit',type=int,default=30)
    for cmd in ('status','audit','rebuild'): sub.add_parser(cmd)
    q=sub.add_parser('export'); q.add_argument('--authorized',action='store_true')
    a=p.parse_args(argv); root=ROOT
    def input_json(rel):
        f=safe(root,rel); need(f.is_relative_to(safe(root,'knowledge/inbox')) and f.is_file() and f.stat().st_size<=MAX_BYTES,'Use bounded JSON in knowledge/inbox'); return json.loads(f.read_text(encoding='utf-8'))
    try:
        if a.cmd=='ingest': result=ingest(root,file=a.file,text=a.text,label=a.label,kind=a.kind,classification=a.classification,authorized=a.authorized)
        elif a.cmd=='source': result=source(root,a.id)
        elif a.cmd=='register': result=register(root,a.source,input_json(a.file))
        elif a.cmd=='record-review': result=human_review(root,a.id,a.decision,a.reviewer,a.reason,a.supersedes)
        elif a.cmd=='propose': result=propose(root,a.id,**input_json(a.file))
        elif a.cmd=='change':
            c=load(root)['changes'][a.id]; result=c|{'review_sha256':sha(canonical(proposal_payload(c)))}
        elif a.cmd=='change-review': result=review_change(root,a.id,a.decision,a.reviewer,a.reason,a.hash)
        elif a.cmd=='sync': result=sync(root,a.id)
        elif a.cmd=='acknowledge': result=acknowledge(root,a.id,a.reviewer,a.reason,a.evidence)
        elif a.cmd=='search': result=search(root,a.query,a.limit,a.include_candidates)
        elif a.cmd=='context': result=context(root,a.gate,a.increment,a.story,a.query,a.limit)
        elif a.cmd=='export':
            need(a.authorized,'Explicit export authorization required'); d=load(root); result={'project':d['project'],'records':[r for r in d['records'].values() if r['status']=='confirmed'],'classification':'private; no automatic Git or external transfer'}
        else: result={'status':status,'audit':audit,'rebuild':rebuild}[a.cmd](root)
        print(json.dumps(result,ensure_ascii=False,indent=2)); return 2 if a.cmd=='audit' and not result['ok'] else 0
    except (ValueError,OSError,KeyError,TypeError,sqlite3.Error,yaml.YAMLError) as exc: p.exit(2,f'KB blocked: {exc}\n')

if __name__=='__main__': raise SystemExit(main())
