param(
    [ValidateSet('File', 'Folder')]
    [string]$Mode = 'File',
    [string]$TestPath = ''
)

$ErrorActionPreference = 'Stop'

# Rainmeter membaca keluaran RunCommand sebagai teks 8-bit. Paksa UTF-8 agar
# path dan label tidak berubah menjadi tanda tanya.
try {
    [Console]::OutputEncoding = [System.Text.Encoding]::UTF8
} catch {
}

Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing

Add-Type @"
using System;
using System.Runtime.InteropServices;

[StructLayout(LayoutKind.Sequential, CharSet = CharSet.Auto)]
public struct SHFILEINFO
{
    public IntPtr hIcon;
    public int iIcon;
    public uint dwAttributes;
    [MarshalAs(UnmanagedType.ByValTStr, SizeConst = 260)]
    public string szDisplayName;
    [MarshalAs(UnmanagedType.ByValTStr, SizeConst = 80)]
    public string szTypeName;
}

[ComImport]
[Guid("46EB5926-582E-4017-9FDF-E8998DAA0950")]
[InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
public interface IImageList
{
    [PreserveSig] int Add(IntPtr hbmImage, IntPtr hbmMask, ref int pi);
    [PreserveSig] int ReplaceIcon(int i, IntPtr hicon, ref int pi);
    [PreserveSig] int SetOverlayImage(int iImage, int iOverlay);
    [PreserveSig] int Replace(int i, IntPtr hbmImage, IntPtr hbmMask);
    [PreserveSig] int AddMasked(IntPtr hbmImage, int crMask, ref int pi);
    [PreserveSig] int Draw(IntPtr pimldp);
    [PreserveSig] int Remove(int i);
    [PreserveSig] int GetIcon(int i, int flags, out IntPtr picon);
}

public static class ShellIcons
{
    [DllImport("shell32.dll", CharSet = CharSet.Auto)]
    public static extern IntPtr SHGetFileInfo(
        string pszPath, uint dwFileAttributes, ref SHFILEINFO psfi,
        uint cbFileInfo, uint uFlags);

    [DllImport("shell32.dll")]
    public static extern int SHGetImageList(
        int iImageList, ref Guid riid, out IntPtr ppv);

    [DllImport("user32.dll")]
    public static extern bool DestroyIcon(IntPtr hIcon);

    // Ambil ikon dari daftar gambar shell. Indeks ikon dari SHGetFileInfo
    // berlaku untuk semua ukuran daftar (large, extra large, jumbo).
    public static IntPtr IconFromList(string path, int listSize)
    {
        SHFILEINFO info = new SHFILEINFO();
        SHGetFileInfo(path, 0, ref info, (uint)Marshal.SizeOf(info), 0x4000);

        Guid iid = new Guid("46EB5926-582E-4017-9FDF-E8998DAA0950");
        IntPtr listPtr;
        if (SHGetImageList(listSize, ref iid, out listPtr) != 0 ||
            listPtr == IntPtr.Zero)
        {
            return IntPtr.Zero;
        }

        object obj = Marshal.GetObjectForIUnknown(listPtr);
        IntPtr icon = IntPtr.Zero;
        try
        {
            IImageList list = (IImageList)obj;
            if (list.GetIcon(info.iIcon, 1, out icon) != 0)
            {
                icon = IntPtr.Zero;
            }
        }
        catch
        {
            icon = IntPtr.Zero;
        }
        finally
        {
            Marshal.ReleaseComObject(obj);
        }
        return icon;
    }
}
"@

function Show-Picker {
    if ($TestPath -ne '') {
        return $TestPath
    }

    if ($Mode -eq 'Folder') {
        $dialog = New-Object System.Windows.Forms.FolderBrowserDialog
        $dialog.Description = 'Pilih folder untuk pintasan'
        $dialog.ShowNewFolderButton = $false
        if ($dialog.ShowDialog() -eq [System.Windows.Forms.DialogResult]::OK) {
            return $dialog.SelectedPath
        }
    } else {
        $dialog = New-Object System.Windows.Forms.OpenFileDialog
        $dialog.Title = 'Pilih aplikasi atau pintasan'
        # Dialog modern bisa gagal tampil di sebagian sistem Windows 10;
        # dialog klasik selalu muncul dan sudah cukup untuk memilih berkas.
        $dialog.AutoUpgradeEnabled = $false
        $dialog.Filter = 'Aplikasi dan pintasan|*.exe;*.lnk;*.url;*.bat;*.cmd|Semua file|*.*'
        $dialog.CheckFileExists = $true
        $dialog.Multiselect = $false
        if ($dialog.ShowDialog() -eq [System.Windows.Forms.DialogResult]::OK) {
            return $dialog.FileName
        }
    }
    return ''
}

function Get-ShellIcon([string]$Path) {
    $outDir = Join-Path ([Environment]::GetFolderPath('ApplicationData')) 'Rainmeter\PastelBoard.icons'
    New-Item -ItemType Directory -Force -Path $outDir | Out-Null

    $sha = [System.Security.Cryptography.SHA1]::Create()
    $bytes = [System.Text.Encoding]::UTF8.GetBytes($Path.ToLowerInvariant())
    $hash = [BitConverter]::ToString($sha.ComputeHash($bytes)).Replace('-', '').Substring(0, 16).ToLowerInvariant()
    $out = Join-Path $outDir ('icon_' + $hash + '.png')
    if (Test-Path -LiteralPath $out) {
        return $out
    }

    $hicon = [IntPtr]::Zero

    # Coba daftar ikon jumbo (256 px) lalu ekstra besar (48 px) agar hasil
    # tetap tajam saat ditampilkan di dock.
    foreach ($listSize in @(4, 2)) {
        $hicon = [ShellIcons]::IconFromList($Path, $listSize)
        if ($hicon -ne [IntPtr]::Zero) {
            break
        }
    }

    if ($hicon -eq [IntPtr]::Zero) {
        $fallback = New-Object SHFILEINFO
        [ShellIcons]::SHGetFileInfo(
            $Path, 0, [ref]$fallback,
            [Runtime.InteropServices.Marshal]::SizeOf($fallback), 0x100) | Out-Null
        $hicon = $fallback.hIcon
    }
    if ($hicon -eq [IntPtr]::Zero) {
        return ''
    }

    try {
        $icon = [System.Drawing.Icon]::FromHandle($hicon)
        $source = $icon.ToBitmap()
        $target = $source
        if ($source.Width -gt 64 -or $source.Height -gt 64) {
            $target = New-Object System.Drawing.Bitmap 64, 64
            $graphics = [System.Drawing.Graphics]::FromImage($target)
            $graphics.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
            $graphics.PixelOffsetMode = [System.Drawing.Drawing2D.PixelOffsetMode]::HighQuality
            $graphics.DrawImage($source, 0, 0, 64, 64)
            $graphics.Dispose()
        }
        $target.Save($out, [System.Drawing.Imaging.ImageFormat]::Png)
        if (-not [object]::ReferenceEquals($target, $source)) {
            $target.Dispose()
        }
        $source.Dispose()
        $icon.Dispose()
    } finally {
        [ShellIcons]::DestroyIcon($hicon) | Out-Null
    }
    return $out
}

function Get-Label([string]$Path) {
    $label = [System.IO.Path]::GetFileNameWithoutExtension($Path)
    if ($label -eq '') {
        $label = Split-Path -Path $Path -Leaf
    }
    if ([System.IO.Path]::GetExtension($Path) -ieq '.exe') {
        try {
            $desc = (Get-Item -LiteralPath $Path).VersionInfo.FileDescription
            if ($desc -ne $null -and $desc.Trim() -ne '') {
                $label = $desc.Trim()
            }
        } catch {
        }
    }
    $label = $label -replace '\|', ' ' -replace '[\r\n]+', ' '
    if ($label.Length -gt 24) {
        $label = $label.Substring(0, 24)
    }
    return $label
}

try {
    $selected = Show-Picker
    if ([string]::IsNullOrWhiteSpace($selected)) {
        return
    }
    if (-not (Test-Path -LiteralPath $selected)) {
        return
    }
    $iconPath = Get-ShellIcon $selected
    $label = Get-Label $selected
    Write-Output ($selected + '|' + $iconPath + '|' + $label)
} catch {
}
