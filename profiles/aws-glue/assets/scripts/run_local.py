"""Backward-compatible AWS-only entrypoint. No cloud calls."""
from pathlib import Path
from scripts.profile_registry import require_active
from scripts.platforms.aws_glue import run_local as _execute

ROOT = Path(__file__).resolve().parents[1]


def main():
    require_active(ROOT, "aws-glue")
    return _execute(ROOT)


if __name__ == "__main__":
    main()
