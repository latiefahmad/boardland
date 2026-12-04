param(
  [string]$Date = '',
  [string]$Time = '',
  [string]$Out = ''
)

$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing
[System.Windows.Forms.Application]::EnableVisualStyles()

function Tulis-Hasil([bool]$ok, [datetime]$nilai) {
  if ([string]::IsNullOrWhiteSpace($Out)) { return }
  if ($ok) {
    $teks = "ok=1`r`ndate=$($nilai.ToString('yyyy-MM-dd'))`r`ntime=$($nilai.ToString('HH:mm'))`r`n"
  } else {
    $teks = "ok=0`r`n"
  }
  $utf8 = New-Object System.Text.UTF8Encoding($false)
  [System.IO.File]::WriteAllText($Out, $teks, $utf8)
}

$awal = Get-Date
if (-not [string]::IsNullOrWhiteSpace($Date)) {
  $coba = [datetime]::MinValue
  if ([datetime]::TryParseExact($Date.Trim(), 'yyyy-MM-dd',
        [System.Globalization.CultureInfo]::InvariantCulture,
        [System.Globalization.DateTimeStyles]::None, [ref]$coba)) {
    $awal = $coba.Date
  }
}
$jam = [timespan]::FromHours(9)
if (-not [string]::IsNullOrWhiteSpace($Time)) {
  $cobaJam = [timespan]::Zero
  if ([timespan]::TryParseExact($Time.Trim(), 'hh\:mm',
        [System.Globalization.CultureInfo]::InvariantCulture, [ref]$cobaJam)) {
    if ($cobaJam.TotalHours -lt 24) { $jam = $cobaJam }
  }
}

$form = New-Object System.Windows.Forms.Form
$form.Text = 'Pilih tanggal dan jam'
$form.ClientSize = New-Object System.Drawing.Size(380, 364)
$form.StartPosition = 'CenterScreen'
$form.FormBorderStyle = 'FixedDialog'
$form.MaximizeBox = $false
$form.MinimizeBox = $false
$form.ShowInTaskbar = $true
$form.TopMost = $true
$form.Font = New-Object System.Drawing.Font('Segoe UI', 9)

$judul = New-Object System.Windows.Forms.Label
$judul.Text = 'Pilih tanggal, lalu atur jamnya.'
$judul.AutoSize = $true
$judul.Location = New-Object System.Drawing.Point(18, 14)
$form.Controls.Add($judul)

$kalender = New-Object System.Windows.Forms.MonthCalendar
$kalender.Location = New-Object System.Drawing.Point(18, 40)
$kalender.MaxSelectionCount = 1
$kalender.ShowToday = $true
$kalender.ShowTodayCircle = $true
$kalender.SetDate($awal)
$form.Controls.Add($kalender)

$labelJam = New-Object System.Windows.Forms.Label
$labelJam.Text = 'Jam'
$labelJam.AutoSize = $true
$labelJam.Location = New-Object System.Drawing.Point(18, 288)
$form.Controls.Add($labelJam)

$pilihJam = New-Object System.Windows.Forms.DateTimePicker
$pilihJam.Format = [System.Windows.Forms.DateTimePickerFormat]::Custom
$pilihJam.CustomFormat = 'HH:mm'
$pilihJam.ShowUpDown = $true
$pilihJam.Width = 92
$pilihJam.Location = New-Object System.Drawing.Point(56, 284)
$pilihJam.Value = [datetime]::Today.Add($jam)
$form.Controls.Add($pilihJam)

$tombolOk = New-Object System.Windows.Forms.Button
$tombolOk.Text = 'Pilih'
$tombolOk.Width = 92
$tombolOk.Location = New-Object System.Drawing.Point(178, 282)
$form.Controls.Add($tombolOk)

$tombolBatal = New-Object System.Windows.Forms.Button
$tombolBatal.Text = 'Batal'
$tombolBatal.Width = 92
$tombolBatal.Location = New-Object System.Drawing.Point(274, 282)
$form.Controls.Add($tombolBatal)

$form.AcceptButton = $tombolOk
$form.CancelButton = $tombolBatal

$tombolOk.Add_Click({
  $nilai = $kalender.SelectionStart.Date.Add($pilihJam.Value.TimeOfDay)
  Tulis-Hasil $true $nilai
  $form.DialogResult = [System.Windows.Forms.DialogResult]::OK
  $form.Close()
})

$tombolBatal.Add_Click({
  Tulis-Hasil $false ([datetime]::Now)
  $form.DialogResult = [System.Windows.Forms.DialogResult]::Cancel
  $form.Close()
})

$form.Add_FormClosed({
  if ($form.DialogResult -ne [System.Windows.Forms.DialogResult]::OK) {
    Tulis-Hasil $false ([datetime]::Now)
  }
})

$form.Add_Shown({
  $form.Activate()
  $form.BringToFront()
})

[void]$form.ShowDialog()
