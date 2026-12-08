$ErrorActionPreference = 'Stop'

Write-Host ""
Write-Host "  SASA site - Install {ID}: {TITLE}" -ForegroundColor Cyan
Write-Host ""

$root = (Get-Location).Path
if (-not (Test-Path (Join-Path $root 'data\site.json'))) { Write-Host "  [ABORT] Run this from the sasa-site folder." -ForegroundColor Red; exit 1 }
$patch = Join-Path $root 'payload\patch-{ID}.py'
if (-not (Test-Path $patch)) { Write-Host "  [ABORT] payload\patch-{ID}.py is missing." -ForegroundColor Red; exit 1 }

$dirty = git status --porcelain 2>$null
if ($dirty) { Write-Host "  [WARN] You have uncommitted changes. Commit or stash them first so you can review this patch on its own." -ForegroundColor Yellow; Write-Host "" }

Write-Host "  Checking every file before writing anything:" -ForegroundColor White
python $patch --check
if ($LASTEXITCODE -ne 0) { Write-Host ""; Write-Host "  Nothing was changed." -ForegroundColor Yellow; exit 1 }

Write-Host ""
$answer = Read-Host "  Apply these changes? (y/n)"
if ($answer -ne 'y') { Write-Host "  Cancelled. Nothing was changed." -ForegroundColor Yellow; exit 0 }

Write-Host ""
python $patch
if ($LASTEXITCODE -ne 0) { Write-Host "  [ABORT] Patch failed." -ForegroundColor Red; exit 1 }

Remove-Item (Join-Path $root 'payload') -Recurse -Force
Write-Host ""
Write-Host "  Building to check it:" -ForegroundColor White
python tools\build.py
Write-Host ""
Write-Host "  Done. Preview:  python -m http.server 8000 --directory dist" -ForegroundColor Green
Write-Host "  After you review and commit:  powershell -ExecutionPolicy Bypass -File cleanup-{ID}.ps1" -ForegroundColor Green
Write-Host ""
