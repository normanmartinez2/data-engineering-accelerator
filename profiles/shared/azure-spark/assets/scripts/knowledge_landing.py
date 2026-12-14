"""Content-addressed raw landing adapter for an approved DEV ADLS account.
Use an externally obtained Azure Storage token in a separate operator identity.
No automatic publication and no customer payloads in logs.
"""
from datetime import datetime, timezone
from email.utils import format_datetime
from urllib.request import build_opener, Request, HTTPRedirectHandler
from urllib.error import HTTPError
import re
from scripts.knowledge_foundation import digest, key, need, MAX_BYTES

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None

def put_raw(account,source,item_id,data,request):
    need(bool(re.fullmatch(r'dea[a-z0-9]{3,18}dev',account)),'Dedicated approved DEV account required')
    need(source in ('sharepoint','database') and isinstance(item_id,str) and 0<len(item_id)<=512,'Invalid source identity')
    need(isinstance(data,bytes) and 0<len(data)<=MAX_BYTES,'Invalid payload')
    sha=digest(data);path=f'knowledge/{source}/{key(source,item_id)}/{sha}'
    url=f'https://{account}.blob.core.windows.net/landing/{path}'
    headers={'x-ms-blob-type':'BlockBlob','x-ms-version':'2023-11-03','x-ms-date':format_datetime(datetime.now(timezone.utc),usegmt=True),'x-ms-meta-sha256':sha,'If-None-Match':'*','Content-Type':'application/octet-stream'}
    # A conflict is not proof of correct existing contents; verify bytes before treating as replay.
    status=request('PUT',url,data,headers)
    need(status==201,'Landing publication not confirmed; inspect existing blob independently')
    return {'path':path,'sha256':sha,'length':len(data)}

def transport(token):
    need(isinstance(token,str) and bool(token) and '\n' not in token and '\r' not in token,'External Storage token required');opener=build_opener(NoRedirect())
    def call(method,url,data,headers):
        try:
            with opener.open(Request(url,method=method,data=data,headers={'Authorization':'Bearer '+token,**headers}),timeout=60) as response:return response.status
        except HTTPError as exc:return exc.code
    return call
