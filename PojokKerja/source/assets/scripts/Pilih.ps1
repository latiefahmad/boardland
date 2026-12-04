param(
  [Parameter(Mandatory = $true)][ValidateSet('berkas', 'aplikasi', 'folder')][string]$Mode,
  [Parameter(Mandatory = $true)][int]$Slot,
  [Parameter(Mandatory = $true)][string]$Out
)

# Membuka dialog pemilih Windows untuk Pojok Kerja, lalu menulis hasilnya
# ke berkas status. RunCommand membaca hasil lewat FinishAction.
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Windows.Forms

$result = [ordered]@{
  ok   = '0'
  mode = $Mode
  slot = [string]$Slot
  path = ''
  err  = ''
}

function Write-Result {
  param($Data)
  $lines = @()
  foreach ($key in $Data.Keys) {
    $value = [string]$Data[$key]
    $value = $value -replace '[\r\n]+', ' '
    $lines += "$key=$value"
  }
  $folder = Split-Path -Parent $Out
  if ($folder -and -not (Test-Path -LiteralPath $folder)) {
    New-Item -ItemType Directory -Force -Path $folder | Out-Null
  }
  [IO.File]::WriteAllLines($Out, $lines, [Text.UTF8Encoding]::new($false))
}

try {
  if ($Mode -eq 'folder') {
    $dlg = New-Object System.Windows.Forms.FolderBrowserDialog
    $dlg.Description = 'Pilih folder untuk Pojok Kerja'
    $dlg.ShowNewFolderButton = $false
    $answer = $dlg.ShowDialog()
    if ($answer -ne [System.Windows.Forms.DialogResult]::OK) {
      $result.err = 'Pilihan dibatalkan'
      Write-Result $result
      exit 0
    }
    $result.path = $dlg.SelectedPath
  }
  else {
    $dlg = New-Object System.Windows.Forms.OpenFileDialog
    # Dialog klasik lebih andal di Windows 11: tidak memuat Quick Access,
    # OneDrive, atau drive jaringan yang kadang membuat dialog menggantung.
    $dlg.AutoUpgradeEnabled = $false
    if ($Mode -eq 'aplikasi') {
      $dlg.Title = 'Pilih aplikasi untuk Pojok Kerja'
      $dlg.Filter = 'Aplikasi dan pintasan|*.exe;*.lnk;*.bat;*.cmd|Semua berkas|*.*'
    }
    else {
      $dlg.Title = 'Pilih berkas untuk Pojok Kerja'
      $dlg.Filter = 'Semua berkas|*.*'
    }
    $dlg.CheckFileExists = $true
    $dlg.Multiselect = $false
    $dlg.RestoreDirectory = $true
    $answer = $dlg.ShowDialog()
    if ($answer -ne [System.Windows.Forms.DialogResult]::OK) {
      $result.err = 'Pilihan dibatalkan'
      Write-Result $result
      exit 0
    }
    $result.path = $dlg.FileName
  }

  if ([string]::IsNullOrWhiteSpace([string]$result.path)) {
    $result.err = 'Tidak ada yang dipilih'
    Write-Result $result
    exit 0
  }

  $result.ok = '1'
  Write-Result $result
}
catch {
  $result.err = $_.Exception.Message
  Write-Result $result
  exit 1
}
