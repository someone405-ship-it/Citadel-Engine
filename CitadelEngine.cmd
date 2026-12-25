@echo off
setlocal
cd /d "%~dp0"
title Citadel Engine

rem Citadel Engine needs Python 3.9 or newer. The launcher never installs
rem pywebview and the app never needs the Microsoft Edge WebView2 Runtime -
rem the desktop window is the default browser or the optional PyQt6-WebEngine.

set "PY="
where py >nul 2>&1
if not errorlevel 1 set "PY=py -3"

if defined PY goto :try_py

where python >nul 2>&1
if not errorlevel 1 set "PY=python"

if defined PY goto :try_py

echo Citadel Engine needs Python 3.9+ on PATH.
echo Install it from https://www.python.org/downloads/ and tick "Add python.exe to PATH".
pause
exit /b 1

:try_py
%PY% -c "import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)" >nul 2>&1
if errorlevel 1 goto :bad_python

%PY% launch_desktop.py %*
exit /b %ERRORLEVEL%

:bad_python
echo Citadel Engine needs Python 3.9+ on PATH.
echo Install it from https://www.python.org/downloads/ and tick "Add python.exe to PATH".
pause
exit /b 1
