"""Read the physical SQLite state and verify its most recent recorded digest."""
import argparse,json,sqlite3
from contextlib import closing
from pathlib import Path
from scripts import profile_registry as registry
from scripts.incremental.engine import digest


def inspect(path,include_rows=False):
    p=Path(path).resolve()
    if not p.is_file(): raise ValueError('State database does not exist')
    with closing(sqlite3.connect(p.as_uri()+'?mode=ro',uri=True)) as db:
        batches=db.execute('SELECT seq,digest,state_hash FROM batches ORDER BY seq').fetchall()
        if not batches or [r[0] for r in batches]!=list(range(1,len(batches)+1)): raise ValueError('Missing or inconsistent batch ledger')
        state={k:json.loads(v) for k,v in db.execute('SELECT pipeline,payload FROM projections')}
        if digest(state)!=batches[-1][2]: raise ValueError('Persisted state integrity mismatch')
        result={'watermark':batches[-1][0],'state_hash':digest(state),'counts':{k:len(v) for k,v in state.items()},'batches':[{'sequence':r[0],'input_sha256':r[1],'state_sha256':r[2]} for r in batches],'cloud_certified':False}
        if include_rows: result['rows']=state
        return result


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--state',required=True,type=Path);p.add_argument('--include-rows',action='store_true');a=p.parse_args(argv)
    try:
        path=a.state.resolve()
        if not path.is_relative_to((registry.ROOT/'data/local').resolve()) or path.suffix!='.sqlite': raise ValueError('Choose a local .sqlite file under data/local')
        print(json.dumps(inspect(path,a.include_rows),indent=2)); return 0
    except (ValueError,OSError,sqlite3.Error) as e:p.exit(2,f'Inspection blocked: {e}\n')
if __name__=='__main__': raise SystemExit(main())
