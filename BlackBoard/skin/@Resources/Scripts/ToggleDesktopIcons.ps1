param(
  [switch]$Toggle,
  [switch]$Show,
  [switch]$Hide,
  [switch]$Status,
  [string]$StatusFile = ''
)

# Menampilkan atau menyembunyikan ikon desktop tanpa mengubah wallpaper.
# Dipakai tombol matahari di pojok kanan atas Black Board.
Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;

public class BlackBoardDesktop {
  [DllImport("user32.dll", CharSet = CharSet.Unicode)]
  public static extern IntPtr FindWindow(string lpClassName, string lpWindowName);

  [DllImport("user32.dll", CharSet = CharSet.Unicode)]
  public static extern IntPtr FindWindowEx(IntPtr parent, IntPtr after, string lpClassName, string lpWindowName);

  [DllImport("user32.dll")]
  public static extern bool ShowWindow(IntPtr hWnd, int nCmdShow);

  [DllImport("user32.dll")]
  public static extern bool IsWindowVisible(IntPtr hWnd);

  public static IntPtr FindDefView() {
    IntPtr progman = FindWindow("Progman", null);
    IntPtr defView = FindWindowEx(progman, IntPtr.Zero, "SHELLDLL_DefView", null);
    if (defView != IntPtr.Zero) return defView;

    IntPtr worker = IntPtr.Zero;
    while (true) {
      worker = FindWindowEx(IntPtr.Zero, worker, "WorkerW", null);
      if (worker == IntPtr.Zero) break;
      defView = FindWindowEx(worker, IntPtr.Zero, "SHELLDLL_DefView", null);
      if (defView != IntPtr.Zero) return defView;
    }
    return IntPtr.Zero;
  }

  public static IntPtr FindList() {
    IntPtr defView = FindDefView();
    if (defView == IntPtr.Zero) return IntPtr.Zero;
    IntPtr list = FindWindowEx(defView, IntPtr.Zero, "SysListView32", "FolderView");
    if (list == IntPtr.Zero) {
      list = FindWindowEx(defView, IntPtr.Zero, "SysListView32", null);
    }
    return list;
  }

  public static bool Visible() {
    IntPtr list = FindList();
    return list != IntPtr.Zero && IsWindowVisible(list);
  }

  public static bool Apply(bool show) {
    IntPtr list = FindList();
    if (list == IntPtr.Zero) return false;
    ShowWindow(list, show ? 5 : 0);
    return true;
  }
}
"@

if ($Status) {
  $label = if ([BlackBoardDesktop]::Visible()) { 'SHOW' } else { 'HIDE' }
  if ($StatusFile -ne '') {
    try { Set-Content -LiteralPath $StatusFile -Value $label -Encoding ASCII } catch {}
  }
  $label
  exit 0
}

if ($Show) {
  [void][BlackBoardDesktop]::Apply($true)
  exit 0
}

if ($Hide) {
  [void][BlackBoardDesktop]::Apply($false)
  exit 0
}

if ($Toggle -or -not ($Show -or $Hide)) {
  $show = -not [BlackBoardDesktop]::Visible()
  [void][BlackBoardDesktop]::Apply($show)
  exit 0
}
