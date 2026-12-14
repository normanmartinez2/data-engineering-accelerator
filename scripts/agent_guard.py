"""PreToolUse guard for Claude Code. Heuristic, never executes tool input; not a sandbox."""
import fnmatch
import json
from pathlib import Path
import re
import sys
import shlex
# Direct execution by Claude uses the same local package as module execution.
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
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
    policy=load(root) if policy is None else policy
    rel=_relative(path,cwd,root)
    if secret(rel): return True
    if rel=='docs/project/foundation/inception.yaml' and (Path(root)/'docs/project/foundation/activation.yaml').is_file(): return True
    return any(fnmatch.fnmatchcase(rel,p.lower()) or (p.endswith('/**') and rel==p[:-3].lower()) for p in policy['protected_paths'])


def decision(payload,root=ROOT,policy=None,*,_routed=False):
    policy=load(root) if policy is None else policy
    if not isinstance(payload,dict) or not isinstance(payload.get('tool_input'),dict): return 'Malformed hook payload'
    if (Path(root)/'.dea/transaction.json').exists(): return 'Interrupted or active workspace transaction; human recovery required'
    tool=payload.get('tool_name'); args=payload['tool_input']; cwd=payload.get('cwd') or str(root)
    root=Path(root).resolve()
    if not isinstance(tool,str):return 'Missing tool name'
    if not _routed:
        from scripts.instance import bound, PENDING, MARK
        try:
            if (root/PENDING).exists(): return 'Interrupted or active instance operation; human recovery required'
            child=bound(root)
        except (ValueError,OSError,TypeError,KeyError): return 'Invalid instance binding; human recovery required'
        if child is not None:
            if (child/'.dea/transaction.json').exists():return 'Interrupted child transaction; human recovery required'
            if tool in ('Bash','PowerShell'):
                cmd=args.get('command','')
                if not isinstance(cmd,str):return 'Missing command'
                # Exact simple runner invocation only. Reject shell chaining/expansion, raw root scripts and shell writes.
                if re.fullmatch(r'git status(?: --short)?',cmd.strip()):return None
                if re.search(r'[;|&<>`$%\n\r]',cmd):return 'Use one scoped instance runner command; no shell chaining or expansion'
                m=re.fullmatch(r'python(?:3(?:\.11)?)?(?:\.exe)? -m scripts\.instance (doctor|start|status|run(?: +[^\n]+)?)',cmd.strip())
                if not m:return 'Use python -m scripts.instance run <module> from the outer workspace; human-only lifecycle in independent terminal'
                # The child policy sees the actual module and arguments; retain all RC8 shell denies.
                suffix=m.group(1)
                if suffix.startswith('run '):
                    # Reject quoted/escaped module name, normalize argument quoting before policy checks.
                    raw=suffix[4:].strip()
                    if not re.match(r'^(?:pytest|ruff|scripts\.[a-z][a-z0-9_.]*)(?: |$)',raw):return 'Invalid runner module'
                    try: words=shlex.split(raw)
                    except ValueError:return 'Invalid runner quoting'
                    module=words[0]; action=words[1] if len(words)>1 else ''
                    if module in ('scripts.instance','scripts.agent_guard','scripts.security_policy','scripts.claude_preflight','scripts.init_project','scripts.activate_profile'):return 'Protected runner module'
                    if module=='scripts.workspace' and action not in ('status','version','diff'):return 'Human-only workspace operation'
                    if module=='scripts.project_kb' and action not in ('ingest','source','register','propose','change','search','context','status','audit','rebuild'):return 'Human-only knowledge operation'
                    if module=='scripts.dev_run' and action not in ('prepare','verify','status','review-draft'):return 'Human-only DEV operation'
                    actual='python -m '+' '.join(words)
                    if re.search(r'(?i)(?:^|[\s/\\])(?:knowledge[/\\](?:private|\.index)|\.dea)(?:[/\\]|$)',actual):return 'Private ledger or instance metadata path'
                    return decision({'tool_name':tool,'tool_input':{'command':actual},'cwd':str(child)},child,load(child),_routed=True)
                return None
            if tool in ('Write','Edit','MultiEdit','NotebookEdit','Read','Glob','Grep'):
                raw=args.get('file_path') or args.get('notebook_path') or args.get('path')
                if not isinstance(raw,str) or not raw:return 'Explicit project-scoped path required'
                rel=_relative(raw,cwd,root)
                if rel is None:return 'Outside instance'
                childrel=_relative(raw,cwd,child)
                if childrel is not None:return decision(payload,child,load(child),_routed=True)
                if tool=='Read' and not secret(rel) and (rel in ('claude.md','readme.md','changelog.md','validation.md','pyproject.toml') or rel.startswith(('docs/agentic/','docs/third-party/','.claude/','profiles/','scripts/'))):return None
                if tool in ('Glob','Grep') and rel.startswith(('docs/agentic/','profiles/','.claude/')):return None
                return 'Outer Accelerator files are read-only; use reviewed local maintenance'
            if tool=='apply_patch':return 'Use scoped native file editing; patch tool not supported in outer workspace'
            return decision(payload,child,load(child),_routed=True)
    if tool in ('Glob','Grep'):
        raw=args.get('path');rel=_relative(raw,cwd,root) if isinstance(raw,str) and raw else None
        if secret(rel) or not rel or rel=='.' or rel.startswith(('knowledge','.dea','.git','.venv')):return 'Explicit non-private search directory required'
        # Search only a named project directory; no recursive search from the project root.
        return None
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
        if tool=='Read':
            rel=_relative(path,cwd,root)
            return 'Secret, private KB ledger/index or outside project' if secret(rel) or rel.startswith(('knowledge/private','knowledge/.index')) else None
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
