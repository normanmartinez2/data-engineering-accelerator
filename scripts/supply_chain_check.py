"""Bounded tracked-source secret signature and action pin check. Not comprehensive scanning."""
import re, subprocess
from pathlib import Path

PATTERNS = {
    'private-key': re.compile(rb'-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----'),
    'aws-access-key': re.compile(rb'\b(?:AKIA|ASIA)[A-Z0-9]{16}\b'),
    'github-token': re.compile(rb'\b(?:ghp_|gho_|ghs_|ghr_)[A-Za-z0-9]{36,}\b|\bgithub_pat_[A-Za-z0-9_]{40,}\b'),
}

def scan(root, paths):
    findings=[]
    for rel in paths:
        p=root/rel
        if p.is_symlink() or not p.is_file() or not p.resolve().is_relative_to(root.resolve()):continue
        if p.name.startswith('.env') and p.name!='.env.example' or p.suffix in ('.pem','.tfstate','.tfplan'):
            findings.append((rel,'sensitive-file'))
        if p.stat().st_size>5_000_000 or p.suffix in ('.zip','.whl','.png','.sqlite','.parquet'):continue
        data=p.read_bytes()
        for name,pattern in PATTERNS.items():
            if pattern.search(data):findings.append((rel,name))
        if '/.github/workflows/' in '/'+rel and p.suffix in ('.yml','.yaml'):
            for match in re.finditer(rb'^\s*-?\s*uses:\s*([^\s#]+)',data,re.M):
                v=match.group(1).strip(b'\"\'')
                if not v.startswith(b'./') and not re.fullmatch(rb'[^@]+@[0-9a-f]{40}',v):findings.append((rel,'unpinned-action'))
    return findings

if __name__=='__main__':
    root=Path(__file__).resolve().parents[1]
    tracked=subprocess.check_output(['git','-C',str(root),'ls-files','-z']).decode().split('\0')
    findings=scan(root,[p for p in tracked if p])
    for path,kind in findings:print(f'{kind}: {path}') # never print secret values
    print(f'{len(findings)} bounded source findings; not a comprehensive secret scan')
    raise SystemExit(2 if findings else 0)
