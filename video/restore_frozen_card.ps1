# Restores fight-card.md/json and .env from the newest capture backup made by backup_frozen_card.ps1.
param([string]$BackupDir = '')
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
if ($BackupDir -eq '') {
  $BackupDir = Get-ChildItem $PSScriptRoot -Directory -Filter 'capture_card_backup_*' | Sort-Object Name -Descending | Select-Object -First 1 -ExpandProperty FullName
}
if (-not $BackupDir -or -not (Test-Path $BackupDir)) { throw 'no capture_card_backup_* directory found' }
foreach ($name in @('fight-card.md','fight-card.json','.env')) {
  $src = Join-Path $BackupDir $name
  if (Test-Path $src) { Copy-Item $src (Join-Path $root $name) -Force }
}
Write-Output "restored_from=$BackupDir"
