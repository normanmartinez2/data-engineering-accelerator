"""List, inspect or validate profiles; execute explicitly registered LOCAL actions."""
import argparse
import json
from scripts import profile_registry as registry


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__); sub=p.add_subparsers(dest='command',required=True)
    sub.add_parser('list'); show=sub.add_parser('show'); show.add_argument('--profile',choices=registry.PROFILE_IDS)
    check=sub.add_parser('validate'); check.add_argument('--expect',choices=registry.PROFILE_IDS)
    stage=sub.add_parser('skills'); stage.add_argument('--gate',choices=registry.GATES,required=True)
    run=sub.add_parser('run'); run.add_argument('action',choices=registry.ACTIONS)
    a=p.parse_args(argv)
    try:
        if a.command=='list':
            result=[{k:d[k] for k in ('id','cloud','platform','status','runtime')} for d in (registry.describe(registry.ROOT,i) for i in registry.available_ids())]
        elif a.command=='show':
            result=registry.describe(registry.ROOT,a.profile) if a.profile else registry.config()
        elif a.command=='validate':
            d=registry.validate_workspace(expected=a.expect); result={'profile':d['id'],'status':d['status'],'structural_validation':'passed','runtime_certified':False,'cloud_release_authorized':False}
        elif a.command=='skills': result=registry.stage_plan(registry.ROOT,a.gate)
        else:
            result=registry.run_action(registry.ROOT,a.action)
            return int(result or 0)
        print(json.dumps(result,indent=2,ensure_ascii=False)); return 0
    except (registry.ProfileError,ValueError,OSError) as exc:
        p.exit(2,f'Profile error: {exc}\n')

if __name__=='__main__': raise SystemExit(main())
