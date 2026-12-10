"""Backward-compatible AWS-only entrypoint. No cloud calls."""
from pathlib import Path
from scripts.profile_registry import require_active
from scripts.platforms.aws_glue import validate_metadata as _execute

ROOT = Path(__file__).resolve().parents[1]


def validate():
    require_active(ROOT, "aws-glue")
    return _execute(ROOT)


if __name__ == "__main__":
    validate()
