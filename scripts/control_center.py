"""Local RC8 control center. Read-only project dashboard; optional browser wizard; Claude Code Bootstrap is primary."""
import argparse
import hashlib
import hmac
import json
import os
from pathlib import Path
import re
import secrets
import webbrowser
from scripts import project_wizard as w, profile_registry as registry, increment, inception, delivery_mode, devops


def inspect_project(value, factory):
    root = w.local_path(value, source=True)
    from scripts.instance import bound
    child=bound(factory)
    if child is not None:
        w.need(root in (factory,child),'Select this bound instance or its internal project only.')
        root=child
    w.need(root != factory, 'Select an initialized instance or legacy generated workspace.')
    def read(rel):
        p = root / rel
        w.local_path(str(p.parent), source=True)
        w.need(not p.is_symlink() and p.is_file() and not (getattr(p.lstat(),'st_file_attributes',0)&0x400) and p.stat().st_size <= 2_000_000, 'Missing or unsafe record: '+rel)
        return registry._read(root, rel)
    read('config/project-profile.yaml')
    s = registry.config(root)
    w.need(s['workspace'] in ('project','discovery'), 'Select a generated workspace.')
    read('config/delivery-mode.yaml'); read('config/devops.yaml')
    mode = delivery_mode.selected(root)['mode']; d = devops.read(root)
    plan_path = root / inception.PLAN
    kind = read(inception.PLAN).get('project_type') if plan_path.exists() else None
    w.need(kind is None or kind in inception.TYPES, 'Invalid project type')
    rows = []
    base = root / increment.BASE
    if base.exists():
        w.local_path(str(base), source=True)
        for p in sorted(base.iterdir()):
            if not p.is_dir(): continue
            w.need(len(rows)<500, 'Too many increments for dashboard')
            meta = read(f'{increment.BASE}/{p.name}/increment.yaml')
            read(f'{increment.BASE}/{p.name}/gates.yaml'); read(f'{increment.BASE}/{p.name}/stories.yaml')
            wp = increment.workpack(root,p.name)
            gates = increment.records(wp,'gates'); stories = increment.records(wp,'stories')
            rows.append({'id':p.name,'title':str(meta.get('title',''))[:300], 'gates':{g:str(gates.get(g,{}).get('status','not recorded'))[:80] for g in registry.GATES},'stories':list(stories)})
    return {'path':str(root),'factory':str(factory),'selection':s,'mode':mode,'devops':d,'project_type':kind,'increments':rows,'os':'windows' if os.name=='nt' else 'bash','base':str(factory.parent if child is not None else root.parent),'bound':child is not None,'key':hashlib.sha256(str(root).encode()).hexdigest()}

class CenterServer(w.Server):
    def __init__(self,wizard,port=0):
        self.wizard=wizard; self.projects={}
        # Bind exactly as the original wizard, with our extended handler.
        from http.server import ThreadingHTTPServer
        ThreadingHTTPServer.__init__(self,('127.0.0.1',port),CenterHandler)
        self.origin=f'http://127.0.0.1:{self.server_port}'; self.host=f'127.0.0.1:{self.server_port}'

class CenterHandler(w.Handler):
    def do_GET(self):
        if not self.trusted_host(): return self.fail(403,'Invalid local host')
        if self.path=='/':
            nonce=secrets.token_urlsafe(24)
            html=(self.server.wizard.root/'engineering-control-center.html').read_text(encoding='utf-8').replace('__WIZARD_CSRF__',self.server.wizard.csrf).replace('__WIZARD_NONCE__',nonce)
            return self.send(200,html.encode(),'text/html; charset=utf-8',nonce)
        if self.path=='/project-wizard.html':
            nonce=secrets.token_urlsafe(24)
            html=(self.server.wizard.root/'project-wizard.html').read_text(encoding='utf-8').replace('__WIZARD_CSRF__',self.server.wizard.csrf).replace('__WIZARD_NONCE__',nonce)
            html=html.replace('step(3);}',"step(3);const link=document.createElement('a');link.href='/';link.textContent='Open workspace in Control Center';link.onclick=()=>sessionStorage.setItem('dea-center-path',r.destination);$('result').append(link);}")
            return self.send(200,html.encode(),'text/html; charset=utf-8',nonce)
        if self.path.startswith('/guide/'):
            token=self.path[7:]; path=self.server.projects.get(token)
            if not path: return self.fail(404,'Open the project again in Control Center.')
            try: data=inspect_project(path,self.server.wizard.root)
            except Exception: return self.fail(400,'Project records unavailable or invalid.')
            html=guide_html(self.server.wizard.root,data)
            nonce=secrets.token_urlsafe(24)
            html=re.sub(r'<script(?=[ >])',f'<script nonce="{nonce}"',html)
            raw=html.encode(); self.send_response(200)
            for k,v in {'Content-Type':'text/html; charset=utf-8','Content-Length':str(len(raw)),'Cache-Control':'no-store','X-Content-Type-Options':'nosniff','X-Frame-Options':'DENY','Referrer-Policy':'no-referrer','Content-Security-Policy':f"default-src 'none'; script-src 'nonce-{nonce}'; style-src 'unsafe-inline'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'"}.items(): self.send_header(k,v)
            self.end_headers(); self.wfile.write(raw); return
        return super().do_GET()
    def do_POST(self):
        if self.path!='/api/open': return super().do_POST()
        if not self.trusted_host() or self.headers.get_all('Origin')!=[self.server.origin] or not hmac.compare_digest(self.headers.get('X-Wizard-Token',''),self.server.wizard.csrf): return self.fail(403,'Local browser authorization failed')
        try:
            w.need(self.headers.get_content_type()=='application/json' and not self.headers.get('Transfer-Encoding'),'JSON required')
            n=int(self.headers.get('Content-Length','0')); w.need(0<n<=w.MAX_BODY,'Invalid request size')
            body=json.loads(self.rfile.read(n),object_pairs_hook=w.unique_pairs); w.need(isinstance(body,dict) and set(body)=={'path'},'Expected path')
            data=inspect_project(w.field(body,'path'),self.server.wizard.root)
            with self.server.wizard.lock:
                token=secrets.token_urlsafe(24); self.server.projects[token]=data['path']
                if len(self.server.projects)>100: self.server.projects.pop(next(iter(self.server.projects)))
            return self.send(200,data|{'guide':'/guide/'+token})
        except Exception as exc: return self.fail(400,str(exc)[:500])


def guide_html(factory,data):
    s=data['selection']; cfg={'name':s['project'],'route':'neutral' if s['workspace']=='discovery' else 'direct','type':data['project_type'] or 'greenfield','profile':s['profile'] or 'all','mode':data['mode'],'provider':data['devops']['provider'],'infrastructure':data['devops']['infrastructure'],'delivery':data['devops']['delivery'],'os':data['os'],'base':data['base'],'inc':'','story':''}
    payload=json.dumps({'cfg':cfg,'path':data['path'],'factory':data['factory'],'key':data['key'],'kindKnown':data['project_type'] is not None,'workspace':s['workspace'],'bound':data.get('bound',False)},ensure_ascii=True).replace('<','\\u003c')
    html=(factory/'Data_Engineering_Accelerator_RC9_Guia_Interactiva.html').read_text(encoding='utf-8')
    html=html.replace("const sections=",'const linked='+payload+'; const sections=',1).replace("const key='dea-rc9-field-guide-v1'","const key='dea-rc9-'+linked.key",1)
    html=html.replace('let cfg={...defaults,...saved.cfg};','let cfg={...defaults,...linked.cfg};',1)
    # The revised conversational guide no longer generates routine CLI paths.
    legacy_paths="factory=join('data-engineering-accelerator'),disc=factory+sep+cfg.name,impl=disc"
    if legacy_paths in html:
        html=html.replace(legacy_paths,"factory=linked.factory,disc=linked.path,impl=linked.path",1)
    else:
        html=html.replace('function commands(){const name=', 'function commands(){const factory=linked.factory,disc=linked.path;const name=',1)
        html=html.replace("story=cfg.story;let out='';", "story=cfg.story;let out='<p>Instancia / Factory: '+esc(factory)+' · Proyecto: '+esc(disc)+'</p>';",1)
    html=html.replace("bad.push('base');","void 0;",1)
    # Keep project selectors read-only; increment/story remain optional navigation inputs.
    html=html.replace('cfg=n;save();','cfg={...linked.cfg,inc:n.inc,story:n.story};save();',1)
    html=html.replace('fill();render(active,false);\n</script>',"fill();render(active,false);for(const f of fields.filter(x=>!['inc','story'].includes(x)))$(f).disabled=true; $('projectError').textContent='Proyecto conectado. Configuración de solo lectura. '+(linked.kindKnown?'':'Tipo no registrado: Greenfield se usa solo como filtro de consulta.');\n</script>",1)
    html=html.replace('Configura tu recorrido','Proyecto conectado · recorrido',1).replace('Elige el escenario y genera comandos con tus propios identificadores. No se conectará a tu proyecto ni ejecutará ningún comando. No introduzcas datos de cliente, tokens ni credenciales.','Configuración cargada desde el proyecto. Los comandos son ejemplos para revisión humana; no se ejecutan. Las rutas de futuros destinos son sugerencias. Regresa al Control Center para actualizar.',1)
    return html


def main():
    p=argparse.ArgumentParser(); p.add_argument('--port',type=int,default=0); p.add_argument('--no-browser',action='store_true'); a=p.parse_args()
    with CenterServer(w.Wizard(),a.port) as server:
        print('Engineering Control Center: '+server.origin+' — Ctrl+C to stop',flush=True)
        if not a.no_browser: webbrowser.open(server.origin)
        try: server.serve_forever()
        except KeyboardInterrupt: pass

if __name__=='__main__': main()
