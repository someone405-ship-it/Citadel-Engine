@echo off
setlocal
cd /d "%~dp0"
title Citadel Engine 1.0.0
where py >nul 2>&1 && (
  py -3 app.py %*
  exit /b %ERRORLEVEL%
)
where python >nul 2>&1 && (
  python app.py %*
  exit /b %ERRORLEVEL%
)
echo Citadel Engine needs Python 3.11+ on PATH.
pause
exit /b 1
