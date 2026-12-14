#!/usr/bin/env sh
set -eu
cd "$(dirname "$0")"
for py in .venv/bin/python python3.11 python3; do
  if command -v "$py" >/dev/null 2>&1 && "$py" -c 'import yaml,sys; assert (3,11)<=sys.version_info[:2]<(3,14)' >/dev/null 2>&1; then
    exec "$py" -m scripts.project_wizard
  fi
done
printf '%s\n' 'Python 3.11–3.13 and PyYAML are required. No environment has been modified.' 'Create or activate a factory virtual environment and install PyYAML, then run this launcher again.'
exit 1
