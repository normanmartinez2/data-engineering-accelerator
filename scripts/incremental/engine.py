"""Atomic single-writer SQLite reference; immutable ordered microbatches, no cloud I/O.
All rows are bounded synthetic/reference inputs. Not a production distributed runner.
"""
from datetime import datetime
from hashlib import sha256
import json
import sqlite3
from pathlib import Path
from collections import defaultdict
from scripts.incremental.plan import compile_plan

MAX_ROWS=10000
MAX_STATE=100000
MAX_BYTES=8*1024*1024


def canonical(obj): return json.dumps(obj,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False)
def digest(obj): return sha256(canonical(obj).encode('utf-8')).hexdigest()


def timestamp(v):
    if not isinstance(v,str): raise ValueError('Event time must be UTC ISO string')
    try: t=datetime.strptime(v,'%Y-%m-%dT%H:%M:%SZ')
    except ValueError as e: raise ValueError('Event time must be YYYY-MM-DDTHH:MM:SSZ') from e
    if t.strftime('%Y-%m-%dT%H:%M:%SZ')!=v: raise ValueError('Noncanonical timestamp')
    return v


def normalize(r,rows):
    if not isinstance(rows,list) or len(rows)>MAX_ROWS: raise ValueError('Bounded batch row limit exceeded')
    seen={}
    for row in rows:
        if not isinstance(row,dict) or set(row)!=set(r['columns']): raise ValueError(f'{r["id"]}: schema mismatch')
        if any(type(x) not in (str,int) or (isinstance(x,str) and (not x.strip() or len(x)>4096)) or (type(x) is int and abs(x)>10**12) for x in row.values()): raise ValueError('Only bounded nonempty strings and integers are supported')
        if any(type(row[c]) is not (str if kind=='string' else int) for c,kind in r['column_types'].items()): raise ValueError('Column type mismatch')
        k=row[r['key']]; t=timestamp(row[r['event_time']])
        if not isinstance(k,str): raise ValueError('Business key must be string')
        identity=(k,t)
        if identity in seen and seen[identity]!=row: raise ValueError('Conflicting events with identical key/time')
        seen[identity]=dict(row)
    return [seen[k] for k in sorted(seen)]


def project(r,previous,events):
    key,time=r['key'],r['event_time']; op=r['operation']; groups=defaultdict(list)
    for old in previous: groups[old[key]].append(dict(old))
    for event in events:
        k,t=event[key],event[time]; history=groups[k]
        current=history[-1] if history else None
        if current:
            last=current['last_event']
            if t<last: raise ValueError(f'Late event for {r["id"]}/{k}; approved backfill required')
            if t==last:
                if any(event[c]!=current[c] for c in r['columns'] if c!=time): raise ValueError('Conflicting replay event')
                continue
        if op=='scd2':
            tracked=[c for c in r['columns'] if c not in (key,time)]
            if current and all(current[c]==event[c] for c in tracked):
                current['last_event']=t; continue
            if current:
                current['valid_to']=t; current['is_current']=False
            history.append({**event,'valid_from':t,'valid_to':None,'is_current':True,'last_event':t})
        else:
            groups[k]=[{**event,'last_event':t}]
    return [row for k in sorted(groups) for row in groups[k]]


def aggregate(r,nodes,state):
    dim,fact=nodes[r['dimension']],nodes[r['fact']]; groups=defaultdict(list)
    for d in state[r['dimension']]: groups[d[r['join_key']]].append(d)
    totals=defaultdict(lambda:[0,0])
    for f in state[r['fact']]:
        amount=f[r['amount']]; t=f[fact['event_time']]
        if type(amount) is not int or amount<0: raise ValueError('Amount must be nonnegative integer minor units')
        matches=[d for d in groups[f[r['join_key']]] if d['valid_from']<=t and (d['valid_to'] is None or t<d['valid_to'])]
        if len(matches)!=1: raise ValueError('Missing or ambiguous as-of dimension match')
        label=matches[0][r['group_by']]
        if not isinstance(label,str): raise ValueError('Group label must be string')
        totals[label][0]+=1;totals[label][1]+=amount
    return [{r['group_by']:k,'order_count':v[0],'revenue_minor':v[1]} for k,v in sorted(totals.items())]


def apply_batch(db, manifest, batch):
    plan=compile_plan(manifest); nodes=plan['nodes']
    if not isinstance(batch,dict) or set(batch)!={'schema_version','sequence','sources'} or type(batch['schema_version']) is not int or batch['schema_version']!=1 or type(batch['sequence']) is not int or batch['sequence']<1 or batch['sequence']>10**9: raise ValueError('Invalid batch envelope')
    expected={r['source'] for r in nodes.values() if r['operation']!='aggregate'}
    if not isinstance(batch['sources'],dict) or set(batch['sources'])!=expected: raise ValueError('Missing or unexpected batch source; use explicit empty arrays')
    if len(canonical(batch).encode('utf-8'))>MAX_BYTES: raise ValueError('Batch byte limit exceeded')
    events={pid:normalize(r,batch['sources'][r['source']]) for pid,r in nodes.items() if r['operation']!='aggregate'}
    signature=digest(manifest); batch_hash=digest(batch); seq=batch['sequence']
    db.execute('BEGIN IMMEDIATE')
    try:
        existing={r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")}
        if existing and existing!={'metadata','batches','projections'}: raise ValueError('Not an accelerator state database')
        db.execute('CREATE TABLE IF NOT EXISTS metadata (k TEXT PRIMARY KEY, v TEXT NOT NULL)')
        db.execute('CREATE TABLE IF NOT EXISTS batches (seq INTEGER PRIMARY KEY, digest TEXT NOT NULL, state_hash TEXT NOT NULL)')
        db.execute('CREATE TABLE IF NOT EXISTS projections (pipeline TEXT PRIMARY KEY, payload TEXT NOT NULL)')
        saved=db.execute("SELECT v FROM metadata WHERE k='manifest'").fetchone()
        if saved and saved[0]!=signature: raise ValueError('Manifest changed; migration/new state required')
        if not saved: db.execute('INSERT INTO metadata VALUES (?,?)',('manifest',signature))
        state={k:json.loads(v) for k,v in db.execute('SELECT pipeline,payload FROM projections')}
        last=db.execute('SELECT COALESCE(MAX(seq),0) FROM batches').fetchone()[0]
        if last and (set(state)!=set(nodes) or digest(state)!=db.execute('SELECT state_hash FROM batches WHERE seq=?',(last,)).fetchone()[0]): raise ValueError('Persisted state integrity mismatch')
        if seq<=last:
            old=db.execute('SELECT digest FROM batches WHERE seq=?',(seq,)).fetchone()
            if not old or old[0]!=batch_hash: raise ValueError('Batch sequence already committed with different input')
            db.commit(); return {'sequence':seq,'watermark':last,'replay':True,'state':state,'state_hash':digest(state)}
        if seq!=last+1: raise ValueError('Sequence gap; no watermark advanced')
        for pid in plan['order']:
            r=nodes[pid]
            state[pid]=aggregate(r,nodes,state) if r['operation']=='aggregate' else project(r,state.get(pid,[]),events[pid])
            for dim_id,col in r.get('lookups',{}).items():
                keys={row[nodes[dim_id]['key']] for row in state[dim_id]}
                if any(row[col] not in keys for row in state[pid]): raise ValueError('Unknown dimension key in '+pid)
            if len(state[pid])>MAX_STATE: raise ValueError('Bounded projection limit exceeded')
        for pid,rows in state.items(): db.execute('INSERT INTO projections VALUES (?,?) ON CONFLICT(pipeline) DO UPDATE SET payload=excluded.payload',(pid,canonical(rows)))
        state_hash=digest(state);db.execute('INSERT INTO batches VALUES (?,?,?)',(seq,batch_hash,state_hash));db.commit()
        return {'sequence':seq,'watermark':seq,'replay':False,'state':state,'state_hash':state_hash}
    except BaseException:
        db.rollback();raise


def open_state(path):
    path=Path(path)
    if path.is_symlink() or not path.parent.is_dir(): raise ValueError('State path must have an existing parent and not be a symlink')
    return sqlite3.connect(path,timeout=10,isolation_level=None)
