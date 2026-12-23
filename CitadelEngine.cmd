@echo off
setlocal
cd /d "%~dp0"
title Citadel Engine

rem Portable ZIP layout: prefer the built EXE next to this script.
if exist "%~dp0CitadelEngine.exe" (
  start "" "%~dp0CitadelEngine.exe" %*
  exit /b 0
)

rem Source / developer layout: run with Python.
where py >nul 2>&1 && (
  py -3 app.py %*
  exit /b %ERRORLEVEL%
)
where python >nul 2>&1 && (
  python app.py %*
  exit /b %ERRORLEVEL%
)
echo Citadel Engine needs CitadelEngine.exe (from the release ZIP) or Python 3.11+ on PATH.
echo If the window closed instantly, open logs\app_error.log next to the EXE.
echo Also install Microsoft Edge WebView2 Runtime.
pause
exit /b 1
