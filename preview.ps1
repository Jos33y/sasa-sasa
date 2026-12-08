# SASA Properties: preview the site on your laptop (Windows PowerShell)
# Usage, from the sasa-site folder:  .\preview.ps1
# Rebuilds the pages if Python is installed, then serves the site at http://localhost:8000
$ErrorActionPreference = 'Stop'
Set-Location $PSScriptRoot

$py = Get-Command python -ErrorAction SilentlyContinue
if ($py) {
    Write-Host 'Building pages...' -ForegroundColor Cyan
    python tools/build.py
} else {
    Write-Host 'Python not found, using the pages already built in dist/.' -ForegroundColor Yellow
}

Start-Process 'http://localhost:8000'
if (Get-Command npx -ErrorAction SilentlyContinue) {
    Write-Host 'Serving on http://localhost:8000 (Ctrl+C to stop)' -ForegroundColor Green
    npx --yes serve dist -l 8000
} elseif ($py) {
    Write-Host 'Serving on http://localhost:8000 (Ctrl+C to stop)' -ForegroundColor Green
    python -m http.server 8000 --directory dist
} else {
    Write-Host 'Install Node 20 or Python 3 to preview the site.' -ForegroundColor Red
}
