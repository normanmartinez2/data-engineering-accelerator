#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
python3.11 -m venv .venv
.venv/bin/python -m pip install -e '.[test,spark,notebook,parquet]'

if [ -f requirements-profile-test.txt ]; then
    .venv/bin/python -m pip install -r requirements-profile-test.txt
fi
