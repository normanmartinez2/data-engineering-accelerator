"""Operator-only synthetic DEV Search delivery. New index, never mutate an existing index.
Uses Azure CLI identity in isolated approved CI/operator shell. No customer data supported by this lab.
"""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
from urllib.request import Request, build_opener, HTTPRedirectHandler
from urllib.error import HTTPError
from scripts.knowledge_foundation import API_VERSION, canonical, digest, index_definition, need, acl, laboratory, query_body, A, B

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None

def prepare(destination,revision):
    need(bool(re.fullmatch(r'[a-f0-9]{40}',revision)),'Full Git commit SHA required')
    dest=Path(destination);result=laboratory(dest)
    name='dea-dev-'+revision
    definition=index_definition(name);docs=json.loads((dest/'documents.json').read_bytes())
    # Only synthetic lab outputs. Explicit full replacement index per revision; no alias switch.
    (dest/'index.json').write_bytes(canonical(definition));(dest/'upload.json').write_bytes(canonical({'value':[{'@search.action':'upload',**d} for d in docs]}))
    manifest={'revision':revision,'synthetic':True,'target':'dev','files':{n:digest((dest/n).read_bytes()) for n in ('index.json','upload.json','report.json')}}
    (dest/'release.json').write_bytes(canonical(manifest));return manifest

def validate(directory,revision):
    d=Path(directory);manifest=json.loads((d/'release.json').read_bytes())
    need(manifest.get('revision')==revision and manifest.get('synthetic') is True and manifest.get('target')=='dev','Release binding mismatch')
    need(bool(re.fullmatch(r'[a-f0-9]{40}',revision)),'Invalid revision')
    expected={'index.json','upload.json','report.json'};need(set(manifest['files'])==expected,'Invalid manifest')
    for name in expected:
        p=d/name;need(p.is_file() and not p.is_symlink() and p.stat().st_size<=12*1024*1024 and digest(p.read_bytes())==manifest['files'][name],f'Artifact mismatch: {name}')
    # Recompute synthetic output independently of supplied manifest (not an authenticity signature).
    import tempfile
    with tempfile.TemporaryDirectory() as t:
        ref=Path(t)/'reference';prepare(ref,revision)
        for name in expected:need((ref/name).read_bytes()==(d/name).read_bytes(),'Synthetic reference changed: '+name)
    return json.loads((d/'index.json').read_bytes()),json.loads((d/'upload.json').read_bytes())

def publish(directory,revision,service,request):
    need(bool(re.fullmatch(r'dea-[a-z0-9-]{2,40}-dev',service)),'Dedicated approved DEV search service required')
    index,docs=validate(directory,revision);base=f'https://{service}.search.windows.net/indexes/{index["name"]}';q='?api-version='+API_VERSION
    request('PUT',base+q,index,{'If-None-Match':'*'})
    result=request('POST',base+'/docs/index'+q,docs,{})
    expected={d['id'] for d in docs['value']};items=result.get('value',[])
    need(len(items)==len(expected) and {i.get('key') for i in items}==expected and all(i.get('status') is True for i in items),'Index upload incomplete: do not activate index')
    # This is an administrative verification, not end-user auth enforcement.
    result=request('POST',base+'/docs/search'+q,{'search':'*','select':'id','top':1000},{})
    need({i.get('id') for i in result.get('value',[])}==expected,'Search visibility incomplete; wait/inspect manually, no alias switch')
    for principal,allowed in ((A,set()),(B,expected)):
        result=request('POST',base+'/docs/search'+q,query_body('pump',[principal]),{})
        need({i.get('id') for i in result.get('value',[])}==allowed,'Synthetic permission-filter search mismatch')
    return {'revision':revision,'service':service,'index':index['name'],'uploaded':len(expected),'synthetic':True,'alias_switched':False,'synthetic_permission_filter_checked':True,'customer_authorization_certified':False}

def transport(token):
    opener=build_opener(NoRedirect())
    def call(method,url,body,headers):
        try:
            with opener.open(Request(url,data=canonical(body),method=method,headers={'Authorization':'Bearer '+token,'Content-Type':'application/json',**headers}),timeout=60) as response:
                raw=response.read(12*1024*1024+1);need(len(raw)<=12*1024*1024,'Response exceeds limit');return json.loads(raw) if raw else {}
        except HTTPError as e:raise ValueError(f'Search HTTP {e.code}; inspect target independently, never retry blindly') from None
    return call

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('action',choices=['prepare','validate','publish']);p.add_argument('--directory',required=True);p.add_argument('--revision',required=True);p.add_argument('--service');p.add_argument('--confirm-dev',action='store_true');a=p.parse_args()
    try:
        if a.action=='prepare':result=prepare(a.directory,a.revision)
        elif a.action=='validate':validate(a.directory,a.revision);result={'validated':True}
        else:
            need(a.confirm_dev and a.service,'Explicit authorized DEV confirmation and service required')
            validate(a.directory,a.revision)
            token=subprocess.run(['az','account','get-access-token','--resource','https://search.azure.com','--query','accessToken','-o','tsv'],capture_output=True,text=True,check=True,timeout=60).stdout.strip()
            need(bool(token),'Azure CLI identity required');result=publish(a.directory,a.revision,a.service,transport(token))
        print(json.dumps(result,indent=2));return 0
    except (ValueError,OSError,subprocess.SubprocessError) as exc:p.exit(2,f'Knowledge release blocked: {type(exc).__name__}: {exc if isinstance(exc,ValueError) else "operator dependency failure"}\n')
if __name__=='__main__':raise SystemExit(main())
