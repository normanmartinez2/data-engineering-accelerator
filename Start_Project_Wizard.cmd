@echo off
setlocal
cd /d "%~dp0"
if exist ".venv\Scripts\python.exe" (
  ".venv\Scripts\python.exe" -c "import yaml; import sys; assert (3,11) <= sys.version_info[:2] < (3,14)" >nul 2>&1
  if not errorlevel 1 (
    ".venv\Scripts\python.exe" -m scripts.project_wizard
    goto finish
  )
)
py -3.11 -c "import yaml" >nul 2>&1
if not errorlevel 1 (
  py -3.11 -m scripts.project_wizard
  goto finish
)
python -c "import yaml; import sys; assert (3,11) <= sys.version_info[:2] < (3,14)" >nul 2>&1
if not errorlevel 1 (
  python -m scripts.project_wizard
  goto finish
)
echo A supported Python installation with PyYAML is required.
if exist ".venv" (
  echo Existing .venv will not be modified. Activate it and install PyYAML manually.
  goto finish
)
set /p "ANSWER=Create .venv with Python 3.11 and install PyYAML? [y/N]: "
if /I not "%ANSWER%"=="Y" goto finish
echo Creating virtual environment...
py -3.11 -m venv .venv
if errorlevel 1 goto failed
".venv\Scripts\python.exe" -m pip install "PyYAML>=6,<7"
if errorlevel 1 goto failed
".venv\Scripts\python.exe" -m scripts.project_wizard
goto finish
:failed
echo Setup failed. Verify Python 3.11 and package index connectivity. No project initialized.
:finish
pause
endlocal
