$ErrorActionPreference = "Stop"

$LocalPython = Get-Command python -ErrorAction SilentlyContinue
$BundledPython = Join-Path $env:USERPROFILE ".cache\codex-runtimes\codex-primary-runtime\dependencies\python\python.exe"

if ($LocalPython) {
  & $LocalPython.Source server.py
} elseif (Test-Path $BundledPython) {
  & $BundledPython server.py
} else {
  Write-Host "Python was not found. Install Python or run this inside Codex Desktop."
  exit 1
}
