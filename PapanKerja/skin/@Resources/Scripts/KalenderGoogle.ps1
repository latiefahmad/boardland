param(
    [Parameter(Mandatory = $true)][string]$UrlFile,
    [Parameter(Mandatory = $true)][string]$Out,
    [Parameter(Mandatory = $true)][string]$Status
)

$ErrorActionPreference = 'Stop'

function Write-Status([string]$text) {
    [IO.File]::WriteAllText($Status, $text, (New-Object Text.UTF8Encoding($false)))
}

try {
    if (-not (Test-Path -LiteralPath $UrlFile)) { throw 'berkas tautan tidak ditemukan' }
    $url = ([IO.File]::ReadAllText($UrlFile)).Trim()
    if (-not $url) { throw 'tautan masih kosong' }
    if ($url -match '^webcal://') { $url = 'https://' + $url.Substring(9) }
    if ($url -notmatch '^https?://') { throw 'tautan harus diawali https://' }

    [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12

    $req = [Net.HttpWebRequest]::Create($url)
    $req.UserAgent = 'PapanKerja/1.0'
    $req.Timeout = 30000
    $req.ReadWriteTimeout = 30000
    $req.AllowAutoRedirect = $true
    $req.MaximumAutomaticRedirections = 6

    $resp = $req.GetResponse()
    try {
        $code = [int]$resp.StatusCode
        $stream = $resp.GetResponseStream()
        $memory = New-Object IO.MemoryStream
        $stream.CopyTo($memory)
        $bytes = $memory.ToArray()
    } finally {
        $resp.Close()
    }

    if ($code -lt 200 -or $code -ge 300) { throw "server menjawab HTTP $code" }
    if ($bytes.Length -lt 20) { throw 'jawaban server kosong' }

    $text = [Text.Encoding]::UTF8.GetString($bytes)
    if ($text.Length -gt 0 -and $text[0] -eq [char]0xFEFF) { $text = $text.Substring(1) }
    if ($text -notmatch 'BEGIN:VCALENDAR') {
        if ($text -match '<html|<!DOCTYPE') { throw 'tautan bukan alamat iCal (.ics)' }
        throw 'isi tautan bukan kalender iCal'
    }

    [IO.File]::WriteAllText($Out, $text, (New-Object Text.UTF8Encoding($false)))
    Write-Status ('OK|' + $text.Length)
} catch {
    $msg = ($_.Exception.Message -replace '\s+', ' ').Trim()
    if ($msg.Length -gt 160) { $msg = $msg.Substring(0, 157) + '...' }
    Write-Status ('ERR|' + $msg)
    exit 1
}
