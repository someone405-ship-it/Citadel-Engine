# Register Citadel Engine in Start Menu + Apps & Features (current user)
$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
if (-not (Test-Path (Join-Path $Root "CitadelEngine.exe"))) {
  $Root = Get-Location
}
Set-Location $Root
$py = Get-Command python -ErrorAction SilentlyContinue
if (-not $py) { $py = Get-Command py -ErrorAction SilentlyContinue }
if (-not $py) { Write-Error "Python not found on PATH"; exit 1 }
& $py.Source -c "import windows_install; import json; print(json.dumps(windows_install.install(), indent=2))"
