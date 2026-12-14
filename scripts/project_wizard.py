"""Human-operated local browser UI for the RC9 legacy initializer and profile activation.
No shell commands, cloud credentials, uploads, or approval-writing endpoints.
"""
from __future__ import annotations

import argparse
import hashlib
import hmac
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import secrets
import sys
import threading
import webbrowser

from scripts import profile_registry as registry
from scripts import inception
from scripts.init_project import initialize
from scripts.activate_profile import activate

ROOT = Path(__file__).resolve().parents[1]
MAX_BODY = 24 * 1024
MODES = ('lightweight', 'standard', 'enterprise')
PROFILES = {v: k for k, v in registry.SELECTIONS.items()}
LABELS = {'aws-glue': 'AWS Glue', 'azure-databricks': 'Azure Databricks',
          'azure-fabric': 'Microsoft Fabric', 'azure-native': 'Azure Native'}


def need(ok, message):
    if not ok:
        raise ValueError(message)


def field(data, key, limit=4096, optional=False, multiline=False):
    value = data.get(key)
    need(isinstance(value, str) and len(value) <= limit, f'Invalid {key}.')
    need(not any(ord(c) < 32 and (not multiline or c not in '\n\r\t') for c in value), f'Invalid control character in {key}.')
    value = value.strip()
    need(optional or value, f'{key} is required.')
    return value


def local_path(value, *, source=False):
    # The browser does not browse arbitrary local files. Only typed absolute local paths are accepted.
    need(not value.startswith(('\\\\', '//')), 'Network and device paths are not supported. Use a local absolute path.')
    raw = Path(value).expanduser()
    need(raw.is_absolute() and '..' not in raw.parts, 'Use an absolute local path without parent traversal (..).')
    for component in (raw, *raw.parents):
        need(not component.is_symlink() and not getattr(component, 'is_junction', lambda: False)(),
             'Symbolic links and junctions are not supported. Enter the physical local path.')
        # Python 3.11 Windows lacks is_junction(). Reject reparse points as well.
        try:
            stat = component.lstat()
        except FileNotFoundError:
            continue
        need(not (getattr(stat, 'st_file_attributes', 0) & 0x400), 'Windows reparse points are not supported.')
    path = raw.resolve()
    if source:
        need(path.is_dir(), 'Discovery source must be an existing directory.')
    else:
        need(not path.exists() and path.parent.is_dir(), 'Destination must be new; its parent directory must already exist.')
    return path


def canonical(data):
    return json.dumps(data, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode('utf-8')


class Wizard:
    def __init__(self, root=ROOT):
        self.root = Path(root).resolve()
        need(registry.config(self.root)['workspace'] == 'factory', 'Run this wizard from the RC9 legacy factory only.')
        registry.validate_workspace(self.root)
        self.key = secrets.token_bytes(32)
        self.csrf = secrets.token_urlsafe(32)
        self.lock = threading.Lock()

    def options(self):
        return {'factory': str(self.root), 'default_parent': str(self.root.parent), 'profiles': [
            {'id': p, 'label': LABELS[p], 'cloud': PROFILES[p][0], 'platform': PROFILES[p][1],
             'runtime': registry.describe(self.root, p)['runtime']} for p in PROFILES],
            'project_types': list(inception.TYPES), 'delivery_modes': list(MODES)}

    def normalize(self, data):
        from scripts.instance import bound
        need(bound(self.root) is None,'Instance already bound; use scripts.instance from the outer workspace')
        need(isinstance(data, dict), 'Request must be an object.')
        op = field(data, 'operation', 20)
        keys = {'discovery': {'operation','name','delivery_mode','project_type','client','description','destination'},
                'direct': {'operation','name','delivery_mode','profile','destination'},
                'activate': {'operation','source','destination'}}
        extra={'cicd_provider','infrastructure_strategy','delivery_strategy'} if op!='activate' else set()
        need(op in keys and keys[op]<=set(data)<=keys[op]|extra, 'Invalid operation or unexpected fields.')
        result = {'operation': op, 'destination': str(local_path(field(data, 'destination')))}
        if op == 'activate':
            result['source'] = str(local_path(field(data, 'source'), source=True))
        else:
            result['name'] = registry.project_name(field(data, 'name', 63))
            mode = field(data, 'delivery_mode', 20)
            need(mode in MODES, 'Invalid delivery mode.')
            result['delivery_mode'] = mode
            from scripts.devops import configuration
            dc=configuration(data.get('cicd_provider','github'),data.get('infrastructure_strategy','terraform'),data.get('delivery_strategy','controlled'))
            need(op=='discovery' or dc['provider']!='pending','Select CI/CD provider for implementation')
            result.update(cicd_provider=dc['provider'],infrastructure_strategy=dc['infrastructure'],delivery_strategy=dc['delivery'])
            if op == 'direct':
                p = field(data, 'profile', 40)
                need(p in PROFILES, 'Choose a supported technology profile.')
                result['profile'] = p
            else:
                kind = field(data, 'project_type', 30)
                need(kind in inception.TYPES, 'Invalid project type.')
                result.update(project_type=kind, client=field(data, 'client', 200, optional=True),
                              description=field(data, 'description', 6000, optional=True, multiline=True))
        return result

    def run(self, data, dry_run):
        dest = Path(data['destination'])
        op = data['operation']
        if op == 'activate':
            return activate(self.root, Path(data['source']), dest, dry_run=dry_run)
        kwargs = {k:data[k] for k in ('delivery_mode','cicd_provider','infrastructure_strategy','delivery_strategy')} | {'dry_run':dry_run}
        if op == 'discovery':
            kwargs.update({k: data[k] for k in ('project_type','client','description')})
            cloud, platform = None, None
        else:
            cloud, platform = PROFILES[data['profile']]
        return initialize(self.root, data['name'], cloud, platform, dest, **kwargs)

    def sign(self, data, plan):
        return hmac.new(self.key, canonical({'request': data, 'plan': plan}), hashlib.sha256).hexdigest()

    def preview(self, raw):
        with self.lock:
            data = self.normalize(raw)
            plan = self.run(data, True)
            return {'request': data, 'plan': plan, 'confirmation': self.sign(data, plan)}

    def create(self, body):
        need(isinstance(body, dict) and set(body) == {'request','confirmation','confirmed'}, 'Invalid confirmation request.')
        need(body['confirmed'] is True, 'Explicit human confirmation is required.')
        with self.lock:
            data = self.normalize(body['request'])
            plan = self.run(data, True)
            token = body['confirmation']
            need(isinstance(token, str) and len(token) == 64 and hmac.compare_digest(token, self.sign(data, plan)),
                 'Preview is missing or stale. Review the current plan again.')
            result = self.run(data, False)
            # Native functions reserve a new destination. Do not retry or remove a partially created directory.
            return {'result': result, 'next': 'discovery' if data['operation'] == 'discovery' else 'implementation'}


def unique_pairs(pairs):
    obj = {}
    for k, v in pairs:
        need(k not in obj, 'Duplicate JSON field.')
        obj[k] = v
    return obj


class Server(ThreadingHTTPServer):
    daemon_threads = True
    def __init__(self, wizard, port=0):
        self.wizard = wizard
        super().__init__(('127.0.0.1', port), Handler)
        self.origin = f'http://127.0.0.1:{self.server_port}'
        self.host = f'127.0.0.1:{self.server_port}'


class Handler(BaseHTTPRequestHandler):
    server_version = 'DEA-Wizard'
    sys_version = ''

    def setup(self):
        super().setup()
        self.connection.settimeout(30)

    def log_message(self, fmt, *args):
        # Never log client aliases, descriptions, paths or tokens.
        pass

    def send(self, code, payload, kind='application/json; charset=utf-8', nonce=None):
        raw = payload if isinstance(payload, bytes) else canonical(payload)
        self.send_response(code)
        self.send_header('Content-Type', kind)
        self.send_header('Content-Length', str(len(raw)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('X-Frame-Options', 'DENY')
        self.send_header('Referrer-Policy', 'no-referrer')
        self.send_header('Cross-Origin-Resource-Policy', 'same-origin')
        self.send_header('Content-Security-Policy', "default-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'; connect-src 'self'; style-src 'nonce-" + (nonce or '') + "'; script-src 'nonce-" + (nonce or '') + "'")
        self.end_headers()
        self.wfile.write(raw)

    def fail(self, code, message):
        self.send(code, {'error': message})

    def trusted_host(self):
        return self.headers.get_all('Host') == [self.server.host]

    def do_GET(self):
        if not self.trusted_host():
            return self.fail(403, 'Invalid local host.')
        if self.path in ('/', '/project-wizard.html'):
            nonce = secrets.token_urlsafe(24)
            html = (self.server.wizard.root/'project-wizard.html').read_text(encoding='utf-8')
            html = html.replace('__WIZARD_CSRF__', self.server.wizard.csrf).replace('__WIZARD_NONCE__', nonce)
            return self.send(200, html.encode('utf-8'), 'text/html; charset=utf-8', nonce)
        if self.path == '/api/options':
            return self.send(200, self.server.wizard.options())
        return self.fail(404, 'Not found.')

    def do_POST(self):
        w = self.server.wizard
        if (not self.trusted_host() or self.headers.get_all('Origin') != [self.server.origin]
                or not hmac.compare_digest(self.headers.get('X-Wizard-Token', ''), w.csrf)):
            return self.fail(403, 'Local browser authorization failed. Reload the wizard.')
        if self.path not in ('/api/preview','/api/create'):
            return self.fail(404, 'Not found.')
        if self.headers.get_content_type() != 'application/json' or self.headers.get('Transfer-Encoding'):
            return self.fail(415, 'Only JSON requests are accepted.')
        try:
            length = int(self.headers.get('Content-Length', '-1'))
            need(0 < length <= MAX_BODY, 'Request is empty or too large.')
            data = json.loads(self.rfile.read(length).decode('utf-8'), object_pairs_hook=unique_pairs)
            output = w.preview(data) if self.path == '/api/preview' else w.create(data)
            return self.send(200, output)
        except (ValueError, OSError, KeyError, TypeError) as exc:
            return self.fail(400, str(exc)[:1500] + (' Review the destination before retrying; a failed write may leave an incomplete folder.' if self.path == '/api/create' else ''))
        except Exception:
            return self.fail(500, 'Unexpected local error. Review the destination before retrying. No automatic cleanup was attempted.')


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=0, help='Local port; 0 selects a free port.')
    parser.add_argument('--no-browser', action='store_true')
    args = parser.parse_args(argv)
    try:
        with Server(Wizard(), args.port) as server:
            url = server.origin + '/'
            print(f'Project Setup Wizard is running at {url}\nKeep this window open. Press Ctrl+C to stop.\nNo cloud operations are performed.', flush=True)
            if not args.no_browser:
                try:
                    webbrowser.open(url)
                except Exception:
                    print('Open the displayed URL manually.', flush=True)
            server.serve_forever()
    except KeyboardInterrupt:
        return 0
    except (ValueError, OSError) as exc:
        print(f'Wizard blocked: {exc}', file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
