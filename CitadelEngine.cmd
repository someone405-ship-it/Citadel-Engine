@echo off
setlocal
cd /d "%~dp0"
if exist "CitadelEngine\CitadelEngine.exe" (
  start "" "CitadelEngine\CitadelEngine.exe"
) else if exist "dist\CitadelEngine\CitadelEngine.exe" (
  start "" "dist\CitadelEngine\CitadelEngine.exe"
) else (
  echo Citadel Engine EXE not found. Build first or extract the portable ZIP.
  pause
)
