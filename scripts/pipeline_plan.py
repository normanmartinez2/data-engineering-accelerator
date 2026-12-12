"""Compile declarative pipelines and assess actual selected-profile capability coverage."""
import argparse,json
from scripts import profile_registry as registry
from scripts.incremental.plan import compile_plan,assess


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--manifest',required=True);p.add_argument('--profile',choices=registry.PROFILE_IDS);p.add_argument('--target',choices=['local','delta'],default='local');p.add_argument('--require-reference',action='store_true');a=p.parse_args(argv)
    try:
        profile=a.profile or registry.active()['id']; plan=compile_plan(registry._read(registry.ROOT,a.manifest))
        if a.target=='delta': plan['required_capabilities']=sorted(set(plan['required_capabilities'])|{'delta_merge','transactional_tables'})
        result=assess(registry.ROOT,profile,plan)
        print(json.dumps({'execution_scope': 'bounded local reference, not cloud deployment', 'target':a.target,'order':plan['order'],'pipelines':list(plan['nodes']),'required_capabilities':plan['required_capabilities'],'assessment':result},indent=2)); return 2 if a.require_reference and not result['reference_coverage'] else 0
    except (ValueError,OSError) as exc: p.exit(2,f'Plan blocked: {exc}\n')
if __name__=='__main__': raise SystemExit(main())
