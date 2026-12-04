param(
  [Parameter(Mandatory = $true)][string]$Dir,
  [Parameter(Mandatory = $true)][string]$OutDir,
  [string]$Source = ''
)

# Foto polaroid Papan Kerja.
# Skrip ini membaca perintah.txt, memotong/menyesuaikan foto, lalu menulis
# PNG transparan yang dipasang di atas bingkai polaroid oleh Rainmeter.
# Foto asli tidak diubah. Salinan render disimpan di folder Papan Kerja.foto.

$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing
Add-Type -AssemblyName System.Windows.Forms

$inv = [Globalization.CultureInfo]::InvariantCulture
New-Item -ItemType Directory -Force -Path $Dir | Out-Null
New-Item -ItemType Directory -Force -Path $OutDir | Out-Null

$cmdPath = Join-Path $Dir 'perintah.txt'
$resPath = Join-Path $Dir 'hasil.txt'
$logPath = Join-Path $Dir 'log.txt'

$geo = @{
  1 = @{ Outer = 127.2; Angle = -6.0; CX = 589.2710925967093; CY = 333.6591635300226 }
  2 = @{ Outer = 122.4; Angle =  4.0; CX = 775.9533699164366; CY = 348.0263082571939 }
  3 = @{ Outer = 124.8; Angle = -3.0; CX = 960.6347716725762; CY = 330.0148010246506 }
}

function Write-Result([hashtable]$data) {
  $order = @('ok', 'slot', 'action', 'err', 'zoom', 'ox', 'oy', 'img')
  $lines = New-Object System.Collections.Generic.List[string]
  foreach ($k in $order) {
    if ($data.ContainsKey($k)) { $lines.Add("$k=$($data[$k])") }
  }
  foreach ($k in $data.Keys) {
    if ($order -notcontains $k) { $lines.Add("$k=$($data[$k])") }
  }
  [IO.File]::WriteAllLines($resPath, $lines.ToArray(), (New-Object System.Text.UTF8Encoding($false)))
}

function Read-KV([string]$path) {
  $h = @{}
  if (Test-Path -LiteralPath $path) {
    foreach ($line in [IO.File]::ReadAllLines($path, [Text.Encoding]::UTF8)) {
      $i = $line.IndexOf('=')
      if ($i -gt 0) {
        $h[$line.Substring(0, $i)] = $line.Substring($i + 1)
      }
    }
  }
  return $h
}

function To-Double([string]$s, [double]$fallback) {
  if ([string]::IsNullOrWhiteSpace($s)) { return $fallback }
  $v = 0.0
  if ([double]::TryParse($s, [Globalization.NumberStyles]::Float, $inv, [ref]$v)) {
    return $v
  }
  return $fallback
}

function Format-Num([double]$v) {
  return $v.ToString('0.####', $inv)
}

function Write-Sidecar([string]$path, [string]$src, [double]$zoom, [double]$ox, [double]$oy, [string]$img) {
  $lines = @(
    "src=$src",
    "zoom=$(Format-Num $zoom)",
    "ox=$(Format-Num $ox)",
    "oy=$(Format-Num $oy)",
    "img=$img"
  )
  [IO.File]::WriteAllLines($path, $lines, (New-Object System.Text.UTF8Encoding($false)))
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
    $bmp = [Drawing.Bitmap]::new($img.Width, $img.Height, [Drawing.Imaging.PixelFormat]::Format32bppArgb)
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

function New-Cache([Drawing.Bitmap]$bmp, [string]$path) {
  $max = 1600.0
  $ratio = [Math]::Min(1.0, $max / [Math]::Max($bmp.Width, $bmp.Height))
  $w = [int][Math]::Max(1, [Math]::Round($bmp.Width * $ratio))
  $h = [int][Math]::Max(1, [Math]::Round($bmp.Height * $ratio))
  $dst = [Drawing.Bitmap]::new($w, $h, [Drawing.Imaging.PixelFormat]::Format32bppArgb)
  $g = [Drawing.Graphics]::FromImage($dst)
  $g.InterpolationMode = [Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
  $g.PixelOffsetMode = [Drawing.Drawing2D.PixelOffsetMode]::HighQuality
  $g.CompositingQuality = [Drawing.Drawing2D.CompositingQuality]::HighQuality
  $g.SmoothingMode = [Drawing.Drawing2D.SmoothingMode]::AntiAlias
  $g.Clear([Drawing.Color]::White)
  $g.DrawImage($bmp, 0, 0, $w, $h)
  $g.Dispose()
  $dst.Save($path, [Drawing.Imaging.ImageFormat]::Png)
  $dst.Dispose()
}

function Render-Photo([int]$slot, [string]$cachePath, [string]$outPath, [double]$zoom, [double]$ox, [double]$oy) {
  $g0 = $geo[$slot]
  $scale = 3.0
  $canvas = 420
  $outer = $g0.Outer * $scale
  $border = 2.4 * $scale
  $inner = $outer - 2.0 * $border

  $src = Load-Bitmap $cachePath
  try {
    $fit = [Math]::Min($inner / $src.Width, $inner / $src.Height)
    $drawScale = $fit * $zoom
    $dw = $src.Width * $drawScale
    $dh = $src.Height * $drawScale
    $slackX = $inner - $dw
    $slackY = $inner - $dh
    $dx = $slackX / 2.0 + ($ox * $slackX / 2.0)
    $dy = $slackY / 2.0 + ($oy * $slackY / 2.0)

    $bmp = [Drawing.Bitmap]::new($canvas, $canvas, [Drawing.Imaging.PixelFormat]::Format32bppArgb)
    $g = [Drawing.Graphics]::FromImage($bmp)
    $g.SmoothingMode = [Drawing.Drawing2D.SmoothingMode]::AntiAlias
    $g.InterpolationMode = [Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
    $g.PixelOffsetMode = [Drawing.Drawing2D.PixelOffsetMode]::HighQuality
    $g.CompositingQuality = [Drawing.Drawing2D.CompositingQuality]::HighQuality
    $g.Clear([Drawing.Color]::Transparent)
    $g.TranslateTransform($canvas / 2.0, $canvas / 2.0)
    $g.RotateTransform($g0.Angle)

    $ink = [Drawing.SolidBrush]::new([Drawing.Color]::FromArgb(255, 42, 29, 20))
    $paper = [Drawing.SolidBrush]::new([Drawing.Color]::FromArgb(255, 255, 250, 240))
    $outerRect = [Drawing.RectangleF]::new(-$outer / 2.0, -$outer / 2.0, $outer, $outer)
    $innerRect = [Drawing.RectangleF]::new(-$inner / 2.0, -$inner / 2.0, $inner, $inner)
    $g.FillRectangle($ink, $outerRect)
    $g.FillRectangle($paper, $innerRect)
    $g.SetClip($innerRect)

    $left = -$inner / 2.0 + $dx
    $top = -$inner / 2.0 + $dy
    $destPoints = [Drawing.PointF[]]@(
      [Drawing.PointF]::new($left, $top),
      [Drawing.PointF]::new($left + $dw, $top),
      [Drawing.PointF]::new($left, $top + $dh)
    )
    $attr = [Drawing.Imaging.ImageAttributes]::new()
    $attr.SetWrapMode([Drawing.Drawing2D.WrapMode]::TileFlipXY)
    $srcRect = [Drawing.RectangleF]::new(0, 0, $src.Width, $src.Height)
    $g.DrawImage($src, $destPoints, $srcRect, [Drawing.GraphicsUnit]::Pixel, $attr)

    $g.ResetClip()
    $g.Dispose()
    $bmp.Save($outPath, [Drawing.Imaging.ImageFormat]::Png)
    $bmp.Dispose()
    $attr.Dispose()
    $ink.Dispose()
    $paper.Dispose()
  } finally {
    $src.Dispose()
  }
}

$action = ''
$slot = 1
$result = @{ ok = '0'; slot = '1'; action = ''; err = '' }
$sidePath = Join-Path $Dir 'foto1.txt'
$cachePath = Join-Path $Dir 'sumber1.png'
$outPath = ''
$state = @{}
$zoom = 1.0
$ox = 0.0
$oy = 0.0
$img = ''

try {
  $cmd = Read-KV $cmdPath
  if ($cmd.ContainsKey('slot')) { [void][int]::TryParse($cmd['slot'], [ref]$slot) }
  $action = [string]$cmd['action']
  if (-not $geo.ContainsKey($slot)) {
    throw 'Slot foto tidak dikenal.'
  }
  $result.slot = [string]$slot
  $result.action = $action
  $sidePath = Join-Path $Dir ("foto{0}.txt" -f $slot)
  $cachePath = Join-Path $Dir ("sumber{0}.png" -f $slot)
  $state = Read-KV $sidePath

  if ($action -eq 'hapus') {
    Get-ChildItem -LiteralPath $Dir -Filter ("foto{0}-*.png" -f $slot) -ErrorAction SilentlyContinue |
      Remove-Item -Force -ErrorAction SilentlyContinue
    Remove-Item -LiteralPath (Join-Path $OutDir ("polaroid{0}.png" -f $slot)) -Force -ErrorAction SilentlyContinue
    Remove-Item -LiteralPath $cachePath -Force -ErrorAction SilentlyContinue
    Remove-Item -LiteralPath $sidePath -Force -ErrorAction SilentlyContinue
    $result.ok = '1'
    $result.err = ''
    Write-Result $result
    exit 0
  }

  if ($action -eq 'pilih') {
    $chosen = $Source
    if ([string]::IsNullOrWhiteSpace($chosen)) {
      $dlg = New-Object System.Windows.Forms.OpenFileDialog
      $dlg.Title = "Pilih foto untuk polaroid $slot"
      $dlg.Filter = 'Berkas gambar|*.jpg;*.jpeg;*.png;*.bmp;*.gif;*.tif;*.tiff|Semua berkas|*.*'
      $dlg.CheckFileExists = $true
      $dlg.Multiselect = $false
      $dlg.RestoreDirectory = $true
      $answer = $dlg.ShowDialog()
      if ($answer -ne [System.Windows.Forms.DialogResult]::OK) {
        $result.err = ''
        Write-Result $result
        exit 0
      }
      $chosen = $dlg.FileName
    }

    if (-not (Test-Path -LiteralPath $chosen)) {
      throw 'Foto tidak ditemukan.'
    }
    $bmp = Load-Bitmap $chosen
    try {
      New-Cache $bmp $cachePath
    } finally {
      $bmp.Dispose()
    }
    $zoom = 1.0
    $ox = 0.0
    $oy = 0.0
    $state = @{ src = $chosen }
  } else {
    if (-not $state.ContainsKey('src') -or [string]::IsNullOrWhiteSpace($state['src'])) {
      throw 'Pilih foto dulu.'
    }
    if (-not (Test-Path -LiteralPath $cachePath)) {
      $srcPath = [string]$state['src']
      if (-not (Test-Path -LiteralPath $srcPath)) {
        throw 'Berkas foto asli tidak ditemukan. Pilih foto lagi.'
      }
      $bmp = Load-Bitmap $srcPath
      try {
        New-Cache $bmp $cachePath
      } finally {
        $bmp.Dispose()
      }
    }
    $zoom = To-Double ([string]$state['zoom']) 1.0
    $ox = To-Double ([string]$state['ox']) 0.0
    $oy = To-Double ([string]$state['oy']) 0.0
    switch ($action) {
      'zoomin'  { $zoom = [Math]::Min(3.0, $zoom + 0.1) }
      'zoomout' { $zoom = [Math]::Max(1.0, $zoom - 0.1) }
      'kiri'    { $ox = [Math]::Max(-1.0, $ox - 0.15) }
      'kanan'   { $ox = [Math]::Min(1.0, $ox + 0.15) }
      'atas'    { $oy = [Math]::Max(-1.0, $oy - 0.15) }
      'bawah'   { $oy = [Math]::Min(1.0, $oy + 0.15) }
      'tengah'  { $ox = 0.0; $oy = 0.0 }
      default   { throw 'Perintah foto tidak dikenal.' }
    }
  }

  $img = "polaroid{0}.png" -f $slot
  $outPath = Join-Path $OutDir $img
  Render-Photo $slot $cachePath $outPath $zoom $ox $oy
  Write-Sidecar $sidePath ([string]$state['src']) $zoom $ox $oy $img

  Get-ChildItem -LiteralPath $Dir -Filter ("foto{0}-*.png" -f $slot) -ErrorAction SilentlyContinue |
    Remove-Item -Force -ErrorAction SilentlyContinue

  $result.ok = '1'
  $result.err = ''
  $result.zoom = Format-Num $zoom
  $result.ox = Format-Num $ox
  $result.oy = Format-Num $oy
  $result.img = $img
  Write-Result $result
  exit 0
} catch {
  $msg = $_.Exception.Message
  if ([string]::IsNullOrWhiteSpace($msg)) { $msg = 'Foto gagal diproses.' }
  $msg = ($msg -replace '\r?\n', ' ').Trim()
  try {
    [IO.File]::WriteAllText($logPath, ("{0} slot={1} action={2} err={3}`r`n{4}`r`n" -f (Get-Date).ToString('s'), $slot, $action, $msg, $_.ScriptStackTrace), (New-Object System.Text.UTF8Encoding($false)))
  } catch {}
  $result.ok = '0'
  $result.err = $msg
  $result.action = $action
  $result.slot = [string]$slot
  Write-Result $result
  exit 1
}
