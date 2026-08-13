# Cline AutoPilot demo GIF generator (portable)
# Creates a terminal-style demo and assembles assets/demo.gif.
#
# Requirements:
#   - Windows PowerShell (System.Drawing) OR PowerShell 7 on any OS
#   - ffmpeg in PATH (https://ffmpeg.org)
#
# Usage (from the assets directory):
#   powershell -ExecutionPolicy Bypass -File gen_demo.ps1

$ErrorActionPreference = "Stop"

Add-Type -AssemblyName System.Drawing

$assetsDir = $PSScriptRoot
if (-not $assetsDir) { $assetsDir = (Get-Location).Path }
$gifPath = Join-Path $assetsDir "demo.gif"
$frameDir = Join-Path $env:TEMP ("autopilot_frames_" + [guid]::NewGuid().ToString("N"))
New-Item -ItemType Directory -Path $frameDir | Out-Null

# --- ffmpeg lookup: PATH first, then FFMPEG env var ---
$ffmpeg = (Get-Command ffmpeg -ErrorAction SilentlyContinue)
if (-not $ffmpeg -and $env:FFMPEG) {
  $cand = Join-Path $env:FFMPEG "ffmpeg.exe"
  if (Test-Path $cand) { $ffmpeg = Get-Command $cand }
}
if (-not $ffmpeg) {
  Write-Error "ffmpeg not found. Install it and add to PATH, or set FFMPEG env var to its bin dir."
}
$ffmpegPath = $ffmpeg.Source

$width = 900
$height = 500
$font = New-Object System.Drawing.Font("Consolas", 18)
$fontTitle = New-Object System.Drawing.Font("Consolas", 13)

$bg     = [System.Drawing.Color]::FromArgb(15, 23, 42)     # #0f172a
$text   = [System.Drawing.Color]::FromArgb(226, 232, 240)  # #e2e8f0
$accent = [System.Drawing.Color]::FromArgb(56, 189, 248)   # #38bdf8
$green  = [System.Drawing.Color]::FromArgb(74, 222, 128)   # #4ade80
$border = [System.Drawing.Color]::FromArgb(51, 65, 85)     # #334155
$dim    = [System.Drawing.Color]::FromArgb(148, 163, 184)  # #94a3b8

$lines = @(
  "cd ~/my-project",
  "python _autopilot/start.py --auto",
  "",
  "  [1/8] Initialization",
  "        Stack detected: Python + Streamlit, PostgreSQL",
  "        .clinerules/ created",
  "  [2/8] Scanning project...",
  "  [3/8] Discovery - found 3 relevant rules from GitHub",
  "  [4/8] Onboarding - 2 safe rules installed",
  "  [5/8] RULES_INDEX.md generated",
  "  [6/8] Validation: OK",
  "  [7/8] Evaluation: 2 rules in use, 1 outdated",
  "  [8/8] NAPOMINALKA.md written",
  "  Done. Cline is now following the rules."
)

function Draw-Frame([int]$idx) {
  $bmp = New-Object System.Drawing.Bitmap($width, $height)
  $g = [System.Drawing.Graphics]::FromImage($bmp)
  $g.SmoothingMode = [System.Drawing.Drawing2D.SmoothingMode]::AntiAlias
  $g.TextRenderingHint = [System.Drawing.Text.TextRenderingHint]::AntiAliasGridFit
  $g.Clear($bg)

  $pen = New-Object System.Drawing.Pen($border, 2)
  $g.DrawRectangle($pen, 8, 8, $width - 16, $height - 16)

  $titleBrush = New-Object System.Drawing.SolidBrush($dim)
  $g.DrawString("Cline AutoPilot - demo", $fontTitle, $titleBrush, 26, 16)

  $x = 30
  $y = 62
  for ($i = 0; $i -le $idx; $i++) {
    $line = $lines[$i]
    $brush = New-Object System.Drawing.SolidBrush($text)
    if ($line -match '^\s*\[') { $brush = New-Object System.Drawing.SolidBrush($accent) }
    if ($line -match '^cd |^python ') { $brush = New-Object System.Drawing.SolidBrush($dim) }
    if ($line -match '^Done') { $brush = New-Object System.Drawing.SolidBrush($green) }
    $g.DrawString($line, $font, $brush, $x, $y)
    $y += 30
  }

  if ($idx -ge 1) {
    $last = $lines[$idx]
    $curPen = New-Object System.Drawing.Pen($accent, 3)
    $lineY = 62 + ($idx - 1) * 30
    $g.DrawLine($curPen, $x + $g.MeasureString($last, $font).Width, $lineY, $x + $g.MeasureString($last, $font).Width + 14, $lineY)
    $curPen.Dispose()
  }

  $g.Dispose()
  $pen.Dispose()
  $titleBrush.Dispose()

  $file = Join-Path $frameDir ("frame_{0:D3}.png" -f $idx)
  $bmp.Save($file, [System.Drawing.Imaging.ImageFormat]::Png)
  $bmp.Dispose()
}

for ($i = 0; $i -lt $lines.Count; $i++) { Draw-Frame $i }

$ffmpegArgs = @("-y", "-framerate", "2", "-i", (Join-Path $frameDir "frame_%03d.png"),
                "-vf", "split[s0][s1];[s0]palettegen[p];[s1][p]paletteuse",
                "-loop", "0", $gifPath)
$p = Start-Process -FilePath $ffmpegPath -ArgumentList $ffmpegArgs -Wait -NoNewWindow -PassThru
if ($p.ExitCode -ne 0) { throw "ffmpeg failed with exit code $($p.ExitCode)" }

Remove-Item $frameDir -Recurse -Force
$size = (Get-Item $gifPath).Length
Write-Output ("demo.gif updated: {0} bytes" -f $size)
