param(
  [string]$DataDir = ''
)

# AmbilSholat.ps1 - jadwal salat Kemenag per kota dari API MyQuran.
# Data disimpan sederhana agar bisa dibaca Lua tanpa parser JSON.
# Mode "pilih" membaca kota dari perintah.txt; mode "muat" memakai kota
# yang tersimpan di daerah.txt.

$ErrorActionPreference = 'Stop'
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
Add-Type -AssemblyName System.Web

if ([string]::IsNullOrWhiteSpace($DataDir)) {
  $DataDir = Join-Path $env:APPDATA 'Rainmeter\GitBoard.shalat'
}
New-Item -ItemType Directory -Force -Path $DataDir | Out-Null

$cmdPath = Join-Path $DataDir 'perintah.txt'
$cfgPath = Join-Path $DataDir 'daerah.txt'
$resPath = Join-Path $DataDir 'hasil.txt'
$logPath = Join-Path $DataDir 'log.txt'

function Write-Result([hashtable]$data) {
  $order = @('ok', 'mode', 'err', 'lokasi', 'daerah')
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

function Normalize-City([string]$name) {
  $value = $name.ToUpperInvariant()
  $value = $value -replace '[.,]', ' '
  $value = $value -replace '\b(KABUPATEN|KAB|KOTA)\b', ' '
  $value = $value -replace '\s+', ' '
  return $value.Trim()
}

function Get-Cities {
  $response = Invoke-RestMethod -Uri 'https://api.myquran.com/v2/sholat/kota/semua' `
    -TimeoutSec 25 -UseBasicParsing -Headers @{ 'User-Agent' = 'BoardLand/1.0' }
  if (-not $response.status -or -not $response.data) {
    throw 'Daftar kota Kemenag tidak bisa dibaca.'
  }
  return @($response.data)
}

function Find-City([string]$query, $cities) {
  $needle = Normalize-City $query
  $aliases = @{
    'JOGJA' = 'YOGYAKARTA'
    'JOGJAKARTA' = 'YOGYAKARTA'
    'SOLO' = 'SURAKARTA'
    'MAKASAR' = 'MAKASSAR'
  }
  if ($aliases.ContainsKey($needle)) { $needle = $aliases[$needle] }
  if ($needle -eq '') { return $null }

  $best = $null
  $bestScore = -1
  foreach ($city in $cities) {
    $name = Normalize-City ([string]$city.lokasi)
    $score = 0
    if ($name -eq $needle) {
      $score = 100
    } elseif ($name.StartsWith($needle)) {
      $score = 80
    } elseif ($name.Contains($needle)) {
      $score = 60
    } else {
      $parts = $needle.Split(' ')
      $hits = 0
      foreach ($part in $parts) {
        if ($part.Length -ge 3 -and $name.Contains($part)) { $hits++ }
      }
      if ($parts.Count -gt 1 -and $hits -eq $parts.Count) { $score = 40 }
    }
    if ($score -gt 0 -and ([string]$city.lokasi).ToUpperInvariant().StartsWith('KOTA')) {
      $score += 5
    }
    if ($score -gt $bestScore) {
      $bestScore = $score
      $best = $city
    }
  }
  if ($bestScore -le 0) { return $null }
  return $best
}

function Save-City($city) {
  $lines = @(
    "id=$($city.id)",
    "lokasi=$($city.lokasi)",
    "daerah=$($city.daerah)"
  )
  [IO.File]::WriteAllLines($cfgPath, $lines,
    (New-Object System.Text.UTF8Encoding($false)))
}

function Get-MonthSchedule([string]$id, [int]$year, [int]$month) {
  $url = "https://api.myquran.com/v2/sholat/jadwal/$id/$year/$month"
  $response = Invoke-RestMethod -Uri $url -TimeoutSec 25 -UseBasicParsing `
    -Headers @{ 'User-Agent' = 'BoardLand/1.0' }
  if (-not $response.status -or -not $response.data -or -not $response.data.jadwal) {
    throw 'Jadwal bulan ini tidak tersedia dari Kemenag.'
  }
  return $response.data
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
  $now = Get-Date
  $year = $now.Year
  $month = $now.Month

  if ($mode -eq 'pilih') {
    if ([string]::IsNullOrWhiteSpace($query)) {
      throw 'Tulis nama kota terlebih dahulu.'
    }
    $cities = Get-Cities
    $city = Find-City $query $cities
    if ($null -eq $city) {
      throw "Kota '$query' tidak ditemukan. Coba nama lain, misalnya Makassar atau Bandung."
    }
    $city | Add-Member -NotePropertyName daerah -NotePropertyValue '' -Force
  } else {
    $cfg = Read-KV $cfgPath
    if ($cfg.ContainsKey('id') -and $cfg['id'] -ne '') {
      $city = [pscustomobject]@{
        id = [string]$cfg['id']
        lokasi = [string]$cfg['lokasi']
        daerah = [string]$cfg['daerah']
      }
    } else {
      $city = [pscustomobject]@{
        id = '2622'
        lokasi = 'KOTA MAKASSAR'
        daerah = 'SULAWESI SELATAN'
      }
    }
  }

  $schedule = Get-MonthSchedule ([string]$city.id) $year $month
  $city.daerah = [string]$schedule.daerah
  Save-City $city

  $rows = @($schedule.jadwal)
  if ($rows.Count -eq 0) { throw 'Jadwal bulan ini kosong.' }
  $lines = New-Object System.Collections.Generic.List[string]
  foreach ($row in $rows) {
    $date = [string]$row.date
    if ($date -match '^\d{4}-\d{2}-\d{2}$') {
      $lines.Add(("{0}|{1}|{2}|{3}|{4}|{5}" -f $date, $row.subuh,
        $row.dzuhur, $row.ashar, $row.maghrib, $row.isya))
    }
  }
  if ($lines.Count -eq 0) { throw 'Jadwal bulan ini tidak berisi tanggal.' }
  $outPath = Join-Path $DataDir ("jadwal-{0:D4}-{1:D2}.txt" -f $year, $month)
  [IO.File]::WriteAllLines($outPath, $lines.ToArray(),
    (New-Object System.Text.UTF8Encoding($false)))

  $result.ok = '1'
  $result.err = ''
  $result.lokasi = [string]$city.lokasi
  $result.daerah = [string]$city.daerah
  Write-Result $result
  exit 0
} catch {
  $msg = $_.Exception.Message
  if ([string]::IsNullOrWhiteSpace($msg)) { $msg = 'Jadwal Kemenag gagal dimuat.' }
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
