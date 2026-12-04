param(
  [Parameter(Mandatory = $true)][string]$Path
)

# Buka panduan di Notepad, lalu bawa jendelanya ke depan. Dipanggil oleh
# MeasureHelp di panel pengaturan Papan Kerja.
$ErrorActionPreference = 'Stop'
if (-not (Test-Path -LiteralPath $Path)) { exit 1 }

$proc = Start-Process -FilePath 'notepad.exe' -ArgumentList ('"' + $Path + '"') -PassThru
$shell = New-Object -ComObject WScript.Shell

for ($i = 0; $i -lt 25; $i++) {
  Start-Sleep -Milliseconds 200
  if ($proc.HasExited) { break }
  if ($shell.AppActivate($proc.Id)) { break }
}
