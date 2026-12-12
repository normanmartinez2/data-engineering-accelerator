"""Delivery cadence, never an exemption from gates or security controls."""
import argparse
import json
from scripts import profile_registry as registry

MODES = {
    'lightweight': [('scope', ['G0','G1']), ('design-and-plan', ['G2','G3']), ('delivery-and-release', ['G4','G5','G6'])],
    'standard': [(f'gate-{i}', [f'G{i}']) for i in range(7)],
    'enterprise': [(f'gate-{i}', [f'G{i}']) for i in range(7)],
}


def describe(mode):
    if mode not in MODES:
        raise registry.ProfileError('Unknown delivery mode')
    return {'mode': mode, 'review_sessions': [{'name': n, 'gates': g} for n,g in MODES[mode]],
            'documentation': {'lightweight':'Concise narratives and minimal scoped records; combine review meetings, not approvals.',
                              'standard':'Normal workpack and gate narratives.',
                              'enterprise':'Standard plus HLD/LLD, operational and security review, named accountable owners.'}[mode],
            'required_gates': list(registry.GATES), 'human_approval_required': True,
            'security_controls_required': True, 'deployment_authorized': False}


def selected(root=registry.ROOT):
    if registry.config(root)['workspace']!='discovery': registry.require_active(root)
    data=registry._read(root,'config/delivery-mode.yaml',{'schema_version','mode'})
    return describe(data['mode'])



def gate_requirements(root,gate,project=None):
    mode=selected(root)['mode']
    if mode!='enterprise': return []
    names=[]
    if gate in ('G2','G3','G4','G5','G6'): names += ['hld.md','lld.md','security-review.md']
    if gate=='G6': names += ['operations-readiness.md']
    project = project or root/'docs/project'
    return ['Missing enterprise narrative: '+n for n in names if not (project/n).is_file() or not (project/n).read_text(encoding='utf-8').strip()]


def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--mode',choices=MODES); p.add_argument('--gate',choices=registry.GATES); p.add_argument('--increment')
    a=p.parse_args(argv)
    try:
        result=describe(a.mode) if a.mode else selected()
        if a.gate:
            if a.mode: raise registry.ProfileError('Gate checks require the selected project')
            from scripts.validate_agentic import check
            result['gate']=a.gate
            if a.increment:
                from scripts.increment import check_gate
                result['errors']=check_gate(registry.ROOT,a.increment,a.gate)
            elif (registry.ROOT/'docs/project/foundation/environments.yaml').is_file():
                result['errors']=['RC3 project: specify --increment']
            else: result['errors']=check(registry.ROOT/'docs/project',a.gate)
            print(json.dumps(result,indent=2)); return 2 if result['errors'] else 0
        print(json.dumps(result,indent=2)); return 0
    except (ValueError,OSError) as exc: p.exit(2,f'Delivery mode blocked: {exc}\n')
if __name__=='__main__': raise SystemExit(main())
