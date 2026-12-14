"""Bind a CI build directory to a full Git revision; integrity, not signed provenance."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess

MANIFEST='release-binding.json'
def need(ok,msg):
    if not ok: raise ValueError(msg)
def inventory(directory):
    directory=Path(directory);need(directory.is_dir() and not directory.is_symlink(),'Build directory required');files={}
    for p in sorted(directory.iterdir()):
        if p.name==MANIFEST:continue
        need(p.is_file() and not p.is_symlink(),'Only regular flat build files allowed')
        h=hashlib.sha256()
        with p.open('rb') as f:
            for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
        files[p.name]=h.hexdigest()
    need('manifest.json' in files and len(files)>1,'Incomplete build');return files

def bind(directory,revision):
    need(isinstance(revision,str) and re.fullmatch('[a-f0-9]{40}',revision),'Full Git SHA required')
    return {'schema_version':1,'revision':revision,'files':inventory(directory)}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('action',choices=['seal','verify']);p.add_argument('--directory',default='dist');p.add_argument('--revision');a=p.parse_args()
    try:
        revision=a.revision or subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip();d=Path(a.directory);record=bind(d,revision)
        if a.action=='seal':
            with (d/MANIFEST).open('x',encoding='utf-8',newline='\n') as f:json.dump(record,f,sort_keys=True,indent=2);f.write('\n')
        else:need(json.loads((d/MANIFEST).read_text(encoding='utf-8'))==record,'Release artifact mismatch')
        print(json.dumps(record,indent=2));return 0
    except (ValueError,OSError,subprocess.SubprocessError) as exc:p.exit(2,str(exc)+'\n')
if __name__=='__main__':raise SystemExit(main())
