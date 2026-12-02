# Backs up the frozen submission card before a live capture fight overwrites it.
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$stamp = Get-Date -Format 'yyyyMMdd_HHmmss'
$dest = Join-Path $PSScriptRoot "capture_card_backup_$stamp"
New-Item -ItemType Directory -Path $dest | Out-Null
foreach ($name in @('fight-card.md','fight-card.json','.env')) {
  $src = Join-Path $root $name
  if (Test-Path $src) { Copy-Item $src (Join-Path $dest $name) }
}
Write-Output "backup=$dest"
