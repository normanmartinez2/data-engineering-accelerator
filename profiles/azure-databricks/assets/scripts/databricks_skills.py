"""Human-only import of explicitly reviewed official Databricks skill files from a local Git checkout.
No network, CLI install, hooks, plugins, MCP, or agent execution. The review file is not a signature.
"""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
from scripts import profile_registry as registry
from scripts.external_skill_integrity import verify_installed

ROOT = Path(__file__).resolve().parents[1]
LOCK = 'config/databricks-skills.lock.json'
ORIGIN = 'https://github.com/databricks/databricks-agent-skills'
MAX_FILE = 2 * 1024 * 1024
MAX_TOTAL = 20 * 1024 * 1024


def digest(data):
    return hashlib.sha256(data).hexdigest()


def git(checkout, *args):
    return subprocess.check_output(['git', '-C', str(checkout), *args], stderr=subprocess.PIPE)


def collect(checkout, revision, names, candidates):
    if not re.fullmatch(r'[0-9a-f]{40}', revision) or not names or len(set(names)) != len(names) or not set(names) <= set(candidates):
        raise ValueError('Specify exact full commit and unique catalogued skill names')
    checkout = Path(checkout).resolve()
    origin = git(checkout, 'remote', 'get-url', 'origin').decode().strip().removesuffix('.git').rstrip('/')
    if origin != ORIGIN or git(checkout, 'rev-parse', revision+'^{commit}').decode().strip() != revision:
        raise ValueError('Expected official upstream origin and exact commit')
    files = {}; total = 0
    for name in sorted(names):
        prefix = f'skills/{name}/'
        entries = git(checkout, 'ls-tree', '-r', '-z', revision, '--', prefix).split(b'\0')
        for entry in filter(None, entries):
            info, raw = entry.decode('utf-8').split('\t',1)
            mode, kind, oid = info.split()
            if mode not in ('100644','100755') or kind != 'blob' or not raw.startswith(prefix):
                raise ValueError('Non-regular upstream skill asset')
            path = PurePosixPath(raw.removeprefix(prefix))
            if not path.parts or path.is_absolute() or any(x in ('.','..') or x.startswith('.') or ':' in x or '\\' in x for x in path.parts):
                raise ValueError('Unsafe upstream path')
            # Keep Claude skill content and its reference assets; omit foreign agent metadata.
            if path.parts[0] == 'agents':
                continue
            size = int(git(checkout, 'cat-file', '-s', oid))
            if size > MAX_FILE or total+size > MAX_TOTAL:
                raise ValueError('Skill import exceeds size bound')
            data = git(checkout, 'cat-file', 'blob', oid); total += len(data)
            rel = f'{name}/{path.as_posix()}'
            if rel.casefold() in {x.casefold() for x in files}:
                raise ValueError('Case-colliding skill files')
            files[rel] = data
        if f'{name}/SKILL.md' not in files:
            raise ValueError(f'No official skill at revision: {name}')
    notices = {}
    for name in ('LICENSE','NOTICE'):
        try: data=git(checkout,'show',f'{revision}:{name}')
        except subprocess.CalledProcessError:
            if name=='LICENSE': raise ValueError('Upstream LICENSE required')
            continue
        if len(data)>MAX_FILE: raise ValueError('Notice exceeds size bound')
        notices[name]=data
    review = {'schema_version':1,'source':ORIGIN,'revision':revision,'skills':sorted(names),'files':{p:digest(b) for p,b in sorted(files.items())},'notices':{p:digest(b) for p,b in sorted(notices.items())}}
    return review, files, notices


def candidates(root):
    registry.require_active(root, 'azure-databricks')
    return [s['name'] for s in registry.external_candidates(root)['skills']]




def install(root, review, files, notices):
    root = Path(root); lock = root/LOCK
    if lock.exists() or lock.is_symlink(): raise ValueError('Existing lock; upgrades require reviewed migration')
    for name in review['skills']:
        path = root/'.claude/skills'/name
        if path.exists() or path.is_symlink(): raise ValueError(f'Existing skill: {name}')
    notice_dir=root/'docs/third-party/databricks-agent-skills'
    if notice_dir.exists() or notice_dir.is_symlink(): raise ValueError('Existing notice directory; review migration')
    # No overwrite. A failed/interrupted copy may leave a partial new folder; inspect manually.
    for rel, data in sorted(files.items()):
        path = root/'.claude/skills'/rel
        path.parent.mkdir(parents=True,exist_ok=True)
        with path.open('xb') as f: f.write(data)
    notice_dir.mkdir(parents=True,exist_ok=False)
    for name,data in notices.items():
        with (notice_dir/name).open('xb') as f: f.write(data)
    with lock.open('x',encoding='utf-8') as f: json.dump(review,f,indent=2,sort_keys=True);f.write('\n')
    verify_installed(root)


def main():
    p=argparse.ArgumentParser(description=__doc__); sub=p.add_subparsers(dest='action',required=True)
    for action in ('review','install'):
        s=sub.add_parser(action);s.add_argument('--checkout',required=True);s.add_argument('--revision',required=True);s.add_argument('--skills',nargs='+',required=True);s.add_argument('--review-file',required=True)
        if action=='install': s.add_argument('--human-reviewed',action='store_true',required=True)
    sub.add_parser('verify');a=p.parse_args()
    try:
        if a.action=='verify': print(json.dumps(sorted(verify_installed(ROOT))));return
        review,files,notices=collect(a.checkout,a.revision,a.skills,candidates(ROOT))
        if a.action=='review':
            with open(a.review_file,'x',encoding='utf-8') as f: json.dump(review,f,indent=2,sort_keys=True);f.write('\n')
            print('Review inventory created. Inspect exact upstream files, license, instructions, dependencies and permissions before installation.')
        else:
            if json.loads(Path(a.review_file).read_text(encoding='utf-8'))!=review: raise ValueError('Review inventory differs from exact upstream blobs')
            install(ROOT,review,files,notices); print('Selected official skills copied. No execution or MCP enabled.')
    except (ValueError,OSError,subprocess.CalledProcessError) as e: p.exit(2,f'Skill import failed: {e}\n')

if __name__=='__main__': main()
