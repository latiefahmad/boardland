param()

# AmbilCuaca.ps1 - cuaca Open-Meteo untuk Classic Board.
#
# Kota dibaca dari %APPDATA%\Rainmeter\ClassicBoard.cuaca.kota.txt.
# Kalau berkas kosong atau belum ada, dipakai Malang, Jawa Timur.
# Nama kota lain dicari dulu lewat Open-Meteo Geocoding.
#
# Hasil sukses ditulis ke ClassicBoard.cuaca.txt sebagai KEY=nilai:
#   STATUS=OK, KOTA, LAT, LON, SUHU, TERASA, LEMBAP, KODE, KONDISI,
#   IKON, TINGGI, RENDAH, TERBIT, TERBENAM, HUJAN, DIPERBARUI
# Label dan ikon mengikuti kode WMO Open-Meteo, termasuk varian malam.
# Status setiap percobaan ditulis ke ClassicBoard.cuaca.status:
#   OK|yyyy-MM-dd HH:mm:ss
#   GAGAL|pesan singkat
# Data lama tidak dihapus saat gagal, jadi papan tetap menampilkan
# pembacaan terakhir yang berhasil.

$ErrorActionPreference = 'Stop'
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12

$Settings = Join-Path $env:APPDATA 'Rainmeter'
New-Item -ItemType Directory -Force -Path $Settings | Out-Null

$CityPath = Join-Path $Settings 'ClassicBoard.cuaca.kota.txt'
$DataPath = Join-Path $Settings 'ClassicBoard.cuaca.txt'
$StatusPath = Join-Path $Settings 'ClassicBoard.cuaca.status'
$TempPath = Join-Path $Settings 'ClassicBoard.cuaca.tmp'
$LogPath = Join-Path $Settings 'ClassicBoard.cuaca.log'

$DefaultCity = 'Malang, Jawa Timur'
$DefaultLat = -7.9666
$DefaultLon = 112.6333

function Write-Utf8([string]$path, [string]$text) {
  [IO.File]::WriteAllText($path, $text,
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
  $clean = ($text -replace '[\r\n]+', ' ').Trim()
  if ($clean.Length -gt 160) { $clean = $clean.Substring(0, 160) }
  return $clean
}

function Invariant([double]$value) {
  return $value.ToString([Globalization.CultureInfo]::InvariantCulture)
}

function ClockPart([string]$iso) {
  if ($iso -match 'T(\d{2}:\d{2})') { return $matches[1] }
  return '--:--'
}

function Condition([int]$code, [int]$isDay) {
  $day = $isDay -eq 1
  if ($code -eq 0) {
    if ($day) { return @('Cerah', 'cuaca-cerah') }
    return @('Cerah', 'cuaca-cerah-malam')
  }
  if ($code -eq 1) {
    if ($day) { return @('Cerah Berawan', 'cuaca-cerah-berawan') }
    return @('Cerah Berawan', 'cuaca-malam-berawan')
  }
  if ($code -eq 2) { return @('Berawan', 'cuaca-berawan') }
  if ($code -eq 3) { return @('Mendung', 'cuaca-mendung') }
  if ($code -eq 45) { return @('Berkabut', 'cuaca-kabut') }
  if ($code -eq 48) { return @('Kabut Beku', 'cuaca-kabut') }
  if ($code -ge 51 -and $code -le 57) {
    if ($code -eq 51) { return @('Gerimis Ringan', 'cuaca-gerimis') }
    if ($code -eq 53) { return @('Gerimis', 'cuaca-gerimis') }
    if ($code -eq 55) { return @('Gerimis Lebat', 'cuaca-gerimis') }
    if ($code -eq 56) { return @('Gerimis Membeku', 'cuaca-gerimis') }
    return @('Gerimis Membeku Lebat', 'cuaca-gerimis')
  }
  if ($code -eq 61) { return @('Hujan Ringan', 'cuaca-hujan') }
  if ($code -eq 63) { return @('Hujan', 'cuaca-hujan') }
  if ($code -eq 65) { return @('Hujan Lebat', 'cuaca-hujan-lebat') }
  if ($code -eq 66) { return @('Hujan Membeku', 'cuaca-hujan') }
  if ($code -eq 67) { return @('Hujan Membeku Lebat', 'cuaca-hujan-lebat') }
  if ($code -eq 71) { return @('Salju Ringan', 'cuaca-salju') }
  if ($code -eq 73) { return @('Salju', 'cuaca-salju') }
  if ($code -eq 75) { return @('Salju Lebat', 'cuaca-salju') }
  if ($code -eq 77) { return @('Butir Salju', 'cuaca-salju') }
  if ($code -eq 80) {
    if ($day) { return @('Hujan Lokal Ringan', 'cuaca-hujan-lokal') }
    return @('Hujan Lokal Ringan', 'cuaca-malam-hujan')
  }
  if ($code -eq 81) {
    if ($day) { return @('Hujan Lokal', 'cuaca-hujan-lokal') }
    return @('Hujan Lokal', 'cuaca-malam-hujan')
  }
  if ($code -eq 82) {
    if ($day) { return @('Hujan Lokal Lebat', 'cuaca-hujan-lokal') }
    return @('Hujan Lokal Lebat', 'cuaca-malam-hujan')
  }
  if ($code -eq 85) { return @('Hujan Salju Ringan', 'cuaca-salju') }
  if ($code -eq 86) { return @('Hujan Salju Lebat', 'cuaca-salju') }
  if ($code -eq 95) { return @('Badai Petir', 'cuaca-badai') }
  if ($code -eq 96) {
    return @('Badai Petir Hujan Es', 'cuaca-badai-hujan')
  }
  if ($code -eq 99) {
    return @('Badai Petir Hujan Es Lebat', 'cuaca-badai-hujan')
  }
  return @('Berawan', 'cuaca-berawan')
}

function Write-Status([string]$line) {
  Write-Utf8 $StatusPath $line
}

$city = $DefaultCity
$displayCity = $DefaultCity
$lat = $DefaultLat
$lon = $DefaultLon

try {
  if (Test-Path -LiteralPath $CityPath) {
    $saved = [IO.File]::ReadAllText($CityPath, [Text.Encoding]::UTF8)
    $saved = $saved.TrimStart([char]0xFEFF).Trim()
    if (-not [string]::IsNullOrWhiteSpace($saved)) { $city = $saved }
  }

  $isDefault = $city -match '^malang(\s*,|$)'
  if (-not $isDefault) {
    $geoUrl = 'https://geocoding-api.open-meteo.com/v1/search?name=' +
      [Uri]::EscapeDataString($city) + '&count=1&language=id&format=json'
    $geo = Invoke-RestMethod -Uri $geoUrl -TimeoutSec 30
    if (-not $geo.results -or @($geo.results).Count -eq 0) {
      throw "Kota '$city' tidak ditemukan."
    }
    $hit = @($geo.results)[0]
    $lat = [double]$hit.latitude
    $lon = [double]$hit.longitude
    $displayCity = [string]$hit.name
    if (-not [string]::IsNullOrWhiteSpace([string]$hit.admin1)) {
      $displayCity = $displayCity + ', ' + [string]$hit.admin1
    } elseif (-not [string]::IsNullOrWhiteSpace([string]$hit.country)) {
      $displayCity = $displayCity + ', ' + [string]$hit.country
    }
  }

  $forecastUrl = 'https://api.open-meteo.com/v1/forecast' +
    '?latitude=' + (Invariant $lat) +
    '&longitude=' + (Invariant $lon) +
    '&current=temperature_2m,apparent_temperature,relative_humidity_2m,' +
    'weather_code,is_day' +
    '&daily=weather_code,temperature_2m_max,temperature_2m_min,' +
    'sunrise,sunset,precipitation_probability_max' +
    '&timezone=auto&forecast_days=1'

  $f = Invoke-RestMethod -Uri $forecastUrl -TimeoutSec 30
  if (-not $f.current -or -not $f.daily) {
    throw 'Open-Meteo tidak mengirim data cuaca.'
  }

  $code = [int]$f.current.weather_code
  $isDay = [int]$f.current.is_day
  $kind = Condition $code $isDay

  $temp = [math]::Round([double]$f.current.temperature_2m)
  $feels = [math]::Round([double]$f.current.apparent_temperature)
  $humidity = [math]::Round([double]$f.current.relative_humidity_2m)
  $high = [math]::Round([double](@($f.daily.temperature_2m_max)[0]))
  $low = [math]::Round([double](@($f.daily.temperature_2m_min)[0]))
  $rain = 0
  $rainValue = @($f.daily.precipitation_probability_max)[0]
  if ($null -ne $rainValue) { $rain = [int]$rainValue }

  $sunrise = ClockPart ([string](@($f.daily.sunrise)[0]))
  $sunset = ClockPart ([string](@($f.daily.sunset)[0]))
  $updated = (Get-Date).ToString('yyyy-MM-dd HH:mm')

  $lines = @(
    'STATUS=OK',
    ('KOTA=' + $displayCity),
    ('LAT=' + (Invariant $lat)),
    ('LON=' + (Invariant $lon)),
    ('SUHU=' + $temp),
    ('TERASA=' + $feels),
    ('LEMBAP=' + $humidity),
    ('KODE=' + $code),
    ('KONDISI=' + $kind[0]),
    ('IKON=' + $kind[1]),
    ('TINGGI=' + $high),
    ('RENDAH=' + $low),
    ('TERBIT=' + $sunrise),
    ('TERBENAM=' + $sunset),
    ('HUJAN=' + $rain),
    ('DIPERBARUI=' + $updated)
  )
  Write-Utf8 $TempPath (($lines -join "`r`n") + "`r`n")
  Move-Item -LiteralPath $TempPath -Destination $DataPath -Force

  Write-Status ('OK|' + (Get-Date).ToString('yyyy-MM-dd HH:mm:ss'))
  Write-Log ("OK $displayCity ($temp C, $($kind[0]), hujan $rain%)")
  exit 0
}
catch {
  if (Test-Path -LiteralPath $TempPath) {
    Remove-Item -LiteralPath $TempPath -Force -ErrorAction SilentlyContinue
  }
  $message = One-Line $_.Exception.Message
  if ($message -eq '') { $message = 'Cuaca gagal diambil.' }
  Write-Status ('GAGAL|' + $message)
  Write-Log ("GAGAL $city : $message")
  exit 0
}
