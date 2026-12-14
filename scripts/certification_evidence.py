"""Validate candidate synthetic outputs and compare observed context metrics, offline.
This verifies summary content, not whether Spark or Claude actually generated it.
"""
import argparse,json,math
from decimal import Decimal,InvalidOperation
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
EXPECTED=ROOT/'docs/agentic/examples/claude-certification/expected.json'


def verify_summary(candidate,expected):
    if set(candidate)!=set(expected): raise ValueError('Summary fields differ from acceptance fixture')
    for key in ('input_count','silver_count','quarantine_count'):
        if type(candidate[key]) is not int or candidate[key]!=expected[key]: raise ValueError('Incorrect count: '+key)
    if candidate['input_count']!=candidate['silver_count']+candidate['quarantine_count']: raise ValueError('Reconciliation failed')
    if sorted(candidate['silver_order_ids'])!=sorted(expected['silver_order_ids']): raise ValueError('Silver IDs differ')
    if candidate['rejects']!=expected['rejects']: raise ValueError('Quarantine reasons differ')
    def gold(rows):
        if any(set(row)!={'country','order_count','revenue_eur'} or type(row['order_count']) is not int or not isinstance(row['revenue_eur'],str) for row in rows): raise ValueError('Gold schema differs')
        result=sorted((r['country'],r['order_count'],Decimal(r['revenue_eur'])) for r in rows)
        if any(not x[2].is_finite() or x[2].as_tuple().exponent!=-2 for x in result): raise ValueError('Revenue must be a finite two-decimal string')
        return result
    if gold(candidate['gold'])!=gold(expected['gold']): raise ValueError('Gold values differ')
    return {'summary_matches':True,'spark_execution_verified':False,'assistant_execution_verified':False,'approval_granted':False}


def compare_runs(a,b):
    # Only compare observations with equivalent task/model/settings and actual provenance.
    fields=('task_id','model','settings_id','input_sha256','metric_source')
    if any(not isinstance(a.get(k),str) or not a[k] or a[k]!=b.get(k) for k in fields): raise ValueError('Runs are not comparable')
    if not all(isinstance(x.get('evidence_ref'),str) and x['evidence_ref'] for x in (a,b)): raise ValueError('Observed evidence reference required')
    result={'comparison_only':True,'metric_source':a['metric_source'],'metrics':{}}
    for k in ('input_tokens','output_tokens','cache_read_input_tokens','cache_creation_input_tokens','elapsed_seconds','human_interventions','rework_count','acceptance_tests_passed','acceptance_tests_total'):
        x,y=a.get(k),b.get(k)
        if x is None or y is None: result['metrics'][k]=None; continue
        if any(type(n) not in (int,float) or not math.isfinite(n) or n<0 or (k!='elapsed_seconds' and type(n) is not int) for n in (x,y)): raise ValueError('Invalid observed metric: '+k)
        result['metrics'][k]={'baseline':x,'candidate':y,'delta':y-x,'percent_change':(y-x)/x*100 if x else None}
    for run in (a,b):
        if run.get('acceptance_tests_passed') is not None and run.get('acceptance_tests_total') is not None and run['acceptance_tests_passed']>run['acceptance_tests_total']: raise ValueError('Invalid acceptance counts')
    return result


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__); sub=p.add_subparsers(dest='action',required=True)
    v=sub.add_parser('check-summary');v.add_argument('--summary',type=Path,required=True);v.add_argument('--replay',type=Path,required=True)
    c=sub.add_parser('compare');c.add_argument('--baseline',type=Path,required=True);c.add_argument('--candidate',type=Path,required=True)
    a=p.parse_args(argv); read=lambda path:json.loads(path.read_text(encoding='utf-8'))
    try:
        if a.action=='check-summary':
            expected=read(EXPECTED); result=verify_summary(read(a.summary),expected);verify_summary(read(a.replay),expected);result['replay_summary_matches']=True
        else: result=compare_runs(read(a.baseline),read(a.candidate))
        print(json.dumps(result,indent=2)); return 0
    except (ValueError,OSError,TypeError,KeyError,InvalidOperation) as e:p.exit(2,f'Certification evidence error: {e}\n')
if __name__=='__main__': raise SystemExit(main())
