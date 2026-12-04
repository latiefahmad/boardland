param(
  [string]$Path,
  [string]$Out,
  [string]$List,
  [string]$OutDir,
  [string]$Prefix = 'PojokKerja.ikon'
)

# Mengambil ikon asli aplikasi/berkas dari Windows, lalu menyimpannya
# sebagai PNG 48x48. Dipakai oleh Pilih.ps1 (satu aplikasi) dan oleh
# MeasureIkon di skin (beberapa aplikasi sekaligus).
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing

if (-not ('ShellIkon' -as [type])) {
  Add-Type @"
using System;
using System.Runtime.InteropServices;

public class ShellIkon {
  [DllImport("shell32.dll", CharSet = CharSet.Unicode)]
  public static extern IntPtr SHGetFileInfo(string pszPath, uint dwFileAttributes,
    ref SHFILEINFO psfi, uint cbFileInfo, uint uFlags);

  [DllImport("shell32.dll")]
  public static extern int SHGetImageList(int iImageList, ref Guid riid,
    out IImageList ppv);

  [DllImport("user32.dll")]
  public static extern bool DestroyIcon(IntPtr hIcon);

  [StructLayout(LayoutKind.Sequential, CharSet = CharSet.Unicode)]
  public struct SHFILEINFO {
    public IntPtr hIcon;
    public int iIcon;
    public uint dwAttributes;
    [MarshalAs(UnmanagedType.ByValTStr, SizeConst = 260)] public string szDisplayName;
    [MarshalAs(UnmanagedType.ByValTStr, SizeConst = 80)] public string szTypeName;
  }

  [ComImport, Guid("46EB5926-582E-4017-9FDF-E8998DAA0950"),
   InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
  public interface IImageList {
    [PreserveSig] int Add(IntPtr hbmImage, IntPtr hbmMask, ref int pi);
    [PreserveSig] int ReplaceIcon(int i, IntPtr hicon, ref int pi);
    [PreserveSig] int SetOverlayImage(int iImage, int iOverlay);
    [PreserveSig] int Replace(int i, IntPtr hbmImage, IntPtr hbmMask);
    [PreserveSig] int AddMasked(IntPtr hbmImage, int crMask, ref int pi);
    [PreserveSig] int Draw(IntPtr pimldp);
    [PreserveSig] int Remove(int i);
    [PreserveSig] int GetIcon(int i, int flags, ref IntPtr picon);
  }

  public static IntPtr GetIcon(string path, int imageList) {
    SHFILEINFO shfi = new SHFILEINFO();
    uint flags = 0x00004000; // SHGFI_SYSICONINDEX
    IntPtr ret = SHGetFileInfo(path, 0, ref shfi,
      (uint)Marshal.SizeOf(shfi), flags);
    if (ret == IntPtr.Zero) return IntPtr.Zero;

    Guid iid = new Guid("46EB5926-582E-4017-9FDF-E8998DAA0950");
    IImageList list;
    int hr = SHGetImageList(imageList, ref iid, out list);
    if (hr != 0) return IntPtr.Zero;

    IntPtr hicon = IntPtr.Zero;
    list.GetIcon(shfi.iIcon, 0x00000001, ref hicon); // ILD_TRANSPARENT
    Marshal.ReleaseComObject(list);
    return hicon;
  }
}
"@
}

function Save-Ikon {
  param(
    [Parameter(Mandatory = $true)][string]$Sumber,
    [Parameter(Mandatory = $true)][string]$Tujuan
  )

  if ([string]::IsNullOrWhiteSpace($Sumber)) { return $false }
  if (-not (Test-Path -LiteralPath $Sumber)) { return $false }

  $hIcon = [ShellIkon]::GetIcon($Sumber, 2) # SHIL_EXTRALARGE, 48x48
  if ($hIcon -eq [IntPtr]::Zero) {
    $hIcon = [ShellIkon]::GetIcon($Sumber, 0) # SHIL_LARGE, 32x32
  }
  if ($hIcon -eq [IntPtr]::Zero) { return $false }

  try {
    $icon = [System.Drawing.Icon]::FromHandle($hIcon)
    $bmp = $icon.ToBitmap()
    $folder = Split-Path -Parent $Tujuan
    if ($folder -and -not (Test-Path -LiteralPath $folder)) {
      New-Item -ItemType Directory -Force -Path $folder | Out-Null
    }
    $bmp.Save($Tujuan, [System.Drawing.Imaging.ImageFormat]::Png)
    $bmp.Dispose()
    $icon.Dispose()
    return $true
  }
  catch {
    return $false
  }
  finally {
    [ShellIkon]::DestroyIcon($hIcon) | Out-Null
  }
}

# Mode batch: baca daftar "slot|path", tulis hasil "slot=nama-berkas.png".
if ($List) {
  if ([string]::IsNullOrWhiteSpace($OutDir)) { exit 2 }
  if (-not (Test-Path -LiteralPath $OutDir)) {
    New-Item -ItemType Directory -Force -Path $OutDir | Out-Null
  }
  $hasil = New-Object System.Collections.Generic.List[string]
  if (Test-Path -LiteralPath $List) {
    foreach ($baris in Get-Content -LiteralPath $List -Encoding UTF8) {
      $bagian = $baris -split '\|', 2
      if ($bagian.Count -ne 2) { continue }
      $slot = $bagian[0].Trim()
      $sumber = $bagian[1]
      if ($slot -notmatch '^\d+$') { continue }
      if ([string]::IsNullOrWhiteSpace($sumber)) { continue }

      # Nama unik agar Rainmeter mau memuat ulang gambar saat ikon diganti.
      $stamp = Get-Date -Format 'yyyyMMddHHmmssfff'
      $nama = "${Prefix}.${slot}.${stamp}.png"
      $tujuan = Join-Path $OutDir $nama
      if (Save-Ikon -Sumber $sumber -Tujuan $tujuan) {
        Get-ChildItem -LiteralPath $OutDir -Filter "${Prefix}.${slot}.*.png" |
          Where-Object { $_.Name -ne $nama } |
          Remove-Item -Force -ErrorAction SilentlyContinue
        $hasil.Add("$slot=$nama")
      }
    }
  }
  $hasilPath = Join-Path $OutDir "${Prefix}.hasil.txt"
  [IO.File]::WriteAllLines($hasilPath, $hasil,
    [Text.UTF8Encoding]::new($false))
  exit 0
}

# Mode satu ikon.
if ([string]::IsNullOrWhiteSpace($Path) -or [string]::IsNullOrWhiteSpace($Out)) {
  exit 2
}
if (Save-Ikon -Sumber $Path -Tujuan $Out) { exit 0 } else { exit 1 }
