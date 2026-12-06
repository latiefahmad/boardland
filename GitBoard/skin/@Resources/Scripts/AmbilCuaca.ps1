param(
  [string]$DataDir = ''
)

# AmbilCuaca.ps1 - cuaca terkini dari Open-Meteo untuk Git Board.
# Lokasi dicari lewat geocoding Open-Meteo, lalu disimpan agar papan bisa
# memuat ulang tanpa mencari kota setiap kali.
#
# Mode "pilih" membaca kota dari perintah.txt; mode "muat" memakai lokasi
# yang tersimpan di daerah.txt.

$ErrorActionPreference = 'Stop'
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
Add-Type -AssemblyName System.Web

if ([string]::IsNullOrWhiteSpace($DataDir)) {
  $DataDir = Join-Path $env:APPDATA 'Rainmeter\GitBoard.cuaca'
}
New-Item -ItemType Directory -Force -Path $DataDir | Out-Null

$cmdPath = Join-Path $DataDir 'perintah.txt'
$cfgPath = Join-Path $DataDir 'daerah.txt'
$resPath = Join-Path $DataDir 'hasil.txt'
$cachePath = Join-Path $DataDir 'cuaca.txt'
$logPath = Join-Path $DataDir 'log.txt'

function Write-Result([hashtable]$data) {
  $order = @('ok', 'mode', 'err', 'suhu', 'kode', 'is_day', 'waktu', 'kota', 'daerah')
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

function Save-KV([string]$path, [hashtable]$data, [string[]]$order) {
  $lines = New-Object System.Collections.Generic.List[string]
  foreach ($key in $order) {
    if ($data.ContainsKey($key)) { $lines.Add("$key=$($data[$key])") }
  }
  [IO.File]::WriteAllLines($path, $lines.ToArray(),
    (New-Object System.Text.UTF8Encoding($false)))
}

function Find-City([string]$query) {
  $uri = 'https://geocoding-api.open-meteo.com/v1/search?name=' +
    [System.Web.HttpUtility]::UrlEncode($query) +
    '&count=1&language=id&format=json'
  $response = Invoke-RestMethod -Uri $uri -TimeoutSec 25 -UseBasicParsing `
    -Headers @{ 'User-Agent' = 'BoardLand/1.0' }
  if (-not $response.results -or $response.results.Count -eq 0) {
    throw "Kota '$query' tidak ditemukan. Coba nama lain, misalnya Makassar atau Bandung."
  }
  return @($response.results)[0]
}

$mode = 'muat'
$query = ''
if (Test-Path -LiteralPath $cmdPath) {
  $cmd = Read-KV $cmdPath
  if ($cmd.ContainsKey('mode') -and $cmd['mode'] -ne '') { $mode = [string]$cmd['mode'] }
  if ($cmd.ContainsKey('kota')) { $query = [string]$cmd['kota'] }
  Remove-Item -LiteralPath $cmdPath -Force -ErrorAction SilentlyContinue
}

$result = @{ ok = '0'; mode = $mode; err = '' }

try {
  $cfg = Read-KV $cfgPath
  if ($mode -eq 'pilih') {
    if ([string]::IsNullOrWhiteSpace($query)) {
      throw 'Tulis nama kota terlebih dahulu.'
    }
    $city = Find-City $query
    $cfg = @{
      kota = [string]$city.name
      daerah = ([string]$city.admin1 + ' ' + [string]$city.country).Trim()
      lat = ([string]$city.latitude)
      lon = ([string]$city.longitude)
      tz = [string]$city.timezone
    }
    Save-KV $cfgPath $cfg @('kota', 'daerah', 'lat', 'lon', 'tz')
  } elseif (-not $cfg.ContainsKey('lat') -or -not $cfg.ContainsKey('lon')) {
    # Lokasi awal mengikuti konsep: Makassar.
    $cfg = @{
      kota = 'Kota Makassar'
      daerah = 'Sulawesi Selatan Indonesia'
      lat = '-5.14861'
      lon = '119.43194'
      tz = 'Asia/Makassar'
    }
    Save-KV $cfgPath $cfg @('kota', 'daerah', 'lat', 'lon', 'tz')
  }

  $uri = 'https://api.open-meteo.com/v1/forecast?latitude=' + $cfg.lat +
    '&longitude=' + $cfg.lon +
    '&current=temperature_2m,weather_code,is_day&timezone=auto'
  $weather = Invoke-RestMethod -Uri $uri -TimeoutSec 25 -UseBasicParsing `
    -Headers @{ 'User-Agent' = 'BoardLand/1.0' }
  if (-not $weather.current) { throw 'Data cuaca Open-Meteo tidak lengkap.' }

  $cur = $weather.current
  $cache = @{
    suhu = [string][math]::Round([double]$cur.temperature_2m)
    kode = [string]$cur.weather_code
    is_day = [string]$cur.is_day
    waktu = [string]$cur.time
    kota = [string]$cfg.kota
    daerah = [string]$cfg.daerah
  }
  Save-KV $cachePath $cache @('suhu', 'kode', 'is_day', 'waktu', 'kota', 'daerah')

  foreach ($key in @('suhu', 'kode', 'is_day', 'waktu', 'kota', 'daerah')) {
    $result[$key] = $cache[$key]
  }
  $result.ok = '1'
  $result.err = ''
  Write-Result $result
  exit 0
} catch {
  $msg = $_.Exception.Message
  if ([string]::IsNullOrWhiteSpace($msg)) { $msg = 'Cuaca Open-Meteo gagal dimuat.' }
  $msg = ($msg -replace '\r?\n', ' ').Trim()
  try {
    [IO.File]::WriteAllText($logPath,
      ("{0} mode={1} err={2}`r`n{3}`r`n" -f (Get-Date).ToString('s'), $mode, $msg,
        $_.ScriptStackTrace),
      (New-Object System.Text.UTF8Encoding($false)))
  } catch {}
  $result.ok = '0'
  $result.err = $msg
  Write-Result $result
  exit 1
}
