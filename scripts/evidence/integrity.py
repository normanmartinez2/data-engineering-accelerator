"""Local execution receipts: integrity checks, not cryptographic authorship/attestation."""
import hashlib
from pathlib import Path
import subprocess


def digest(path):
    with Path(path).open('rb') as stream:
        h = hashlib.sha256()
        for chunk in iter(lambda: stream.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def inventory(root):
    root = Path(root)
    if root.is_symlink() or not root.is_dir():
        raise ValueError('Missing or linked artifact root')
    result = {}
    for p in sorted(root.rglob('*')):
        if p.is_symlink() or not (p.is_file() or p.is_dir()):
            raise ValueError('Linked or special artifact is not accepted')
        if p.is_file():
            result[p.relative_to(root).as_posix()] = digest(p)
    return result


def git(root, *args):
    return subprocess.check_output(['git', '-C', str(root), *args], stderr=subprocess.PIPE)


def snapshot(root):
    root = Path(root).resolve()
    if Path(git(root, 'rev-parse', '--show-toplevel').decode().strip()).resolve() != root:
        raise ValueError('Certification requires a dedicated Git repository root')
    if git(root, 'status', '--porcelain', '--untracked-files=all').strip():
        raise ValueError('Use a clean reviewed Git commit; untracked/modified files present')
    commit = git(root, 'rev-parse', 'HEAD').decode().strip()
    paths = git(root, 'ls-files', '-z').decode('utf-8').rstrip('\0').split('\0')
    # Compare working tree file bytes, not just HEAD; reject submodules and symlinks.
    files = {}
    for rel in paths:
        p = root/rel
        if p.is_symlink() or not p.is_file() or not p.resolve().is_relative_to(root):
            raise ValueError('Invalid tracked source path')
        files[rel] = digest(p)
    return {'commit': commit, 'tracked_files_sha256': files}
