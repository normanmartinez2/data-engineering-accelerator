"""Read-only Graph reference transport. Human/operator token from external identity; no token logging.
Explicit approved drive and download host; no automatic redirects with Authorization.
"""
from urllib.request import Request, build_opener, HTTPRedirectHandler
from urllib.error import HTTPError
from urllib.parse import urlsplit, quote
import json
from scripts.knowledge_foundation import graph_delta, MAX_BYTES, need

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):return None

class GraphSource:
    def __init__(self, token, drive, download_host, *, opener=None):
        need(isinstance(token,str) and token and '\n' not in token and '\r' not in token,'External Graph token required')
        import re
        need(bool(re.fullmatch(r'[A-Za-z0-9!_.-]{1,256}',drive)),'Invalid drive ID')
        need(bool(re.fullmatch(r'[a-z0-9-]+\.sharepoint\.com',download_host)),'Explicit tenant SharePoint download host required')
        self._token=token;self.drive=drive;self.host=download_host;self.opener=opener or build_opener(NoRedirect())
    def _read(self,url,auth,limit):
        try:
            with self.opener.open(Request(url,headers={'Authorization':'Bearer '+self._token} if auth else {}),timeout=30) as r:
                raw=r.read(limit+1);need(len(raw)<=limit,'Graph response exceeds bound');return raw
        except HTTPError as exc:
            if auth and exc.code==302:
                location=exc.headers.get('Location','');p=urlsplit(location)
                need(p.scheme=='https' and p.netloc==self.host and not p.fragment,'Unapproved download redirect');return self._read(location,False,limit)
            raise ValueError(f'Graph request failed HTTP {exc.code}; no cursor committed') from None
    def delta(self,cursor=None):
        return graph_delta(self.drive,lambda url:json.loads(self._read(url,True,MAX_BYTES)),cursor)
    def content(self,item_id):
        need(isinstance(item_id,str) and 0<len(item_id)<=512 and item_id not in ('.','..'),'Invalid item ID')
        url=f'https://graph.microsoft.com/v1.0/drives/{quote(self.drive,safe="!")}/items/{quote(item_id,safe="")}/content'
        return self._read(url,True,MAX_BYTES)
