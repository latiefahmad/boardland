param(
  [switch]$Show,
  [switch]$Hide
)

# Toggle ikon desktop lewat jendela SysListView32 milik Explorer.
# Pendekatan ini tidak bergantung pada FindWindow("Progman") yang bisa
# gagal ketika Explorer sedang sibuk atau desktop terkunci.
Add-Type -TypeDefinition @"
using System;
using System.Text;
using System.Runtime.InteropServices;

public class DeskIcons {
  public delegate bool EnumProc(IntPtr hWnd, IntPtr lParam);

  [DllImport("user32.dll")]
  private static extern bool EnumWindows(EnumProc cb, IntPtr lp);

  [DllImport("user32.dll")]
  private static extern bool EnumChildWindows(IntPtr hwnd, EnumProc cb, IntPtr lp);

  [DllImport("user32.dll", CharSet = CharSet.Unicode)]
  private static extern int GetClassName(IntPtr hwnd, StringBuilder name, int max);

  [DllImport("user32.dll")]
  private static extern bool ShowWindow(IntPtr hwnd, int cmd);

  private static string ClassOf(IntPtr hwnd) {
    var sb = new StringBuilder(96);
    GetClassName(hwnd, sb, sb.Capacity);
    return sb.ToString();
  }

  private static IntPtr FindIconList() {
    IntPtr list = IntPtr.Zero;

    EnumWindows((top, _) => {
      string topClass = ClassOf(top);
      if (topClass != "Progman" && topClass != "WorkerW") return true;

      EnumChildWindows(top, (child, __) => {
        if (ClassOf(child) != "SHELLDLL_DefView") return true;

        EnumChildWindows(child, (grand, ___) => {
          if (ClassOf(grand) == "SysListView32") {
            list = grand;
            return false;
          }
          return true;
        }, IntPtr.Zero);

        return list == IntPtr.Zero;
      }, IntPtr.Zero);

      return list == IntPtr.Zero;
    }, IntPtr.Zero);

    return list;
  }

  public static bool SetVisible(bool show) {
    IntPtr list = FindIconList();
    if (list == IntPtr.Zero) return false;
    ShowWindow(list, show ? 5 : 0);
    return true;
  }
}
"@

if (-not $Show -and -not $Hide) {
  exit 2
}

$ok = [DeskIcons]::SetVisible($Show.IsPresent)
if (-not $ok) {
  exit 1
}
