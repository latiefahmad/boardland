param()

# AmbilKalender.ps1 - ambil umpan iCal/ICS untuk Classic Board.
#
# Sumber dibaca dari %APPDATA%\Rainmeter\ClassicBoard.kalender.txt.
# Sumber boleh berupa URL http/https/webcal atau path berkas lokal.
# Hasil disimpan di ClassicBoard.kalender.ics, lalu dibaca oleh
# classicboard.lua. Status ditulis ke ClassicBoard.kalender.status
# dengan format:
#   OK|yyyy-MM-dd HH:mm:ss|ukuran
#   GAGAL|pesan singkat
#   KOSONG|sumber belum diisi

$ErrorActionPreference = 'Stop'
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12

$Settings = Join-Path $env:APPDATA 'Rainmeter'
New-Item -ItemType Directory -Force -Path $Settings | Out-Null

$SourcePath = Join-Path $Settings 'ClassicBoard.kalender.txt'
$CachePath = Join-Path $Settings 'ClassicBoard.kalender.ics'
$StatusPath = Join-Path $Settings 'ClassicBoard.kalender.status'
$TempPath = Join-Path $Settings 'ClassicBoard.kalender.tmp'
$LogPath = Join-Path $Settings 'ClassicBoard.kalender.log'

function Write-Status([string]$line) {
  [IO.File]::WriteAllText($StatusPath, $line,
    (New-Object System.Text.UTF8Encoding($false)))
}

function Write-Log([string]$line) {
  try {
    $stamp = (Get-Date).ToString('yyyy-MM-dd HH:mm:ss')
    [IO.File]::AppendAllText($LogPath, "$stamp  $line`r`n",
      (New-Object System.Text.UTF8Encoding($false)))
  } catch { }
}

function One-Line([string]$text) {
  if ($null -eq $text) { return '' }
  $clean = $text -replace '[\r\n]+', ' '
  $clean = $clean.Trim()
  if ($clean.Length -gt 180) { $clean = $clean.Substring(0, 180) }
  return $clean
}

$source = ''
if (Test-Path -LiteralPath $SourcePath) {
  $source = ([IO.File]::ReadAllText($SourcePath, [Text.Encoding]::UTF8)).Trim()
}
if ([string]::IsNullOrWhiteSpace($source)) {
  Write-Status 'KOSONG|Sumber kalender belum diisi.'
  exit 0
}

$source = [Environment]::ExpandEnvironmentVariables($source)
$isUrl = $source -match '^(https?)://'
$isWebcal = $source -match '^webcal://'
if ($isWebcal) {
  $source = 'https://' + $source.Substring(9)
  $isUrl = $true
}

try {
  if (Test-Path -LiteralPath $TempPath) {
    Remove-Item -LiteralPath $TempPath -Force -ErrorAction SilentlyContinue
  }

  if ($isUrl) {
    $headers = @{ 'User-Agent' = 'BoardLand/1.0 (ClassicBoard)' }
    Invoke-WebRequest -Uri $source -OutFile $TempPath -UseBasicParsing `
      -TimeoutSec 45 -MaximumRedirection 5 -Headers $headers
  } elseif (Test-Path -LiteralPath $source) {
    Copy-Item -LiteralPath $source -Destination $TempPath -Force
  } elseif ($source -match '^\\\\') {
    Copy-Item -LiteralPath $source -Destination $TempPath -Force
  } else {
    throw 'Sumber bukan URL atau berkas yang ditemukan.'
  }

  if (-not (Test-Path -LiteralPath $TempPath)) {
    throw 'Berkas kalender tidak terunduh.'
  }
  $info = Get-Item -LiteralPath $TempPath
  if ($info.Length -le 0) { throw 'Berkas kalender kosong.' }
  if ($info.Length -gt 12MB) { throw 'Berkas kalender terlalu besar (maks 12 MB).' }

  $head = [IO.File]::ReadAllText($TempPath, [Text.Encoding]::UTF8)
  if ($head.IndexOf('BEGIN:VCALENDAR', [StringComparison]::OrdinalIgnoreCase) -lt 0) {
    throw 'Isi berkas bukan kalender iCal/ICS.'
  }

  Move-Item -LiteralPath $TempPath -Destination $CachePath -Force
  $stamp = (Get-Date).ToString('yyyy-MM-dd HH:mm:ss')
  $size = (Get-Item -LiteralPath $CachePath).Length
  Write-Status "OK|$stamp|$size"
  Write-Log "OK $source ($size byte)"
  exit 0
}
catch {
  if (Test-Path -LiteralPath $TempPath) {
    Remove-Item -LiteralPath $TempPath -Force -ErrorAction SilentlyContinue
  }
  $message = One-Line $_.Exception.Message
  if ($message -eq '') { $message = 'Sinkron kalender gagal.' }
  Write-Status "GAGAL|$message"
  Write-Log "GAGAL $source : $message"
  exit 0
}
