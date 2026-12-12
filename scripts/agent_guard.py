"""PreToolUse guard for Claude Code. Heuristic, never executes tool input; not a sandbox."""
import fnmatch
import json
from pathlib import Path
import re
import sys
try:
    from scripts.security_policy import load
except ModuleNotFoundError:  # direct script invocation by Claude
    from security_policy import load
ROOT=Path(__file__).resolve().parents[1]


def _relative(path,cwd,root):
    root=Path(root).resolve()
    # Native paths, with slash normalization; resolve symlinks before checking.
    p=Path(path.replace('\\','/'))
    resolved=(Path(cwd)/p).resolve() if not p.is_absolute() else p.resolve()
    return resolved.relative_to(root).as_posix().lower() if resolved.is_relative_to(root) else None


def secret(rel):
    if rel is None: return True
    parts=rel.split('/')
    return any((x.startswith('.env') and x!='.env.example') or x.endswith(('.pem','.tfstate','.tfplan')) or '.tfstate.' in x for x in parts)


def protected(path,cwd,root=ROOT,policy=None):
    policy=load() if policy is None else policy
    rel=_relative(path,cwd,root)
    if secret(rel): return True
    if rel=='docs/project/foundation/inception.yaml' and (Path(root)/'docs/project/foundation/activation.yaml').is_file(): return True
    return any(fnmatch.fnmatchcase(rel,p.lower()) or (p.endswith('/**') and rel==p[:-3].lower()) for p in policy['protected_paths'])


def decision(payload,root=ROOT,policy=None):
    policy=load() if policy is None else policy
    if not isinstance(payload,dict) or not isinstance(payload.get('tool_input'),dict): return 'Malformed hook payload'
    tool=payload.get('tool_name'); args=payload['tool_input']; cwd=payload.get('cwd') or str(root)
    if not isinstance(tool,str): return 'Missing tool name'
    if tool.startswith('mcp__'):
        return None if tool in policy['mcp_allowed_read_tools'] else 'MCP tool not explicitly reviewed and approved'
    if tool in ('Bash','PowerShell'):
        cmd=args.get('command')
        if not isinstance(cmd,str) or not cmd.strip(): return 'Missing command'
        for rule in policy['shell_deny']:
            if re.search(rule['regex'],cmd,re.I): return rule['reason']
        if re.search(r'(?:\b(?:cp|mv|copy-item|move-item|set-content|add-content|out-file|tee|sed\s+-i)\b|(?<![<>=])>{1,2})',cmd,re.I):
            normalized=cmd.replace('\\','/').lower()
            if any(p.lower().removesuffix('/**') in normalized for p in policy['protected_paths']): return 'Direct shell write to protected path'
            if re.search(r'docs/project/increments/[^/\s]+/(?:gates\.yaml|evidence\.yaml|increment\.yaml|validation-plan\.yaml|dev-authorization\.yaml|qa-reviews\.yaml|uat-review\.yaml|runs/|qa/)',normalized): return 'Direct shell write to protected increment evidence or approval'
        return None
    if tool in ('Write','Edit','MultiEdit','NotebookEdit','Read'):
        path=args.get('file_path') or args.get('notebook_path')
        if not isinstance(path,str) or not path: return 'Missing file path'
        if tool=='Read': return 'Secret or outside project' if secret(_relative(path,cwd,root)) else None
        return 'Protected path; human change required' if protected(path,cwd,root,policy) else None
    # Retain regression coverage for patch-shaped input, even though not registered as a native hook.
    if tool=='apply_patch':
        patch=args.get('command') or args.get('patch') or args.get('input') or args.get('patch_text')
        if not isinstance(patch,str): return 'Unknown patch payload'
        paths=re.findall(r'^\*\*\* (?:Add File|Update File|Delete File|Move to): (.+)$',patch,re.M)
        if not paths or re.search(r'^\*\*\* (?:Delete File|Move to):',patch,re.M): return 'Delete/move requires human review'
        return 'Protected patch path' if any(protected(p,cwd,root,policy) for p in paths) else None
    return 'Unrecognized matched tool; review manually'


def main():
    try: result=decision(json.load(sys.stdin))
    except (ValueError,OSError,TypeError,KeyError,re.error): result='Invalid hook input or central policy; human repair required'
    if result:
        print(f'Blocked by accelerator policy: {result}. Do not bypass.',file=sys.stderr)
        return 2
    return 0
if __name__=='__main__': raise SystemExit(main())
