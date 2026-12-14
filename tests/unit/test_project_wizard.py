"""Exercise the local HTTP API with real RC4 files; no cloud requests."""
import json
from pathlib import Path
import threading
from urllib.request import Request, urlopen
from urllib.error import HTTPError
import pytest
from scripts import profile_registry as registry, inception
from scripts.project_wizard import Wizard, Server
from scripts.increment import graph
from test_rc4_inception import proposed, review

ROOT=Path(__file__).resolve().parents[2]

@pytest.fixture
def api():
    wizard=Wizard(ROOT)
    with Server(wizard) as server:
        thread=threading.Thread(target=server.serve_forever,daemon=True);thread.start()
        def request(path, data=None, headers=None):
            hs={'Origin':server.origin,'X-Wizard-Token':wizard.csrf,'Content-Type':'application/json'}
            if headers:hs.update(headers)
            req=Request(server.origin+path, data=None if data is None else json.dumps(data).encode(),headers=hs)
            try:
                with urlopen(req,timeout=30) as resp:
                    return resp.status,json.loads(resp.read()) if path!='/' else resp.read()
            except HTTPError as exc:
                return exc.code,json.loads(exc.read())
        try:yield request
        finally:server.shutdown();thread.join()


def neutral(dest, kind='greenfield'):
    return {'operation':'discovery','name':'mining-demo','destination':str(dest),'delivery_mode':'standard','project_type':kind,'client':'Test client','description':'Synthetic exploration\nSecond line.'}


def preview(api,req):
    code,p=api('/api/preview',req);assert code==200,p;return p


def create(api,p,confirmed=True):
    return api('/api/create',{'request':p['request'],'confirmation':p['confirmation'],'confirmed':confirmed})


def test_options_and_static_access(api):
    code,options=api('/api/options');assert code==200
    assert {p['id'] for p in options['profiles']}==set(registry.PROFILE_IDS)
    assert api('/')[0]==200
    assert api('/config/security-policy.json')[0]==404
    assert api('/api/options',headers={'Host':'evil.test'})[0]==403

@pytest.mark.parametrize('kind',inception.TYPES)
def test_neutral(api,tmp_path,kind):
    dest=tmp_path/'discovery';p=preview(api,neutral(dest,kind));assert not dest.exists()
    assert create(api,p,False)[0]==400 and not dest.exists()
    code,r=create(api,p);assert code==200,r
    assert registry.config(dest)['workspace']=='discovery' and not graph(dest)
    doc=inception.read(dest,inception.PLAN)
    assert (doc['project_type'],doc['client'],doc['description'])==(kind,'Test client','Synthetic exploration\nSecond line.')
    assert not (dest/'project-wizard.html').exists() and not (dest/'infrastructure').exists()
    assert create(api,p)[0]==400

@pytest.mark.parametrize('profile',registry.PROFILE_IDS)
def test_direct(api,tmp_path,profile):
    dest=tmp_path/'implementation';p=preview(api,{'operation':'direct','name':'mining-demo','delivery_mode':'enterprise','profile':profile,'destination':str(dest)})
    assert not dest.exists();code,r=create(api,p);assert code==200,r
    assert registry.validate_workspace(dest,expected=profile)['id']==profile
    assert registry.available_ids(dest)==(profile,) and not graph(dest) and not (dest/'project-wizard.html').exists()

@pytest.mark.parametrize('profile',registry.PROFILE_IDS)
def test_activation(api,tmp_path,profile):
    source=tmp_path/'discovery';assert create(api,preview(api,neutral(source)))[0]==200
    proposed(source,profile);dest=tmp_path/'implementation';req={'operation':'activate','source':str(source),'destination':str(dest)}
    assert api('/api/preview',req)[0]==400
    review(source);before=inception.snapshot(source);p=preview(api,req);assert not dest.exists()
    code,r=create(api,p);assert code==200,r
    assert registry.config(dest)['profile']==profile and inception.snapshot(source)==before
    assert set(graph(dest))=={'INC-001-production','INC-002-equipment'}
    assert inception.read(dest,'docs/project/increments/INC-001-production/gates.yaml')=={'gates':[]}


def test_stale_review_and_changed_request(api,tmp_path):
    source=tmp_path/'discovery';assert create(api,preview(api,neutral(source)))[0]==200
    proposed(source);review(source);dest=tmp_path/'implementation';p=preview(api,{'operation':'activate','source':str(source),'destination':str(dest)})
    (source/'docs/discovery/inputs/client-brief.md').write_text('Modified')
    assert create(api,p)[0]==400 and not dest.exists()
    p=preview(api,neutral(tmp_path/'new'));p['request']['destination']=str(dest)
    assert create(api,p)[0]==400 and not dest.exists()


def test_reject_unsafe_requests(api,tmp_path):
    dest=tmp_path/'out';req=neutral(dest)
    for h in ({'Origin':'https://evil.test'},{'X-Wizard-Token':'wrong'},{'Host':'evil.test'}):assert api('/api/preview',req,h)[0]==403
    for change in ({'destination':'relative/path'},{'destination':str(ROOT/'nested')},{'name':'../escape'},{'operation':'shell'},{'unexpected':'field'}):
        assert api('/api/preview',req|change)[0]==400
    assert not dest.exists();dest.mkdir();(dest/'marker').write_text('keep')
    assert api('/api/preview',req)[0]==400 and (dest/'marker').read_text()=='keep'
    assert api('/api/create',{'request':neutral(tmp_path/'other'),'confirmation':'x'*64,'confirmed':True})[0]==400
