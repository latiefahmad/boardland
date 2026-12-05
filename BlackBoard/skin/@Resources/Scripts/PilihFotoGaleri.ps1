param()

# PilihFotoGaleri.ps1 - pilih dan potong foto untuk galeri Black Board.
# Foto asli tidak diubah. Hasil render 320x424 disimpan di
# @Resources\Images\Foto\galeriN.png agar bisa dibaca Rainmeter.

$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing
Add-Type -AssemblyName System.Windows.Forms

$dataDir = Join-Path $env:APPDATA 'Rainmeter\BlackBoard.foto'
$imageDir = Join-Path $PSScriptRoot '..\Images\Foto'
$cmdPath = Join-Path $dataDir 'perintah.txt'
$resPath = Join-Path $dataDir 'hasil.txt'
$logPath = Join-Path $dataDir 'log.txt'

New-Item -ItemType Directory -Force -Path $dataDir | Out-Null
New-Item -ItemType Directory -Force -Path $imageDir | Out-Null

function Write-Result([hashtable]$data) {
  $order = @('ok', 'slot', 'err')
  $lines = New-Object System.Collections.Generic.List[string]
  foreach ($key in $order) {
    if ($data.ContainsKey($key)) { $lines.Add("$key=$($data[$key])") }
  }
  [IO.File]::WriteAllLines($resPath, $lines.ToArray(),
    (New-Object System.Text.UTF8Encoding($false)))
}

function Read-KV([string]$path) {
  $h = @{}
  if (Test-Path -LiteralPath $path) {
    foreach ($line in [IO.File]::ReadAllLines($path, [Text.Encoding]::UTF8)) {
      $i = $line.IndexOf('=')
      if ($i -gt 0) { $h[$line.Substring(0, $i)] = $line.Substring($i + 1) }
    }
  }
  return $h
}

function New-RoundedPath([Drawing.RectangleF]$rect, [float]$radius) {
  $path = New-Object Drawing.Drawing2D.GraphicsPath
  $d = $radius * 2
  $path.AddArc($rect.X, $rect.Y, $d, $d, 180, 90)
  $path.AddArc($rect.Right - $d, $rect.Y, $d, $d, 270, 90)
  $path.AddArc($rect.Right - $d, $rect.Bottom - $d, $d, $d, 0, 90)
  $path.AddArc($rect.X, $rect.Bottom - $d, $d, $d, 90, 90)
  $path.CloseFigure()
  return $path
}

function Get-Orientation([Drawing.Image]$img) {
  $ori = 1
  try {
    foreach ($pi in $img.PropertyItems) {
      if ($pi.Id -eq 0x0112 -and $pi.Value.Length -ge 2) {
        $ori = [BitConverter]::ToUInt16($pi.Value, 0)
        break
      }
    }
  } catch {
    $ori = 1
  }
  return $ori
}

function Load-Bitmap([string]$path) {
  $fs = [IO.File]::OpenRead($path)
  try {
    $img = [Drawing.Image]::FromStream($fs)
  } catch {
    $fs.Dispose()
    throw 'Foto tidak bisa dibaca.'
  }
  try {
    $ori = Get-Orientation $img
    $bmp = [Drawing.Bitmap]::new($img.Width, $img.Height,
      [Drawing.Imaging.PixelFormat]::Format32bppArgb)
    $g = [Drawing.Graphics]::FromImage($bmp)
    $g.DrawImage($img, 0, 0, $img.Width, $img.Height)
    $g.Dispose()
    switch ($ori) {
      2 { $bmp.RotateFlip([Drawing.RotateFlipType]::RotateNoneFlipX) }
      3 { $bmp.RotateFlip([Drawing.RotateFlipType]::Rotate180FlipNone) }
      4 { $bmp.RotateFlip([Drawing.RotateFlipType]::RotateNoneFlipY) }
      5 { $bmp.RotateFlip([Drawing.RotateFlipType]::Rotate90FlipX) }
      6 { $bmp.RotateFlip([Drawing.RotateFlipType]::Rotate90FlipNone) }
      7 { $bmp.RotateFlip([Drawing.RotateFlipType]::Rotate270FlipX) }
      8 { $bmp.RotateFlip([Drawing.RotateFlipType]::Rotate270FlipNone) }
    }
    return $bmp
  } finally {
    $img.Dispose()
    $fs.Dispose()
  }
}

function Render-Photo([Drawing.Bitmap]$source, [string]$outPath) {
  $canvasW, $canvasH = 320, 424
  $pad = 8
  $photoW, $photoH = 304, 408
  $radius = 36.0

  $canvas = [Drawing.Bitmap]::new($canvasW, $canvasH,
    [Drawing.Imaging.PixelFormat]::Format32bppArgb)
  $g = [Drawing.Graphics]::FromImage($canvas)
  $g.SmoothingMode = [Drawing.Drawing2D.SmoothingMode]::AntiAlias
  $g.InterpolationMode = [Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
  $g.PixelOffsetMode = [Drawing.Drawing2D.PixelOffsetMode]::HighQuality
  $g.CompositingQuality = [Drawing.Drawing2D.CompositingQuality]::HighQuality
  $g.Clear([Drawing.Color]::Transparent)

  # Bayangan lembut di belakang kartu.
  $shadowRect = [Drawing.RectangleF]::new($pad, $pad + 5, $photoW, $photoH)
  $shadowPath = New-RoundedPath $shadowRect ($radius + 4)
  $shadowBrush = [Drawing.SolidBrush]::new([Drawing.Color]::FromArgb(105, 0, 0, 0))
  $g.FillPath($shadowBrush, $shadowPath)
  $shadowBrush.Dispose()
  $shadowPath.Dispose()

  # Foto dipotong tengah mengikuti rasio kartu.
  $photoRect = [Drawing.RectangleF]::new($pad, $pad, $photoW, $photoH)
  $photoPath = New-RoundedPath $photoRect $radius
  $g.SetClip($photoPath)
  $scale = [Math]::Max($photoW / $source.Width, $photoH / $source.Height)
  $dw = $source.Width * $scale
  $dh = $source.Height * $scale
  $dx = $pad + ($photoW - $dw) / 2
  $dy = $pad + ($photoH - $dh) / 2
  $g.DrawImage($source, [float]$dx, [float]$dy, [float]$dw, [float]$dh)
  $g.ResetClip()

  # Bingkai gelap tipis, sama seperti foto bawaan.
  $borderPen = [Drawing.Pen]::new([Drawing.Color]::FromArgb(255, 48, 49, 56), 6)
  $borderPen.Alignment = [Drawing.Drawing2D.PenAlignment]::Inset
  $g.DrawPath($borderPen, $photoPath)
  $borderPen.Dispose()
  $photoPath.Dispose()
  $g.Dispose()

  if (Test-Path -LiteralPath $outPath) { Remove-Item -LiteralPath $outPath -Force }
  $canvas.Save($outPath, [Drawing.Imaging.ImageFormat]::Png)
  $canvas.Dispose()
}

$cmd = Read-KV $cmdPath
$slot = 1
if ($cmd.ContainsKey('slot')) { [void][int]::TryParse($cmd['slot'], [ref]$slot) }
if ($slot -lt 1 -or $slot -gt 3) { $slot = 1 }
Remove-Item -LiteralPath $cmdPath -Force -ErrorAction SilentlyContinue

$result = @{ ok = '0'; slot = [string]$slot; err = '' }

try {
  $dialog = New-Object System.Windows.Forms.OpenFileDialog
  $dialog.Title = "Pilih foto untuk galeri Black Board $slot"
  $dialog.Filter = 'Berkas gambar|*.jpg;*.jpeg;*.png;*.bmp;*.gif;*.tif;*.tiff|Semua berkas|*.*'
  $dialog.CheckFileExists = $true
  $dialog.Multiselect = $false
  $dialog.RestoreDirectory = $true

  $answer = $dialog.ShowDialog()
  if ($answer -ne [System.Windows.Forms.DialogResult]::OK) {
    $result.err = ''
    Write-Result $result
    exit 0
  }

  $source = Load-Bitmap $dialog.FileName
  try {
    $outPath = Join-Path $imageDir ("galeri{0}.png" -f $slot)
    Render-Photo $source $outPath
  } finally {
    $source.Dispose()
  }

  $side = @(
    "src=$($dialog.FileName)",
    "slot=$slot"
  )
  [IO.File]::WriteAllLines((Join-Path $dataDir ("foto{0}.txt" -f $slot)),
    $side, (New-Object System.Text.UTF8Encoding($false)))

  $result.ok = '1'
  $result.err = ''
  Write-Result $result
  exit 0
} catch {
  $msg = $_.Exception.Message
  if ([string]::IsNullOrWhiteSpace($msg)) { $msg = 'Foto gagal diproses.' }
  $msg = ($msg -replace '\r?\n', ' ').Trim()
  try {
    [IO.File]::WriteAllText($logPath,
      ("{0} slot={1} err={2}`r`n{3}`r`n" -f (Get-Date).ToString('s'), $slot, $msg,
        $_.ScriptStackTrace),
      (New-Object System.Text.UTF8Encoding($false)))
  } catch {}
  $result.ok = '0'
  $result.err = $msg
  Write-Result $result
  exit 1
}
