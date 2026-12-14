"""Execute a bounded local microbatch against SQLite. No cloud actions or gate approvals."""
import argparse,json,sqlite3
from pathlib import Path
from scripts import profile_registry as registry
from scripts.incremental.engine import apply_batch,open_state,MAX_BYTES


def read_batch(path):
    path=Path(path)
    if path.stat().st_size>MAX_BYTES: raise ValueError('Input too large')
    def unique(pairs):
        d={}
        for k,v in pairs:
            if k in d: raise ValueError('Duplicate JSON key')
            d[k]=v
        return d
    return json.loads(path.read_text(encoding='utf-8'),object_pairs_hook=unique)


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--manifest',required=True);p.add_argument('--batch',required=True);p.add_argument('--state',required=True,type=Path);a=p.parse_args(argv)
    try:
        # Only data/local state, not arbitrary pre-existing files or production paths.
        state=a.state.resolve(); base=(registry.ROOT/'data/local').resolve()
        if not state.is_relative_to(base) or state.suffix!='.sqlite' or a.state.is_symlink(): raise ValueError('Use a .sqlite file under data/local')
        manifest=registry._read(registry.ROOT,a.manifest); batch=read_batch(registry._path(registry.ROOT,a.batch)); state.parent.mkdir(parents=True,exist_ok=True)
        db=open_state(state)
        try: result=apply_batch(db,manifest,batch)
        finally: db.close()
        print(json.dumps({k:v for k,v in result.items() if k!='state'}|{'counts':{k:len(v) for k,v in result['state'].items()},'runtime':'sqlite-local','cloud_certified':False},indent=2));return 0
    except (ValueError,OSError,RuntimeError,sqlite3.Error) as exc: p.exit(2,f'Batch blocked: {exc}\n')
if __name__=='__main__': raise SystemExit(main())
