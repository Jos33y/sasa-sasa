$ErrorActionPreference = 'Stop'

Write-Host ""
Write-Host "  SASA site - Cleanup {ID}: {TITLE}" -ForegroundColor Cyan
Write-Host ""

$root = (Get-Location).Path
if (-not (Test-Path (Join-Path $root 'data\site.json'))) { Write-Host "  [ABORT] Run this from the sasa-site folder." -ForegroundColor Red; exit 1 }

$dirty = git status --porcelain 2>$null | Where-Object { $_ -notmatch 'backup-{ID}|cleanup-{ID}|sasa-{ID}\.zip' }
if ($dirty) { Write-Host "  [WARN] You have uncommitted changes. Commit the patch first." -ForegroundColor Yellow }

$present = @()
Get-ChildItem -Path $root -Recurse -Force -File -Filter '*.backup-{ID}' -ErrorAction SilentlyContinue |
    Where-Object { $_.FullName -notmatch '\\(node_modules|dist|\.git)\\' } |
    ForEach-Object { $present += $_.FullName.Substring($root.Length + 1) }
foreach ($p in @('payload', 'sasa-{ID}.zip')) { if (Test-Path (Join-Path $root $p)) { $present += $p } }

if (-not $present.Count) { Write-Host "  Nothing to clean." -ForegroundColor Green; Remove-Item $MyInvocation.MyCommand.Path -Force; exit 0 }
foreach ($p in $present) { Write-Host "  [PRESENT] $p" }

Write-Host ""
$answer = Read-Host "  Delete these, and this cleanup script? (y/n)"
if ($answer -ne 'y') { Write-Host "  Cancelled." -ForegroundColor Yellow; exit 0 }
foreach ($p in $present) { Remove-Item (Join-Path $root $p) -Recurse -Force }
Remove-Item $MyInvocation.MyCommand.Path -Force
Write-Host ""
Write-Host "  Cleaned." -ForegroundColor Green
Write-Host ""
