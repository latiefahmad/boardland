# UnduhPembaruan.ps1 - unduh, verifikasi, lalu buka installer BoardLand
#
# Dipanggil oleh panel Pembaruan BoardLand lewat os.execute. Berkas
# permintaan berisi url, sha256, size, dan file. Skrip ini tidak pernah
# menjalankan berkas sebelum checksum cocok.

param(
    [Parameter(Mandatory = $true)][string]$Permintaan,
    [Parameter(Mandatory = $true)][string]$Hasil
)

$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$out = ''

function Tulis-Hasil {
    param([int]$Ok, [string]$Pesan, [string]$Path = '')
    $baris = @(
        "ok=$Ok",
        ("message=" + ($Pesan -replace '[\r\n]+', ' ')),
        ("path=" + $Path)
    )
    $teks = ($baris -join "`n") + "`n"
    $utf8 = New-Object System.Text.UTF8Encoding($false)
    [System.IO.File]::WriteAllText($Hasil, $teks, $utf8)
}

function Get-Sha256 {
    param([string]$Path)
    $stream = [System.IO.File]::OpenRead($Path)
    $hasher = [System.Security.Cryptography.SHA256]::Create()
    try {
        $bytes = $hasher.ComputeHash($stream)
    }
    finally {
        $stream.Dispose()
        $hasher.Dispose()
    }
    return ([System.BitConverter]::ToString($bytes) -replace '-', '').ToLowerInvariant()
}

try {
    if (-not (Test-Path -LiteralPath $Permintaan)) {
        throw 'Berkas permintaan tidak ditemukan.'
    }

    $data = @{}
    Get-Content -LiteralPath $Permintaan -Encoding UTF8 | ForEach-Object {
        if ($_ -match '^([^=]+)=(.*)$') {
            $data[$matches[1]] = $matches[2]
        }
    }

    $url = [string]$data['url']
    $sha = ([string]$data['sha256']).ToLowerInvariant()
    $nama = [string]$data['file']
    $ukuran = [string]$data['size']

    if ($url -notmatch '^https://github\.com/latiefahmad/boardland/releases/download/') {
        throw 'Alamat unduhan bukan rilis resmi BoardLand.'
    }
    if ($sha -notmatch '^[0-9a-f]{64}$') {
        throw 'Checksum SHA-256 di manifest tidak valid.'
    }
    if ($nama -notmatch '^[A-Za-z0-9._-]+\.rmskin$') {
        throw 'Nama berkas unduhan tidak valid.'
    }

    $folder = Join-Path ([System.IO.Path]::GetTempPath()) 'BoardLand'
    if (-not (Test-Path -LiteralPath $folder)) {
        New-Item -ItemType Directory -Path $folder | Out-Null
    }
    $out = Join-Path $folder $nama
    if (Test-Path -LiteralPath $out) {
        Remove-Item -LiteralPath $out -Force
    }

    [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
    Invoke-WebRequest -Uri $url -OutFile $out -UseBasicParsing

    if (-not (Test-Path -LiteralPath $out)) {
        throw 'Berkas unduhan tidak muncul di folder sementara.'
    }

    $panjang = (Get-Item -LiteralPath $out).Length
    $sizeNumber = [int64]0
    if ($ukuran -ne '' -and [int64]::TryParse($ukuran, [ref]$sizeNumber) -and $sizeNumber -gt 0) {
        if ($panjang -ne $sizeNumber) {
            throw "Ukuran berkas tidak cocok ($panjang dari $sizeNumber byte)."
        }
    }

    $hash = Get-Sha256 -Path $out
    if ($hash -ne $sha) {
        throw 'Checksum SHA-256 tidak cocok. Berkas dihapus.'
    }

    Start-Process -FilePath $out
    Tulis-Hasil -Ok 1 -Pesan 'Installer dibuka.' -Path $out
}
catch {
    if ($out -ne '' -and (Test-Path -LiteralPath $out)) {
        Remove-Item -LiteralPath $out -Force -ErrorAction SilentlyContinue
    }
    $pesan = [string]$_.Exception.Message
    if ($pesan -match '(?i)404|not found') {
        $pesan = 'Berkas rilis tidak ditemukan di GitHub.'
    }
    elseif ($pesan -match '(?i)timed out|timeout') {
        $pesan = 'Unduhan melebihi batas waktu. Coba lagi.'
    }
    elseif ($pesan -match '(?i)connection|connect|remote name|aborted|underlying') {
        $pesan = 'Koneksi ke GitHub gagal. Periksa jaringan lalu coba lagi.'
    }
    elseif ($pesan -match '(?i)denied|access') {
        $pesan = 'Berkas tidak bisa disimpan di folder sementara.'
    }
    Tulis-Hasil -Ok 0 -Pesan $pesan
}
