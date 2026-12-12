"""Read-only minimal capability contract. Describes reference assets, not cloud certification."""
import argparse,json
from scripts import profile_registry as registry

CAPABILITIES=('object_storage','batch_ingestion','streaming_ingestion','cdc','distributed_processing','python','sql','table_format','transactional_tables','catalog','lineage','orchestration','quarantine','reconciliation','identity','observability','infrastructure_as_code','application_deployment','incremental_batch','scd_type_1','scd_type_2','keyed_upsert','multi_pipeline','delta_merge','historical_join')
STATES={'reference','starter','planned','not_supported'}


def describe(root,profile_id):
    profile=registry.describe(root,profile_id)
    rel=f'profiles/{profile_id}/capabilities.yaml'
    data=registry._read(root,rel,{'schema_version','profile','capabilities'})
    if data['profile']!=profile_id or not isinstance(data['capabilities'],dict) or set(data['capabilities'])!=set(CAPABILITIES): raise registry.ProfileError('Invalid capability catalog')
    for name,item in data['capabilities'].items():
        if not isinstance(item,dict) or set(item)!={'state','implementation'} or item['state'] not in STATES or not isinstance(item['implementation'],str) or not item['implementation'].strip(): raise registry.ProfileError('Invalid capability: '+name)
        if profile['status']=='starter' and item['state']=='reference': raise registry.ProfileError('Starter cannot claim reference capability')
    return data['capabilities']


def assess(root,profile_id,requirements):
    catalog=describe(root,profile_id)
    if not isinstance(requirements,dict) or not set(requirements)<=set(CAPABILITIES) or not all(v in ('required','optional','not_required') for v in requirements.values()): raise registry.ProfileError('Invalid required capabilities')
    rows=[{'capability':key,'need':value,**catalog[key]} for key,value in sorted(requirements.items())]
    gaps=[row for row in rows if row['need']=='required' and row['state']!='reference']
    return {'profile':profile_id,'requirements_specified':bool(requirements),'mapping':rows,'required_gaps':gaps,'reference_coverage':bool(requirements) and not gaps,'runtime_certified':False,'architecture_approved':False,'deployment_authorized':False}


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--profile',choices=registry.PROFILE_IDS);p.add_argument('--requirements',default=None,help='Repository-relative YAML requirement mapping');p.add_argument('--require-reference',action='store_true'); a=p.parse_args(argv)
    try:
        profile=a.profile or registry.active()['id']
        if a.requirements:
            data=registry._read(registry.ROOT,a.requirements,{'schema_version','capabilities'}); result=assess(registry.ROOT,profile,data['capabilities'])
        else: result={'profile':profile,'capabilities':describe(registry.ROOT,profile),'runtime_certified':False,'deployment_authorized':False}
        print(json.dumps(result,indent=2)); return 2 if a.require_reference and not result.get('reference_coverage',False) else 0
    except (registry.ProfileError,ValueError,OSError,TypeError) as e: p.exit(2,f'Capability error: {e}\n')
if __name__=='__main__': raise SystemExit(main())
