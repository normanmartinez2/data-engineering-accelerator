import json
from pathlib import Path
import sqlite3
import io
import zipfile
import pytest
from scripts import knowledge_foundation as k, knowledge_publish as release
from scripts.graph_source import GraphSource

REV='a'*40

def test_local_lab(tmp_path):
    dest=tmp_path/'lab';report=k.laboratory(dest)
    assert report['initial_chunks']==3 and report['final_chunks']==2 and report['final_watermark']==3
    assert report['acl_revocation_passed'] and report['replay_passed']
    assert sqlite3.connect(dest/'source.sqlite').execute('select count(*) from knowledge_changes').fetchone()==(3,)
    docs=json.loads((dest/'documents.json').read_bytes())
    assert {d['title'] for d in docs}=={'Budget.txt','pump.txt'}
    assert all(d['principals']==[k.B] for d in docs)
    assert not k.search_local(docs,'pump',[k.A])
    assert len(k.search_local(docs,'pump',[k.B]))==2

@pytest.mark.parametrize('bad',[[],['all'],['group:bad'],['group:11111111-1111-1111-1111-111111111111\' or true']])
def test_reject_acl(bad):
    with pytest.raises(ValueError):k.acl(bad)

def test_docx():
    buf=io.BytesIO()
    with zipfile.ZipFile(buf,'w') as z:z.writestr('word/document.xml','<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"><w:p><w:r><w:t>pump guide</w:t></w:r></w:p></w:document>')
    assert k.extract('guide.docx',buf.getvalue())=='pump guide'
    with pytest.raises(ValueError):k.extract('guide.pdf',b'not supported')

def test_graph_delta():
    base='https://graph.microsoft.com/v1.0/drives/drive/root/delta';p2=base+'?page=2';cursor=base+'?token=done'
    calls=[]
    def get(url):
        calls.append(url)
        if url==base:return {'value':[{'id':'one','file':{}}],'@odata.nextLink':p2}
        return {'value':[{'id':'one','deleted':{}},{'id':'two','file':{}}],'@odata.deltaLink':cursor}
    items,next_=k.graph_delta('drive',get);assert items==[{'id':'one','deleted':{}},{'id':'two','file':{}}] and next_==cursor and calls==[base,p2]
    with pytest.raises(ValueError):k.graph_delta('drive',lambda _: {'value':[],'@odata.nextLink':'https://evil.example/x'})
    with pytest.raises(ValueError):k.graph_delta('drive',lambda _: {'value':[],'@odata.nextLink':base})

def test_graph_scope():
    with pytest.raises(ValueError):GraphSource('token','drive','evil.example')
    with pytest.raises(ValueError):GraphSource('token','../bad','tenant.sharepoint.com')

def test_atomic_state():
    old={'x':{'value':1}}
    with pytest.raises(ValueError):k.apply_changes(old,[{'source':'sharepoint','id':'bad','deleted':False,'principals':[],'name':'a.txt','data':b'abc'}])
    assert old=={'x':{'value':1}}

def test_chunk_overlap():
    assert list(k.chunks('abcdefghij',4,1))==['abcd','defg','ghij']
    assert "search.in" in k.search_filter([k.A])

def test_release_manifest_and_simulated_publish(tmp_path):
    dest=tmp_path/'release';m=release.prepare(dest,REV);idx,docs=release.validate(dest,REV)
    assert idx['name']=='dea-dev-'+REV and m['synthetic']
    calls=[]
    def send(method,url,body,headers):
        calls.append((method,url,headers))
        if method=='PUT':return {}
        if '/docs/index?' in url:return {'value':[{'key':d['id'],'status':True} for d in body['value']]}
        if k.A in body.get('filter',''):return {'value':[]}
        return {'value':[{'id':d['id']} for d in docs['value']]}
    assert release.publish(dest,REV,'dea-demo-dev',send)['uploaded']==2
    assert calls[0][2]=={'If-None-Match':'*'} and len(calls)==5
    with pytest.raises(ValueError):release.publish(dest,REV,'dea-demo-prod',send)
    with pytest.raises(ValueError):release.publish(dest,REV,'dea-demo-dev',lambda *a: {})
    (dest/'upload.json').write_text('{}')
    with pytest.raises(ValueError):release.validate(dest,REV)


def test_vector_contract():
    spec=k.index_definition('dea-dev-example',3);assert spec['fields'][-1]['dimensions']==3
    docs=k.attach_embeddings([{'content':'pump'}],lambda _: [1.,0.,.5],3);assert docs[0]['embedding']==[1.,0.,.5]
    query=k.query_body('pump',[k.A],embedding=[1.,0.,.5],dimensions=3);assert query['vectorFilterMode']=='preFilter' and k.A in query['filter']
    with pytest.raises(ValueError):k.vector([float('nan'),0,1],3)
    with pytest.raises(ValueError):k.vector([0,0,0],3)

def test_raw_landing():
    from scripts.knowledge_landing import put_raw
    calls=[]
    def transport(method,url,data,headers):
        calls.append((method,url,data,headers));return 201
    a=put_raw('deatestdev','sharepoint','item/one',b'abc',transport)
    assert calls[0][3]['If-None-Match']=='*' and a['sha256']==k.digest(b'abc') and 'item/one' not in a['path']
    with pytest.raises(ValueError):put_raw('deatestprod','sharepoint','item',b'abc',transport)
    with pytest.raises(ValueError):put_raw('deatestdev','sharepoint','item',b'abc',lambda *a:412)
