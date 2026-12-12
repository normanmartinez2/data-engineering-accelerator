"""Central policy compiler. Standard library only; writes only on explicit human request."""
import argparse
import json
from pathlib import Path
import re
ROOT = Path(__file__).resolve().parents[1]


def load(root=ROOT):
    p = json.loads((Path(root)/'config/security-policy.json').read_text(encoding='utf-8'))
    expected = {'schema_version','shell_deny','protected_paths','permission_denies','mcp_allowed_read_tools','hook_tools'}
    if set(p)!=expected or p['schema_version']!=1:
        raise ValueError('Invalid policy schema')
    for key in ('protected_paths','permission_denies','mcp_allowed_read_tools','hook_tools'):
        if not isinstance(p[key],list) or not all(isinstance(s,str) and s for s in p[key]):
            raise ValueError('Invalid policy list: '+key)
    for r in p['shell_deny']:
        if set(r)!={'regex','reason'} or not isinstance(r['reason'],str): raise ValueError('Invalid shell rule')
        re.compile(r['regex'])
    for name in p['mcp_allowed_read_tools']:
        if not re.fullmatch(r'mcp__[A-Za-z0-9_-]+__[A-Za-z0-9_-]+',name): raise ValueError('MCP must use exact tool names')
    return p


def render(p):
    # Broad MCP deny is only emitted while no MCP tool is approved; hook checks exact allowlist otherwise.
    deny=list(p['permission_denies'])
    deny += [f'Edit(./{path})' for path in p['protected_paths']]
    if not p['mcp_allowed_read_tools']: deny.append('mcp__*')
    return {'permissions':{'defaultMode':'default','deny':sorted(set(deny)),'ask':[]},'hooks':{'PreToolUse':[{'matcher':'|'.join(p['hook_tools']),'hooks':[{'type':'command','command':'python','args':['${CLAUDE_PROJECT_DIR}/scripts/agent_guard.py'],'timeout':10,'onFailure':'block'}]}]}}


def check(root=ROOT):
    return json.loads((Path(root)/'.claude/settings.json').read_text(encoding='utf-8')) == render(load(root))


def main():
    parser=argparse.ArgumentParser(description=__doc__); parser.add_argument('--write',action='store_true'); a=parser.parse_args()
    if a.write:
        (ROOT/'.claude/settings.json').write_text(json.dumps(render(load()),indent=2)+'\n',encoding='utf-8')
    if not check(): parser.exit(2,'Settings drift: human review required; regenerate with --write.\n')
    print('Central security policy and settings match.')
    return 0
if __name__=='__main__': raise SystemExit(main())
