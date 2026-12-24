# Remove Citadel Engine from Start Menu + Apps & Features
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
if (-not (Test-Path (Join-Path $Root "windows_install.py"))) {
  $Root = Get-Location
}
Set-Location $Root
$py = Get-Command python -ErrorAction SilentlyContinue
if (-not $py) { $py = Get-Command py -ErrorAction SilentlyContinue }
if (-not $py) { Write-Error "Python not found on PATH"; exit 1 }
& $py.Source -c "import windows_install; import json; print(json.dumps(windows_install.uninstall(), indent=2))"
