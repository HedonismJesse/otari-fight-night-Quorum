param(
  [Parameter(Mandatory=$true)][ValidateSet('fight','card','team','prompt','closer','face')][string]$Shot,
  [int]$Seconds = 0,
  [int]$Countdown = 5,
  [switch]$LaunchFight
)
$ErrorActionPreference = 'Stop'
$defaultSeconds = @{ fight=330; card=55; team=40; prompt=25; closer=20; face=40 }
if ($Seconds -le 0) { $Seconds = $defaultSeconds[$Shot] }
if ($LaunchFight -and $Countdown -eq 5) { $Countdown = 12 }
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$outDir = Join-Path $root 'captures'
New-Item -ItemType Directory -Force -Path $outDir | Out-Null
$out = Join-Path $outDir "$Shot.mp4"
Write-Host "Preparing to record $Shot for $Seconds seconds."
Write-Host "Arrange ONLY the intended window/content on the primary display. Do not show .env or secrets."
if ($LaunchFight) { Write-Host "The fight terminal will open after recording starts. Maximize it immediately and leave it visible." }
for ($i=$Countdown; $i -gt 0; $i--) { Write-Host "starting in $i..."; Start-Sleep -Seconds 1 }
Write-Host "Recording to $out"
# Primary display on this machine: 2560x1440 at +0,+0. Full-display capture is
# intentional: it keeps the recorder simple and honest; arrange the screen first.
if ($LaunchFight) {
  & (Join-Path $root 'backup_frozen_card.ps1')
  $ffmpegArgs = "-hide_banner -loglevel warning -y -f gdigrab -framerate 30 -video_size 2560x1440 -offset_x 0 -offset_y 0 -draw_mouse 1 -i desktop -t $Seconds -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p -movflags +faststart `"$out`""
  $rec = Start-Process -FilePath ffmpeg -ArgumentList $ffmpegArgs -WindowStyle Hidden -PassThru
  Start-Sleep -Seconds 1
  Start-Process -FilePath cmd.exe -ArgumentList '/k', (Join-Path $root 'launch_fight_visible.cmd')
  try {
    Wait-Process -Id $rec.Id
  } finally {
    & (Join-Path $root 'restore_frozen_card.ps1')
  }
} else {
  ffmpeg -hide_banner -loglevel warning -y `
    -f gdigrab -framerate 30 -video_size 2560x1440 -offset_x 0 -offset_y 0 -draw_mouse 1 -i desktop `
    -t $Seconds -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p -movflags +faststart $out
}
Write-Host "Finished $out"
