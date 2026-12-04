param(
  [switch]$AutoHide,
  [switch]$Show,
  [switch]$Status,
  [string]$StatusFile = ''
)

# Mengatur taskbar Windows: selalu tampil atau sembunyikan otomatis.
# Dipakai oleh panel pengaturan Pojok Kerja. Tidak menyentuh setting lain.
Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;

public class PojokTaskbar {
  [StructLayout(LayoutKind.Sequential)]
  public struct RECT { public int left; public int top; public int right; public int bottom; }

  [StructLayout(LayoutKind.Sequential)]
  public struct APPBARDATA {
    public int cbSize;
    public IntPtr hWnd;
    public uint uCallbackMessage;
    public uint uEdge;
    public RECT rc;
    public IntPtr lParam;
  }

  [DllImport("shell32.dll")]
  public static extern UIntPtr SHAppBarMessage(uint dwMessage, ref APPBARDATA pData);

  [DllImport("user32.dll", CharSet = CharSet.Unicode)]
  public static extern IntPtr FindWindow(string lpClassName, string lpWindowName);

  public const uint ABM_GETSTATE = 0x00000004;
  public const uint ABM_SETSTATE = 0x0000000A;

  public static int GetState() {
    APPBARDATA data = new APPBARDATA();
    data.cbSize = Marshal.SizeOf(data);
    data.hWnd = FindWindow("Shell_TrayWnd", null);
    return (int)SHAppBarMessage(ABM_GETSTATE, ref data);
  }

  public static void SetState(int flags) {
    APPBARDATA data = new APPBARDATA();
    data.cbSize = Marshal.SizeOf(data);
    data.hWnd = FindWindow("Shell_TrayWnd", null);
    data.lParam = (IntPtr)flags;
    SHAppBarMessage(ABM_SETSTATE, ref data);
  }
}
"@

function Set-RegistryState([bool]$hide) {
  $path = 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Explorer\StuckRects3'
  try {
    $key = Get-Item -Path $path -ErrorAction Stop
    $bytes = $key.GetValue('Settings')
    if ($null -eq $bytes -or $bytes.Length -le 8) { return }
    $copy = [byte[]]$bytes.Clone()
    if ($hide) {
      $copy[8] = [byte]($copy[8] -bor 1)
    } else {
      $copy[8] = [byte]($copy[8] -band 0xFE)
    }
    Set-ItemProperty -Path $path -Name Settings -Value $copy -Type Binary
  } catch {
    # Registry bisa dikunci sebentar oleh Explorer; state tetap diterapkan
    # lewat SHAppBarMessage di atas.
  }
}

if ($Status) {
  $state = [PojokTaskbar]::GetState()
  $label = if (($state -band 1) -ne 0) { 'AUTOHIDE' } else { 'SHOW' }
  if ($StatusFile -ne '') {
    try { Set-Content -LiteralPath $StatusFile -Value $label -Encoding ASCII } catch {}
  }
  $label
  exit 0
}

if ($AutoHide) {
  [PojokTaskbar]::SetState(3)
  Set-RegistryState $true
  exit 0
}

if ($Show) {
  [PojokTaskbar]::SetState(2)
  Set-RegistryState $false
  exit 0
}

exit 2
