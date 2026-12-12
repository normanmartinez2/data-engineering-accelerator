$ErrorActionPreference = 'Stop'
Set-Location (Split-Path -Parent $PSScriptRoot)
if (!(Test-Path .venv)) { py -3.11 -m venv .venv; if ($LASTEXITCODE) { exit $LASTEXITCODE } }
& .\.venv\Scripts\python.exe -m pip install -e '.[test,spark,notebook,parquet]'
if ($LASTEXITCODE) { exit $LASTEXITCODE }

if (Test-Path requirements-profile-test.txt) {
    & .\.venv\Scripts\python.exe -m pip install -r requirements-profile-test.txt
    if ($LASTEXITCODE) { exit $LASTEXITCODE }
}
