"""Read-only hash validation for optional human-reviewed Databricks skills."""
import hashlib,json,re
from pathlib import Path
from scripts import profile_registry as registry
LOCK='config/databricks-skills.lock.json'
ORIGIN='https://github.com/databricks/databricks-agent-skills'
def digest(data): return hashlib.sha256(data).hexdigest()
def candidates(root):
    registry.require_active(root,'azure-databricks')
    return [s['name'] for s in registry.external_candidates(root)['skills']]

def verify_installed(root):
    root = Path(root); lock = root/LOCK
    if not lock.exists(): return set()
    if lock.is_symlink(): raise ValueError('Linked skill lock')
    record = json.loads(lock.read_text(encoding='utf-8'))
    if set(record) != {'schema_version','source','revision','skills','files','notices'} or record['schema_version'] != 1 or record['source'] != ORIGIN or not re.fullmatch(r'[0-9a-f]{40}', record['revision']):
        raise ValueError('Invalid official skill lock')
    names = record['skills']
    if not names or len(set(names)) != len(names) or not set(names) <= set(candidates(root)):
        raise ValueError('Unexpected official skill name')
    actual = {}
    for name in names:
        folder = root/'.claude/skills'/name
        if folder.is_symlink() or not (folder/'SKILL.md').is_file(): raise ValueError('Missing official skill')
        for p in folder.rglob('*'):
            if p.is_symlink(): raise ValueError('Linked skill asset')
            if p.is_file(): actual[p.relative_to(folder.parent).as_posix()] = digest(p.read_bytes())
    if actual != record['files']: raise ValueError('Official skill inventory drift')
    notice_dir=root/'docs/third-party/databricks-agent-skills'
    if not notice_dir.is_dir() or notice_dir.is_symlink(): raise ValueError('Missing vendor notices')
    observed={}
    for p in notice_dir.iterdir():
        if p.is_symlink() or not p.is_file(): raise ValueError('Unexpected notice artifact')
        observed[p.name]=digest(p.read_bytes())
    if observed!=record['notices'] or 'LICENSE' not in observed or not set(observed)<={'LICENSE','NOTICE'}: raise ValueError('Vendor notice drift')
    return set(names)

