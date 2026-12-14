"""Bounded Microsoft knowledge foundation reference; offline by default.
Graph transport and identity resolution are separate from the local data contract.
Never infer document permissions from an ingestion identity or from Graph sharing links.
"""
from __future__ import annotations
import argparse
from collections import Counter
from hashlib import sha256
import io
import math
import json
from pathlib import Path
import re
import sqlite3
from urllib.parse import urlsplit, quote
import zipfile
import xml.etree.ElementTree as ET

MAX_BYTES=2*1024*1024
MAX_DOCS=1000
PRINCIPAL=re.compile(r'(?:user|group):[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}')
API_VERSION='2024-07-01'
ROOT=Path(__file__).resolve().parents[1]

def need(ok,msg):
    if not ok: raise ValueError(msg)

def canonical(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode('utf-8')
def digest(x):return sha256(x).hexdigest()
def key(source,item):return digest(canonical([source,item]))

def acl(values):
    need(isinstance(values,list) and 0<len(values)<=200 and all(isinstance(v,str) and PRINCIPAL.fullmatch(v) for v in values),'Missing/invalid reviewed ACL: fail closed')
    return sorted(set(values))

def extract(name,data):
    need(isinstance(data,bytes) and 0<len(data)<=MAX_BYTES,'Unsupported content size')
    suffix=Path(name).suffix.lower()
    if suffix in ('.txt','.md'): text=data.decode('utf-8-sig')
    elif suffix=='.docx':
        # Read only one bounded XML part; never unpack archive to disk or resolve relationships.
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            entries=[i for i in z.infolist() if i.filename=='word/document.xml']
            need(len(entries)==1 and entries[0].file_size<=MAX_BYTES,'Unsupported DOCX content')
            b=z.read(entries[0]);need(b'\x00' not in b and not re.search(br'<!\s*(DOCTYPE|ENTITY)',b,re.I),'Unsafe XML')
            doc=ET.fromstring(b);ns='{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
            text='\n'.join(''.join(n.text or '' for n in p.iter(ns+'t')) for p in doc.iter(ns+'p'))
    else: raise ValueError('Unsupported file type (reference: txt, md, docx)')
    text=' '.join(text.split());need(bool(text),'Empty extracted text');return text

def chunks(text,size=800,overlap=100):
    need(type(size) is int and type(overlap) is int and 0<=overlap<size<=4000,'Invalid chunk settings')
    start=0
    while start<len(text):
        end=min(start+size,len(text));yield text[start:end]
        if end==len(text):break
        start=end-overlap

def graph_delta(drive, get_json, cursor=None):
    """Follow Graph v1.0 delta pages for one approved drive; do not persist cursor before commit.
    get_json is an injected authenticated transport. Permission changes require independent ACL resolution.
    """
    need(isinstance(drive,str) and re.fullmatch(r'[A-Za-z0-9!_\-.]{1,256}',drive),'Invalid drive ID')
    prefix=f'/v1.0/drives/{quote(drive,safe="!")}/root/delta'; url=cursor or 'https://graph.microsoft.com'+prefix
    seen=set();items={}
    for _ in range(100):
        p=urlsplit(url);need(p.scheme=='https' and p.netloc=='graph.microsoft.com' and p.path==prefix and not p.fragment,'Unexpected Graph delta URL')
        need(url not in seen,'Graph pagination cycle');seen.add(url)
        page=get_json(url);need(isinstance(page,dict) and isinstance(page.get('value'),list),'Invalid Graph page')
        for item in page['value']:
            need(isinstance(item,dict) and isinstance(item.get('id'),str) and 0<len(item['id'])<=512,'Invalid Graph item')
            # Graph delta can repeat entries; last occurrence is the current change.
            items[item['id']]=item;need(len(items)<=MAX_DOCS,'Graph delta exceeds bounded reference')
        nxt=page.get('@odata.nextLink');final=page.get('@odata.deltaLink')
        need(bool(nxt)!=bool(final),'Graph page must have one continuation')
        if final:
            p=urlsplit(final);need(p.scheme=='https' and p.netloc=='graph.microsoft.com' and p.path==prefix and not p.fragment,'Unexpected Graph cursor')
            return list(items.values()),final
        url=nxt
    raise ValueError('Graph pagination limit reached; cursor not committed')

def read_database(connection,after,limit=1000,*,dialect="sqlite"):
    """DB-API reference against an approved change-feed view (SQLite syntax; adapt SQL Server dialect).
    Monotonic unique sequence, explicit tombstone, JSON ACL supplied by authorized source owner.
    """
    need(type(after) is int and after>=0 and type(limit) is int and 1<=limit<=1000,'Invalid watermark/limit')
    need(dialect in ('sqlite','sqlserver'),'Unsupported database dialect')
    if dialect=='sqlite':
        rows=connection.execute('SELECT seq,item_id,title,content,principals,deleted FROM knowledge_changes WHERE seq > ? ORDER BY seq LIMIT ?', (after,limit)).fetchall()
    else:
        # Approved view with unique monotonic seq; pyodbc connection is provided externally.
        rows=connection.cursor().execute('SELECT TOP (?) seq,item_id,title,content,principals,deleted FROM dbo.knowledge_changes WHERE seq > ? ORDER BY seq', (limit,after)).fetchall()
    result=[];watermark=after
    for seq,item,title,content,principals,deleted in rows:
        need(type(seq) is int and seq>watermark,'Nonunique or invalid change sequence');watermark=seq
        need(deleted in (0,1),'Invalid tombstone flag')
        result.append({'source':'database','id':item,'deleted':bool(deleted),'name':title+'.txt' if not deleted else '', 'data':content.encode('utf-8') if not deleted else b'', 'principals':json.loads(principals) if not deleted else []})
    return result,watermark

def apply_changes(state,changes):
    """Atomic in-memory candidate state; failed batch never mutates prior state."""
    result=dict(state)
    need(len(changes)<=MAX_DOCS,'Too many changes');seen=set()
    for item in changes:
        src=item['source'];ident=item['id'];need(src in ('sharepoint','database') and isinstance(ident,str) and 0<len(ident)<=512,'Invalid source identity')
        k=key(src,ident);need(k not in seen,'Duplicate item in one normalized batch');seen.add(k)
        need(type(item['deleted']) is bool,'Invalid deleted flag')
        if item['deleted']:result.pop(k,None);continue
        principals=acl(item['principals']);text=extract(item['name'],item['data'])
        result[k]={'id':k,'source':src,'source_id':ident,'title':item['name'],'text':text,'content_sha256':digest(item['data']),'principals':principals}
    need(len(result)<=MAX_DOCS,'Snapshot exceeds bounded reference');return result

def index_documents(state):
    out=[]
    for doc in sorted(state.values(),key=lambda d:d['id']):
        for pos,c in enumerate(chunks(doc['text'])):
            out.append({'id':key(doc['id'],pos),'document_id':doc['id'],'title':doc['title'],'content':c,'source':doc['source'],'principals':doc['principals']})
    need(len(out)<=1000 and len(canonical(out))<=10*1024*1024,'Index batch exceeds reference bounds');return out

def search_local(docs,query,verified_principals):
    # Synthetic reference only: callers cannot supply untrusted identities in a deployed application.
    identities=set(acl(verified_principals));tokens=set(re.findall(r'\w+',query.lower()));need(tokens,'Search term required')
    ranked=[]
    for d in docs:
        if not identities.intersection(d['principals']):continue
        words=Counter(re.findall(r'\w+',d['content'].lower()));score=sum(words[t] for t in tokens)
        if score:ranked.append((-score,d['id'],d))
    return [d for _,_,d in sorted(ranked)]

def search_filter(verified_principals):
    return "principals/any(p: search.in(p, '"+','.join(acl(verified_principals))+"', ','))"

def index_definition(name,dimensions=None):
    need(bool(re.fullmatch(r'dea-dev-[a-z0-9-]{1,100}',name)),'New dedicated DEV index required')
    spec={'name':name,'fields':[{'name':'id','type':'Edm.String','key':True,'filterable':True},
        {'name':'document_id','type':'Edm.String','filterable':True}, {'name':'title','type':'Edm.String','searchable':True},
        {'name':'content','type':'Edm.String','searchable':True}, {'name':'source','type':'Edm.String','filterable':True},
        {'name':'principals','type':'Collection(Edm.String)','filterable':True,'searchable':False,'retrievable':False}]}
    if dimensions is not None:
        need(type(dimensions) is int and 1<=dimensions<=3072,'Invalid vector dimensions')
        spec['fields'].append({'name':'embedding','type':'Collection(Edm.Single)','searchable':True,'retrievable':False,'dimensions':dimensions,'vectorSearchProfile':'knowledge-hnsw'})
        spec['vectorSearch']={'algorithms':[{'name':'knowledge-algorithm','kind':'hnsw','hnswParameters':{'metric':'cosine'}}],'profiles':[{'name':'knowledge-hnsw','algorithm':'knowledge-algorithm'}]}
    return spec

def vector(values,dimensions):
    need(type(dimensions) is int and 1<=dimensions<=3072 and isinstance(values,list) and len(values)==dimensions and all(type(v) in (float,int) and math.isfinite(v) and abs(v)<=3.4e38 for v in values),'Invalid embedding vector')
    need(any(v!=0 for v in values),'Zero vector cannot use cosine similarity');return values

def attach_embeddings(docs,embed,dimensions):
    # Provider injected by operator after authorization for content processing. No mock model in production.
    return [{**d,'embedding':vector(embed(d['content']),dimensions)} for d in docs]

def query_body(query,verified_principals,*,embedding=None,dimensions=None):
    need(isinstance(query,str) and 0<len(query)<=1000,'Bounded query required')
    body={'search':query,'filter':search_filter(verified_principals),'select':'id,document_id,title,content,source','top':10}
    if embedding is not None:
        body['vectorQueries']=[{'kind':'vector','vector':vector(embedding,dimensions),'fields':'embedding','k':50}];body['vectorFilterMode']='preFilter'
    return body

A='group:11111111-1111-1111-1111-111111111111'
B='group:22222222-2222-2222-2222-222222222222'

def laboratory(destination):
    dest=Path(destination).resolve();need(not dest.exists() and dest.parent.is_dir(),'Fresh destination required');dest.mkdir()
    landing=dest/'landing';landing.mkdir();db=sqlite3.connect(dest/'source.sqlite')
    db.execute('CREATE TABLE knowledge_changes(seq INTEGER PRIMARY KEY,item_id TEXT,title TEXT,content TEXT,principals TEXT,deleted INTEGER)')
    db.executemany('INSERT INTO knowledge_changes VALUES(?,?,?,?,?,?)',[(1,'pump','Pump record','pump pressure inspection',json.dumps([A]),0),(2,'finance','Budget','pump finance restricted',json.dumps([B]),0)])
    db.commit()
    raw=b'Pump maintenance instructions for water equipment.';(landing/'pump.txt').write_bytes(raw)
    share=[{'source':'sharepoint','id':'manual','name':'pump.txt','data':(landing/'pump.txt').read_bytes(),'principals':[A],'deleted':False}]
    database,wm=read_database(db,0);state=apply_changes({},share+database);first=index_documents(state)
    need(len(search_local(first,'pump',[A]))==2 and len(search_local(first,'pump',[B]))==1,'Initial security acceptance failed')
    # Revocation and deletion: remove old permissions from a complete replacement snapshot.
    db.execute('INSERT INTO knowledge_changes VALUES(?,?,?,?,?,?)',(3,'pump','','','[]',1));db.commit()
    changes,wm2=read_database(db,wm);share[0]['principals']=[B];new=apply_changes(state,share+changes);final=index_documents(new)
    replay=index_documents(apply_changes(new,share+changes));need(final==replay,'Replay drift')
    need(not search_local(final,'pump',[A]) and len(search_local(final,'pump',[B]))==2 and len(final)==2,'Revocation/delete acceptance failed')
    db.close();(dest/'documents.json').write_bytes(canonical(final));(dest/'state.json').write_bytes(canonical(new))
    report={'synthetic':True,'cloud_certified':False,'initial_chunks':len(first),'final_chunks':len(final),'initial_watermark':wm,'final_watermark':wm2,'acl_revocation_passed':True,'deletion_passed':True,'replay_passed':True,'index_sha256':digest(canonical(final))}
    (dest/'report.json').write_bytes(canonical(report));return report

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--destination',required=True);a=p.parse_args()
    try: print(json.dumps(laboratory(a.destination),indent=2));return 0
    except (ValueError,OSError,sqlite3.Error) as exc:p.exit(2,str(exc)+'\n')
if __name__=='__main__':raise SystemExit(main())
