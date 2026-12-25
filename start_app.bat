:: Citadel Engine - visible launcher (used when a silent pythonw start is not possible).
:: Installs nothing that is not already bundled: the WebSocket bridge uses the
:: vendored `websockets` copy in third_party\python, and the desktop window uses
:: the default browser or the optional PyQt6-WebEngine package.
:: The Microsoft Edge WebView2 Runtime is NOT required.
@echo off
setlocal enabledelayedexpansion
chcp 65001 >nul
title Citadel Engine
cd /d "%~dp0"

if not exist "%~dp0app.py" (
    echo   ERROR: app.py not found.
    echo   Extract the whole ZIP first, then run CitadelEngine.vbs.
    pause
    exit /b 1
)
if not exist "%~dp0launch_desktop.py" (
    echo   ERROR: launch_desktop.py not found.
    pause
    exit /b 1
)

set "PY="
where py >nul 2>nul && set "PY=py -3"
call :validate_py && goto :found
set "PY=python"
call :validate_py && goto :found

for %%R in ("%LOCALAPPDATA%\Programs\Python" "%ProgramFiles%" "%ProgramFiles(x86)%") do (
    if exist "%%~R" (
        for /f "delims=" %%D in ('dir /b /ad /o-n "%%~R\Python3*" 2^>nul') do (
            if exist "%%~R\%%D\python.exe" (
                set PY="%%~R\%%D\python.exe"
                call :validate_py && goto :found
            )
        )
    )
)

echo   Python 3.9+ was not found.
echo   Install it from https://www.python.org/downloads/
echo   Tick "Add python.exe to PATH", then run CitadelEngine.vbs again.
pause
exit /b 1

:found
rem The bridge ships its own pure-Python websockets copy. Only fall back to
rem pip when that bundled copy is missing (e.g. a trimmed-down package).
%PY% -c "import websockets" >nul 2>nul
if errorlevel 1 (
    if exist "%~dp0third_party\python\websockets\__init__.py" (
        echo   Using the bundled websockets copy.
    ) else (
        echo   Installing websockets...
        %PY% -m pip install --user websockets
        if errorlevel 1 (
            echo   Could not install websockets. The app will not start.
            pause
            exit /b 1
        )
    )
)

for /f "delims=" %%W in ('call %PY% -c "import os, sys; w=os.path.join(os.path.dirname(sys.executable), 'pythonw.exe'); print(w if os.path.isfile(w) else sys.executable)"') do set "PYW=%%W"

start "" "%PYW%" "%~dp0launch_desktop.py" %*
exit /b 0

:validate_py
%PY% -c "import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)" >nul 2>nul
exit /b %errorlevel%
