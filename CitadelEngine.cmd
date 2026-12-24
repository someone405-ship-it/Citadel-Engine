@echo off
setlocal
cd /d "%~dp0"
title Citadel Engine
where py >nul 2>&1 && (
  py -3 launch_desktop.py %*
  exit /b %ERRORLEVEL%
)
where python >nul 2>&1 && (
  python launch_desktop.py %*
  exit /b %ERRORLEVEL%
)
echo Citadel Engine needs Python 3.11+ on PATH.
pause
exit /b 1
