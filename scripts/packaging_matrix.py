"""Offline cross-environment artifact fingerprints; factory only.

Compare actual manifests produced by separately executed build jobs, not
hardcoded new binary hashes. This is diagnostic, not cloud/runtime validation.
"""
import argparse
import json
from pathlib import Path
from hashlib import sha256
import tempfile
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def collect(root=ROOT):
    from scripts.init_project import initialize
    from scripts.profile_registry import SELECTIONS
    fingerprints = {}
    with tempfile.TemporaryDirectory(prefix='packaging-matrix-') as tmp:
        for (cloud,platform),profile in SELECTIONS.items():
            target=Path(tmp)/profile
            initialize(root,f'matrix-{platform}',cloud,platform,target)
            subprocess.run([sys.executable,'-m','scripts.profile','run','build'],cwd=target,check=True)
            fingerprints[profile]={p.name:sha256(p.read_bytes()).hexdigest() for p in sorted((target/'dist').iterdir()) if p.is_file()}
    return fingerprints


def compare(directory):
    paths=sorted(Path(directory).rglob('packaging-results.json'))
    if len(paths)!=4:
        raise ValueError(f'Expected four matrix results; found {len(paths)}')
    results=[json.loads(p.read_text(encoding='utf-8')) for p in paths]
    expected={'aws-glue','azure-native','azure-fabric','azure-databricks'}
    if any(set(x)!=expected for x in results): raise ValueError('Missing profile fingerprints')
    for p,result in zip(paths[1:],results[1:]):
        if result!=results[0]: raise ValueError(f'Artifact fingerprint mismatch: {p}')
    print('Four packaging matrix results match exactly.')


def main():
    p=argparse.ArgumentParser(description=__doc__);g=p.add_mutually_exclusive_group(required=True);g.add_argument('--output');g.add_argument('--compare');a=p.parse_args()
    if a.compare: compare(a.compare)
    else:
        with open(a.output,'x',encoding='utf-8',newline='\n') as f: json.dump(collect(),f,indent=2,sort_keys=True);f.write('\n')

if __name__=='__main__': main()
