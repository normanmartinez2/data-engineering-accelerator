"""Check real PATH interpreter and hook subprocess before launching Claude Code.
Run manually using the activated project virtual environment; never starts Claude unless --launch.
"""
import argparse,json,os,shutil,subprocess,sys
from pathlib import Path
from scripts import security_policy
ROOT=Path(__file__).resolve().parents[1]


def smoke(executable,root=ROOT):
    cmd=[str(executable),str(root/'scripts/agent_guard.py')]
    cases=[({'tool_name':'Bash','tool_input':{'command':'git status'}},0),({'tool_name':'Bash','tool_input':{'command':'terraform apply'}},2),({'tool_name':'mcp__unknown__write','tool_input':{}},2),({},2)]
    for payload,expected in cases:
        result=subprocess.run(cmd,input=json.dumps(payload),text=True,capture_output=True,timeout=10,cwd=root)
        if result.returncode!=expected: raise RuntimeError(f'Hook smoke failed: expected {expected}, got {result.returncode}: {result.stderr}')
    return len(cases)


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--launch',action='store_true'); a=p.parse_args()
    try:
        if not security_policy.check(): raise RuntimeError('Settings drift; human repair required')
        # Prefer the explicit Python used to start the preflight; put its directory first for the hook.
        os.environ['PATH']=str(Path(sys.executable).parent)+os.pathsep+os.environ.get('PATH','')
        exe=shutil.which('python')
        if not exe: raise RuntimeError('python not on PATH; activate .venv or run setup first')
        if Path(exe).resolve()!=Path(sys.executable).resolve(): raise RuntimeError('PATH Python differs from the preflight interpreter; activate .venv')
        print(f'Hook smoke: {smoke(exe)} checks passed with {exe}')
        from scripts.profile_registry import config
        is_factory=config(ROOT)['workspace'] in ('factory','discovery')
        supported=(3,11)<=sys.version_info[:2]<=(3,13) if is_factory else sys.version_info[:2]==(3,11)
        if sys.version_info[:2]!=(3,11): print('NOTE: factory/structural tooling only; physical project runtime requires Python 3.11.')
        if a.launch:
            if not supported: raise RuntimeError('Launch requires Python 3.11 for selected projects or Python 3.11–3.13 for factory/discovery')
            claude=shutil.which('claude')
            if not claude: raise RuntimeError('Claude Code CLI not installed or not on PATH')
            # Launch executable only; no permission overrides, no prompt or credentials supplied.
            if os.name=='nt' and Path(claude).suffix.lower() in ('.cmd','.bat'): raise RuntimeError('Use native Claude executable or start Claude from activated terminal after preflight')
            return subprocess.call([claude],cwd=ROOT)
        return 0
    except (OSError,ValueError,RuntimeError,subprocess.TimeoutExpired) as e:
        p.exit(2,f'Preflight blocked: {e}\nRepair PATH/policy outside Claude, then retry. Never bypass hooks.\n')
if __name__=='__main__': raise SystemExit(main())
