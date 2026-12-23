@echo off
setlocal
cd /d "%~dp0"
where python >nul 2>&1
if errorlevel 1 (
  echo Python 3.11+ required
  pause
  exit /b 1
)
if exist requirements-desktop.txt python -m pip install -q -r requirements-desktop.txt 2>nul
python app.py
if errorlevel 1 pause
