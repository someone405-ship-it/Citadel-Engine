@echo off
setlocal
cd /d "%~dp0"
title LUMA CASTLE - Local Preview

where py >nul 2>nul
if errorlevel 1 (
  echo Python Launcher was not found. Install Python 3.11 or newer from https://www.python.org/downloads/windows/
  pause
  exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
  echo [1/3] Creating the app environment...
  py -3 -m venv .venv
  if errorlevel 1 goto failed
)

echo [2/3] Installing or updating backend dependencies...
".venv\Scripts\python.exe" -m pip install --upgrade pip
if errorlevel 1 goto failed
".venv\Scripts\python.exe" -m pip install -r requirements.txt
if errorlevel 1 goto failed

rem Local preview binds only to localhost. Do not expose this dev server to the internet.
set APP_ENV=development
set APP_PASSWORD=
set APP_SECRET_KEY=local-preview-only-change-before-deploy
set COOKIE_SECURE=false

echo [3/3] Starting LUMA CASTLE at http://127.0.0.1:8000
start "LUMA CASTLE server" /D "%CD%" "%CD%\.venv\Scripts\python.exe" -m uvicorn backend.main:app --host 127.0.0.1 --port 8000
timeout /t 3 /nobreak >nul
start "" http://127.0.0.1:8000
echo.
echo The server is running in its own console window. Close that window to stop it.
pause
exit /b 0

:failed
echo.
echo Setup failed. Check the error above. Python 3.11+ is recommended.
pause
exit /b 1
