import json
from pathlib import Path
import threading
from urllib.request import Request, urlopen
from urllib.error import HTTPError
import pytest
from scripts import control_center as c, project_wizard as w, increment

@pytest.mark.parametrize('cloud,platform,provider',[('aws','glue','github'),('azure','native','azure-devops'),('azure','fabric','existing'),('azure','databricks','github')])
def test_project(tmp_path,cloud,platform,provider):
    p=tmp_path/'custom-folder'; w.initialize(w.ROOT,'test-project',cloud,platform,p,cicd_provider=provider,delivery_mode='enterprise')
    increment.create(p,'INC-001-test','Test')
    d=c.inspect_project(str(p),w.ROOT)
    assert d['devops']['provider']==provider and d['mode']=='enterprise'
    assert d['increments'][0]['gates']['G0']=='not recorded'
    h=c.guide_html(w.ROOT,d)
    assert 'factory=linked.factory' in h and 'disabled=true' in h and 'const linked=' in h
    assert 'custom-folder' in h

def test_discovery(tmp_path):
    p=tmp_path/'discovery'; w.initialize(w.ROOT,'test-project',None,None,p,project_type='migration',cicd_provider='pending')
    d=c.inspect_project(str(p),w.ROOT)
    assert d['project_type']=='migration' and d['selection']['profile'] is None
    assert not d['increments']
    with pytest.raises(ValueError): c.inspect_project(str(w.ROOT),w.ROOT)

def test_http(tmp_path):
    p=tmp_path/'test-project'; w.initialize(w.ROOT,'test-project','aws','glue',p)
    with c.CenterServer(w.Wizard()) as server:
        t=threading.Thread(target=server.serve_forever,daemon=True); t.start()
        try:
            assert b'Engineering Control Center' in urlopen(server.origin).read()
            assert b'Open workspace in Control Center' in urlopen(server.origin+'/project-wizard.html').read()
            def post(token):
                return urlopen(Request(server.origin+'/api/open',data=json.dumps({'path':str(p)}).encode(),headers={'Content-Type':'application/json','Origin':server.origin,'X-Wizard-Token':token}))
            with pytest.raises(HTTPError) as e: post('bad')
            assert e.value.code==403
            d=json.load(post(server.wizard.csrf)); assert d['path']==str(p)
            assert b'const linked=' in urlopen(server.origin+d['guide']).read()
        finally: server.shutdown(); t.join()
