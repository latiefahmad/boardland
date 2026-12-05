# -*- coding: utf-8 -*-
"""Hasilkan BlackBoard.ini dari tata letak kanvas 1920x1080.

Semua koordinat mengikuti wallpaper Black Board dan mockup konsep.
Skrip ini menulis INI UTF-16LE agar teks Indonesia tampil benar di
Rainmeter. Jalankan dari akar repo:

    py BlackBoard/source/scripts/make_skin.py
"""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "skin" / "BlackBoard.ini"

TEXT = "245,241,255,255"
MUTED = "160,154,173,255"
DIM = "116,110,128,255"
INK = "42,33,64,255"
PANEL = "30,31,36,255"
ACCENT = "182,156,255,255"
ACCENT_SOLID = "182,156,255"
ACCENT_DEEP = "139,92,246,255"
PINK = "247,179,200,255"
STICKY = ("249,218,185", "246,227,160", "198,235,200", "247,196,214")

lines: list[str] = []
a = lines.append


def blank() -> None:
    a("")


def section(name: str) -> None:
    a(f"[{name}]")


def opt(key: str, value: object) -> None:
    a(f"{key}={value}")


def string(
    name: str,
    x: float,
    y: float,
    text: str,
    font: str,
    size: float,
    color: str,
    align: str = "LeftTop",
    w: float | None = None,
    h: float | None = None,
    clip: int | None = None,
    hidden: bool = False,
    tip: str | None = None,
    action: str | None = None,
    right: str | None = None,
    wrap: bool = False,
    group: str | None = None,
) -> None:
    section(name)
    opt("Meter", "String")
    opt("X", f"{x:g}")
    opt("Y", f"{y:g}")
    opt("StringAlign", align)
    opt("FontFace", font)
    opt("FontSize", f"{size:g}")
    opt("FontColor", color)
    opt("AntiAlias", "1")
    if w is not None:
        opt("W", f"{w:g}")
    if h is not None:
        opt("H", f"{h:g}")
    if clip is not None:
        opt("ClipString", clip)
    if wrap:
        opt("ClipString", 2)
    if hidden:
        opt("Hidden", "1")
    if group:
        opt("Group", group)
        opt("UpdateDivider", "-1")
    opt("Text", text)
    if tip:
        opt("ToolTipText", tip)
    if action:
        opt("LeftMouseUpAction", action)
    if right:
        opt("RightMouseUpAction", right)
    blank()


def shape(
    name: str,
    x: float,
    y: float,
    w: float,
    h: float,
    radius: float,
    fill: str,
    stroke: str | None = None,
    stroke_width: float = 0,
    hidden: bool = False,
    tip: str | None = None,
    action: str | None = None,
    right: str | None = None,
    extra: list[str] | None = None,
    group: str | None = None,
    scroll_up: str | None = None,
    scroll_down: str | None = None,
    middle: str | None = None,
) -> None:
    section(name)
    opt("Meter", "Shape")
    opt("Shape", f"Rectangle 0,0,{w:g},{h:g},{radius:g} | Fill Color {fill} | "
                 f"StrokeWidth {stroke_width:g}" + (f" | Stroke Color {stroke}" if stroke else ""))
    if extra:
        for i, body in enumerate(extra, start=2):
            opt(f"Shape{i}", body)
    opt("X", f"{x:g}")
    opt("Y", f"{y:g}")
    opt("AntiAlias", "1")
    if hidden:
        opt("Hidden", "1")
    if group:
        opt("Group", group)
        opt("UpdateDivider", "-1")
    if tip:
        opt("ToolTipText", tip)
    if action:
        opt("LeftMouseUpAction", action)
    if right:
        opt("RightMouseUpAction", right)
    if scroll_up:
        opt("MouseScrollUpAction", scroll_up)
    if scroll_down:
        opt("MouseScrollDownAction", scroll_down)
    if middle:
        opt("MiddleMouseUpAction", middle)
    blank()


def hit(
    name: str,
    x: float,
    y: float,
    w: float,
    h: float,
    action: str,
    tip: str | None = None,
    right: str | None = None,
    radius: float = 0,
    group: str | None = None,
    scroll_up: str | None = None,
    scroll_down: str | None = None,
    middle: str | None = None,
) -> None:
    shape(name, x, y, w, h, radius, "0,0,0,1", tip=tip, action=action, right=right,
          group=group, scroll_up=scroll_up, scroll_down=scroll_down, middle=middle)


def image(
    name: str,
    x: float,
    y: float,
    path: str,
    w: float | None = None,
    h: float | None = None,
    hidden: bool = False,
    tip: str | None = None,
    action: str | None = None,
    right: str | None = None,
    measure: str | None = None,
    mask: str | None = None,
    preserve: bool = False,
    group: str | None = None,
) -> None:
    section(name)
    opt("Meter", "Image")
    if measure:
        opt("MeasureName", measure)
    else:
        opt("ImageName", path)
    opt("X", f"{x:g}")
    opt("Y", f"{y:g}")
    if w is not None:
        opt("W", f"{w:g}")
    if h is not None:
        opt("H", f"{h:g}")
    if mask:
        opt("MaskImageName", mask)
    if preserve:
        opt("PreserveAspectRatio", "1")
    opt("AntiAlias", "1")
    if hidden:
        opt("Hidden", "1")
    if group:
        opt("Group", group)
        opt("UpdateDivider", "-1")
    if tip:
        opt("ToolTipText", tip)
    if action:
        opt("LeftMouseUpAction", action)
    if right:
        opt("RightMouseUpAction", right)
    blank()


# ---------------------------------------------------------------------------
# kepala
# ---------------------------------------------------------------------------
a("; Black Board - papan gelap untuk hari yang fokus")
a("; Dibuat dari konsep 1908x1004 dan wallpaper 1672x941, kanvas 1920x1080.")
a("; Semua INI ditulis UTF-16LE. Jangan ubah encoding tanpa menguji Rainmeter.")
blank()
section("Rainmeter")
# 100 ms agar batang spectrum musik bergerak halus. Logika Lua memakai
# UpdateDivider=5 (setengah detik) supaya timer dan jam tetap ringan.
opt("Update", "100")
opt("AccurateText", "1")
opt("MouseActionCursor", "1")
opt("AlwaysOnTop", "-2")
opt("Draggable", "0")
opt("DynamicWindowSize", "0")
opt("DefaultWindowX", "0")
opt("DefaultWindowY", "0")
opt("OnRefreshAction", "[!ZPos -2][!Draggable 0]")
opt("ContextTitle", "Pindah monitor")
opt("ContextAction", '[!CommandMeasure Script "PindahMonitor()"]')
opt("ContextTitle2", "Buka panduan")
opt("ContextAction2", '[!CommandMeasure MeasurePanduan "Run"]')
opt("ContextTitle3", "Muat ulang papan")
opt("ContextAction3", "[!Refresh]")
blank()

a("; Jaga papan tetap di lapisan desktop agar taskbar Windows tidak tertutup")
a("; setelah Rainmeter selesai memuat skin. Pola ini sama dengan Papan Kerja.")
section("MeasureDesktopGuard")
opt("Measure", "Calc")
opt("Formula", "1")
opt("UpdateDivider", "10")
opt("OnUpdateAction", '[!ZPos -2 "BlackBoard"]')
blank()

section("Metadata")
opt("Name", "Black Board")
opt("Author", "Latief Ahmad")
opt("Version", "1.0")
opt("License", "CC BY-NC 4.0")
opt("Information", "Papan gelap 1920x1080 dengan target, catatan, timer, kalender, jadwal salat, dan pemutar musik.")
blank()

section("Variables")
a("; ---- VARIABEL PEMBARUAN ----")
opt("PembaruanId", "blackboard")
opt("PembaruanName", "Black Board")
opt("PembaruanVersion", "1.0")
opt("PembaruanManifest", "https://latiefahmad.github.io/boardland/updates/blackboard.txt")
opt("PembaruanAccent", "182,156,255")
a("; ---- AKHIR VARIABEL PEMBARUAN ----")
a("; Posisi matahari untuk jadwal salat. Ubah bila tinggal di kota lain.")
opt("ShalatLat", "-6.2088")
opt("ShalatLon", "106.8456")
opt("ShalatTz", "7")
blank()

# ---------------------------------------------------------------------------
# measure
# ---------------------------------------------------------------------------
section("MeasureInput")
opt("Measure", "Plugin")
opt("Plugin", "InputText.dll")
opt("X", "142")
opt("Y", "876")
opt("W", "331")
opt("H", "42")
opt("FontFace", "Fredoka")
opt("FontSize", "11.6")
opt("FontColor", "245,241,255,255")
opt("SolidColor", "37,38,45,255")
opt("BorderColor", "182,156,255,255")
opt("AntiAlias", "1")
opt("FocusDismiss", "1")
opt("InputLimit", "0")
opt("UpdateDivider", "-1")
opt("Command1", "[]$UserInput$")
opt("Command2", '[!CommandMeasure Script "CommitInput()"]')
opt("OnDismissAction", '[!CommandMeasure Script "CancelInput()"]')
blank()

section("Script")
opt("Measure", "Script")
opt("ScriptFile", "#@#Lua\\blackboard.lua")
opt("UpdateDivider", "5")
blank()

section("MeasurePanduan")
opt("Measure", "Plugin")
opt("Plugin", "RunCommand")
opt("Program", "powershell.exe")
opt("Parameter", '-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File "#@#Scripts\\BukaPanduan.ps1" -Path "#@#Panduan.txt"')
opt("State", "Hide")
opt("UpdateDivider", "-1")
blank()

section("MeasureIkonDesktop")
opt("Measure", "Plugin")
opt("Plugin", "RunCommand")
opt("Program", "powershell.exe")
opt("Parameter", '-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File "#@#Scripts\\ToggleDesktopIcons.ps1" -Toggle')
opt("State", "Hide")
opt("UpdateDivider", "-1")
blank()

section("MeasureVolume")
opt("Measure", "Plugin")
opt("Plugin", "Win7AudioPlugin.dll")
opt("UpdateDivider", "5")
blank()

a("; ---------- jadwal salat Kemenag ----------")
section("MeasureShalat")
opt("Measure", "Plugin")
opt("Plugin", "RunCommand")
opt("Program", "powershell.exe")
opt("Parameter", '-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File "#@#Scripts\\AmbilSholat.ps1"')
opt("State", "Hide")
opt("UpdateDivider", "-1")
blank()

a("; ---------- foto galeri pilihan pengguna ----------")
section("MeasureFoto")
opt("Measure", "Plugin")
opt("Plugin", "RunCommand")
opt("Program", "powershell.exe")
opt("Parameter", '-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File "#@#Scripts\\PilihFotoGaleri.ps1"')
opt("State", "Hide")
opt("UpdateDivider", "-1")
blank()

a("; ---------- spectrum audio untuk pemutar musik ----------")
section("MeasureAudio")
opt("Measure", "Plugin")
opt("Plugin", "AudioLevel")
opt("Port", "Output")
opt("FFTSize", "1024")
opt("FFTOverlap", "512")
opt("FFTAttack", "12")
opt("FFTDecay", "220")
opt("Bands", "4")
opt("FreqMin", "60")
opt("FreqMax", "12000")
opt("Sensitivity", "35")
opt("UpdateDivider", "1")
blank()
for index in range(4):
    section(f"MeasureBand{index}")
    opt("Measure", "Plugin")
    opt("Plugin", "AudioLevel")
    opt("Parent", "MeasureAudio")
    opt("Type", "Band")
    opt("BandIdx", str(index))
    opt("UpdateDivider", "1")
    blank()

section("RunOpen")
opt("Measure", "Plugin")
opt("Plugin", "RunCommand")
opt("Program", "rundll32.exe")
opt("Parameter", 'url.dll,FileProtocolHandler "https://open.spotify.com"')
opt("State", "Hide")
opt("UpdateDivider", "-1")
blank()

a("; ---------- sesi media Windows ----------")
for name, ptype in (
    ("MeasureMedia", "TITLE"),
    ("MeasureMediaArtist", "ARTIST"),
    ("MeasureMediaAlbum", "ALBUM"),
    ("MeasureMediaCover", "COVER"),
    ("MeasureMediaPosition", "POSITION"),
    ("MeasureMediaDuration", "DURATION"),
    ("MeasureMediaProgress", "PROGRESS"),
    ("MeasureMediaState", "STATE"),
    ("MeasureMediaStatus", "STATUS"),
):
    section(name)
    opt("Measure", "NowPlaying")
    opt("PlayerName", "Windows" if name == "MeasureMedia" else "[MeasureMedia]")
    opt("PlayerType", ptype)
    if name == "MeasureMedia":
        opt("DisableLeadingZero", "1")
    opt("UpdateDivider", "10")
    blank()

# ---------------------------------------------------------------------------
# latar dan dekorasi
# ---------------------------------------------------------------------------
section("MeterWallpaper")
opt("Meter", "Image")
opt("ImageName", "#@#Images\\wallpaper.jpg")
opt("X", "0")
opt("Y", "0")
opt("W", "1920")
opt("H", "1080")
opt("AntiAlias", "1")
blank()

for i, (x, y) in enumerate(((162, 400), (261, 400), (360, 400)), start=1):
    image(f"MeterFoto{i}", x, y, f"#@#Images\\foto{i}.png", 80, 106,
          tip="Klik untuk ganti foto · klik kanan untuk atur ulang",
          action=f'[!CommandMeasure Script "PickPhoto({i})"]',
          right=f'[!CommandMeasure Script "ResetPhoto({i})"]')

# Jam dipecah menjadi jam, titik dua, dan menit supaya titik dua bisa
# berkedip tiap detik tanpa membuat teks bergeser.
string("MeterClockHour", 214, 327, "--", "Fredoka SemiBold", 21,
       "166,240,208,255", "RightCenter", tip="Jam sekarang")
string("MeterClockColon", 217, 327, ":", "Fredoka SemiBold", 21,
       "166,240,208,255", "CenterCenter")
string("MeterClockMinute", 220, 327, "--", "Fredoka SemiBold", 21,
       "166,240,208,255", "LeftCenter", tip="Jam sekarang")

# tombol cepat kanan atas
quick = (
    ("Matahari", 26, "ikon-matahari.png", "68,59,99,255", None),
    ("Suara", 79, "ikon-suara.png", "68,59,99,255", None),
    ("Musik", 133, "ikon-musik.png", "182,156,255,255", "255,255,255,235"),
)
for label, cy, icon, fill, stroke in quick:
    extra = None
    if label == "Musik":
        extra = [f"Ellipse 23,23,23 | Fill Color 0,0,0,0 | StrokeWidth 2 | Stroke Color {stroke}"]
    shape(f"MeterQuick{label}", 1851, cy - 23, 46, 46, 23, fill,
          extra=extra)
    image(f"MeterQuick{label}Ikon", 1864, cy - 10, f"#@#Images\\{icon}", 20, 20)
    if label == "Matahari":
        hit("MeterQuickMatahariHit", 1851, cy - 23, 46, 46,
            '[!CommandMeasure MeasureIkonDesktop "Run"]',
            "Tampilkan / sembunyikan ikon desktop", radius=23)
    elif label == "Suara":
        hit("MeterQuickSuaraHit", 1851, cy - 23, 46, 46,
            '[!CommandMeasure Script "ToggleVolumeHud()"]',
            None, radius=23,
            scroll_up='[!CommandMeasure Script "ChangeVolume(5)"]',
            scroll_down='[!CommandMeasure Script "ChangeVolume(-5)"]',
            middle='[!CommandMeasure Script "ToggleMute()"]')
    else:
        hit("MeterQuickMusikHit", 1851, cy - 23, 46, 46,
            '[!CommandMeasure Script "OpenSpotify()"]',
            "Buka Spotify", radius=23)

# HUD volume muncul saat tombol speaker diklik atau roda mouse dipakai.
shape("MeterVolumeHudShadow", 1644, 47, 196, 72, 16, "0,0,0,95", hidden=True)
shape("MeterVolumeHudBg", 1640, 43, 196, 72, 16, "30,31,36,248", ACCENT, 1.5,
      hidden=True, tip="Volume komputer")
image("MeterVolumeHudIkon", 1654, 57, "#@#Images\\ikon-suara.png", 20, 20,
      hidden=True)
string("MeterVolumeHudLabel", 1682, 56, "Volume", "Fredoka", 10, MUTED,
       "LeftCenter", hidden=True)
string("MeterVolumeHudValue", 1820, 56, "—", "Fredoka Bold", 16, TEXT,
       "RightCenter", w=58, hidden=True)
shape("MeterVolumeHudBarBg", 1654, 88, 164, 6, 3, "54,55,63,255", hidden=True)
section("MeterVolumeHudFill")
opt("Meter", "Bar")
opt("MeasureName", "MeasureVolume")
opt("X", "1654")
opt("Y", "88")
opt("W", "164")
opt("H", "6")
opt("BarOrientation", "Horizontal")
opt("BarColor", ACCENT)
opt("SolidColor", "0,0,0,0")
opt("Hidden", "1")
blank()
hit("MeterVolumeHudHit", 1640, 43, 196, 72,
    '[!CommandMeasure Script "HideVolumeHud()"]',
    "Volume komputer · scroll untuk mengatur", radius=16,
    scroll_up='[!CommandMeasure Script "ChangeVolume(5)"]',
    scroll_down='[!CommandMeasure Script "ChangeVolume(-5)"]',
    middle='[!CommandMeasure Script "ToggleMute()"]')

# ---------------------------------------------------------------------------
# target hari ini
# ---------------------------------------------------------------------------
string("MeterTargetTitle", 140, 590, "Target hari ini", "Fredoka Bold", 21, TEXT)
string("MeterTaskCount", 141, 626, "0 dari 0 selesai", "Fredoka", 11.5, MUTED)

shape("MeterTaskBarBg", 140, 652, 326, 8, 4, "54,55,63,255")
shape("MeterTaskBarFill", 140, 652, 0.1, 8, 4, ACCENT, hidden=True)

TASK_YS = (724, 776, 828)
for i, cy in enumerate(TASK_YS, start=1):
    shape(f"MeterTaskCheck{i}", 140, cy - 17, 34, 34, 9,
          "38,39,45,255", "61,62,71,255", 1.5, action=f'[!CommandMeasure Script "ToggleTask({i})"]',
          tip="Tandai selesai")
    section(f"MeterTaskMark{i}")
    opt("Meter", "Shape")
    opt("Shape", "Path Check | StrokeWidth 3 | Stroke Color 42,33,64,255 | Fill Color 0,0,0,0")
    opt("Check", "7,18 | LineTo 14,25 | LineTo 27,8")
    opt("X", "140")
    opt("Y", f"{cy - 17:g}")
    opt("AntiAlias", "1")
    opt("Hidden", "1")
    opt("LeftMouseUpAction", f'[!CommandMeasure Script "ToggleTask({i})"]')
    opt("ToolTipText", "Tandai selesai")
    blank()
    string(f"MeterTaskText{i}", 184, cy, "", "Fredoka SemiBold", 13, TEXT,
           "LeftCenter", w=252, h=24, clip=1)
    hit(f"MeterTaskTextHit{i}", 178, cy - 18, 268, 36,
        f'[!CommandMeasure Script "EditTask({i})"]',
        "Klik untuk mengubah target")
    string(f"MeterTaskDel{i}", 463, cy, "×", "Fredoka", 17, DIM,
           "CenterCenter", hidden=True)
    hit(f"MeterTaskDelHit{i}", 446, cy - 18, 34, 36,
        f'[!CommandMeasure Script "DeleteTask({i})"]',
        "Hapus target", radius=0)

# teks pada pil input yang sudah digambar wallpaper
string("MeterTaskInputHint", 158, 897, "tambah target, lalu Enter",
       "Fredoka", 11.6, MUTED, "LeftCenter", w=260, h=28, clip=1)
hit("MeterTaskInputHit", 138, 874, 337, 47,
    '[!CommandMeasure Script "AddTask()"]', "Tambah target", radius=23)

string("MeterTaskDoneLink", 468, 941, "hapus yang sudah selesai",
       "Fredoka", 10.5, MUTED, "RightCenter", action='[!CommandMeasure Script "ClearDone()"]',
       tip="Hapus semua target yang sudah selesai")
shape("MeterTaskDoneLine", 316, 947, 152, 1, 0, MUTED, hidden=False)

# ---------------------------------------------------------------------------
# catatan
# ---------------------------------------------------------------------------
string("MeterNotesTitle", 590, 785, "Catatan", "Fredoka Bold", 18, TEXT)

for name, cx, tri in (("Up", 1054, "up"), ("Down", 1104, "down")):
    shape(f"MeterNote{name}", cx - 16, 784, 32, 32, 16, "64,57,92,255",
          action=f'[!CommandMeasure Script "PageNotes({-1 if name == "Up" else 1})"]',
          tip="Halaman catatan sebelumnya" if name == "Up" else "Halaman catatan berikutnya")
    section(f"MeterNote{name}Arrow")
    opt("Meter", "Shape")
    if tri == "up":
        opt("Shape", "Path Tri | Fill Color 221,210,255,255 | StrokeWidth 0")
        opt("Tri", "16,10 | LineTo 9,21 | LineTo 23,21 | ClosePath 1")
    else:
        opt("Shape", "Path Tri | Fill Color 221,210,255,255 | StrokeWidth 0")
        opt("Tri", "16,22 | LineTo 9,11 | LineTo 23,11 | ClosePath 1")
    opt("X", f"{cx - 16:g}")
    opt("Y", "784")
    opt("AntiAlias", "1")
    opt("LeftMouseUpAction", f'[!CommandMeasure Script "PageNotes({-1 if name == "Up" else 1})"]')
    opt("ToolTipText", "Halaman catatan sebelumnya" if name == "Up" else "Halaman catatan berikutnya")
    blank()

shape("MeterNoteAdd", 1124, 784, 96, 32, 16, ACCENT,
      action='[!CommandMeasure Script "AddNote()"]', tip="Tambah catatan")
string("MeterNoteAddText", 1172, 800, "+ catatan", "Fredoka SemiBold", 11.5,
       INK, "CenterCenter", action='[!CommandMeasure Script "AddNote()"]')

for i, x in enumerate((576, 784, 992), start=1):
    shape(f"MeterNoteBg{i}", x, 836, 193, 122, 14, STICKY[i - 1] + ",255", hidden=True)
    string(f"MeterNoteText{i}", x + 13, 849, "", "Fredoka", 12.5,
           "62,42,30,255", "LeftTop", w=168, h=100, wrap=True, hidden=True)
    hit(f"MeterNoteHit{i}", x, 836, 193, 122,
        f'[!CommandMeasure Script "EditNoteSlot({i})"]',
        "Klik untuk ubah · klik kanan untuk hapus",
        right=f'[!CommandMeasure Script "DeleteNoteSlot({i})"]', radius=14)

shape("MeterNoteScrollBg", 1204, 836, 8, 122, 4, "46,47,54,255")
shape("MeterNoteThumb", 1204, 838, 8, 56, 4, ACCENT, hidden=True)

# ---------------------------------------------------------------------------
# kalender
# ---------------------------------------------------------------------------
shape("MeterCalPrev", 1301, 411, 38, 38, 19, ACCENT,
      action='[!CommandMeasure Script "PrevMonth()"]', tip="Bulan sebelumnya")
string("MeterCalPrevArrow", 1320, 430, "<", "Fredoka Bold", 18, INK, "CenterCenter",
       action='[!CommandMeasure Script "PrevMonth()"]', tip="Bulan sebelumnya")
shape("MeterCalNext", 1757, 411, 38, 38, 19, ACCENT,
      action='[!CommandMeasure Script "NextMonth()"]', tip="Bulan berikutnya")
string("MeterCalNextArrow", 1776, 430, ">", "Fredoka Bold", 18, INK, "CenterCenter",
       action='[!CommandMeasure Script "NextMonth()"]', tip="Bulan berikutnya")

string("MeterCalMonth", 1548, 430, "—", "Fredoka Bold", 24, TEXT, "CenterCenter")
string("MeterCalHijri", 1548, 458, "—", "Fredoka", 10.5, MUTED, "CenterCenter")

HARI = ("Sen", "Sel", "Rab", "Kam", "Jum", "Sab", "Min")
for i, label in enumerate(HARI):
    color = "244,160,190,255" if i == 6 else ("183,178,196,255" if i == 5 else MUTED)
    string(f"MeterCalHead{i + 1}", 1347 + i * 67.2, 490, label,
           "Fredoka SemiBold", 10.5, color, "CenterCenter")

# pill tanggal terpilih, digambar sebelum angka agar berada di belakang
shape("MeterCalToday", 0, 0, 62, 32, 16, "0,0,0,0", ACCENT, 1.5, hidden=True)
shape("MeterCalSelected", 0, 0, 62, 32, 16, PINK, ACCENT, 2, hidden=True)

for i in range(1, 43):
    col = (i - 1) % 7
    row = (i - 1) // 7
    cx = 1347 + col * 67.2
    cy = 518 + row * 33
    string(f"MeterCalDay{i}", cx, cy, "", "Fredoka SemiBold", 14, TEXT,
           "CenterCenter", hidden=True)
    hit(f"MeterCalHit{i}", cx - 31, cy - 16, 62, 32,
        f'[!CommandMeasure Script "SelectCell({i})"]', "Pilih tanggal", radius=16)
    shape(f"MeterCalDot{i}", cx - 3, cy + 13, 6, 6, 3, ACCENT, hidden=True)

shape("MeterAgendaLine", 1310, 697, 478, 1, 0, "51,52,60,255")
string("MeterAgendaSummary", 1312, 710, "—", "Fredoka", 11, MUTED,
       "LeftCenter", w=448, h=20, clip=1)
string("MeterAgendaDel", 1772, 710, "×", "Fredoka", 15, DIM, "CenterCenter", hidden=True,
       tip="Hapus agenda tanggal ini")
hit("MeterAgendaDelHit", 1756, 696, 34, 28,
    '[!CommandMeasure Script "DeleteAgenda()"]', "Hapus agenda tanggal ini", radius=0)
string("MeterAgendaInputHint", 1320, 757, "tambah agenda, lalu Enter",
       "Fredoka", 11.5, MUTED, "LeftCenter", w=380, h=26, clip=1)
hit("MeterAgendaInputHit", 1305, 739, 486, 36,
    '[!CommandMeasure Script "AddAgenda()"]', "Tambah agenda", radius=18)

# ---------------------------------------------------------------------------
# timer
# ---------------------------------------------------------------------------
for i, (mode, label, cx) in enumerate((("fokus", "Fokus", 1467), ("rehat", "Rehat", 1543),
                                       ("panjang", "Panjang", 1619))):
    shape(f"MeterTabActive{mode.title()}", 1433 + i * 76, 111, 68, 37, 18.5,
          ACCENT, hidden=(mode != "fokus"))
    string(f"MeterTab{mode.title()}", cx, 129, label, "Fredoka SemiBold", 12,
           INK if mode == "fokus" else MUTED, "CenterCenter",
           action=f'[!CommandMeasure Script "SetMode(\'{mode}\')"]',
           tip=f"Mode {label.lower()}")

string("MeterTimerClock", 1546, 195, "25:00", "Fredoka Bold", 50, TEXT, "CenterCenter")

for i in range(4):
    shape(f"MeterTimerDot{i + 1}", 1463 + i * 23 - 4, 252, 8, 8, 4,
          "64,58,88,255")

string("MeterTimerSessions", 1556, 256, "0 hari ini", "Fredoka", 10.5, MUTED, "LeftCenter")

for label, cx, cy, src, size in (
    ("Reset", 1470, 312, "tombol-reset.png", 50),
    ("Play", 1545, 312, "tombol-play.png", 66),
    ("Skip", 1616, 312, "tombol-skip.png", 52),
):
    image(f"MeterTimer{label}", cx - size / 2, cy - size / 2,
          f"#@#Images\\{src}", size, size)

image("MeterTimerPause", 1545 - 33, 312 - 33, "#@#Images\\tombol-pause.png",
      66, 66, hidden=True)

hit("MeterTimerResetHit", 1470 - 25, 312 - 25, 50, 50,
    '[!CommandMeasure Script "ResetTimer()"]', "Atur ulang timer", radius=25)
hit("MeterTimerPlayHit", 1545 - 33, 312 - 33, 66, 66,
    '[!CommandMeasure Script "ToggleTimer()"]', "Mulai / jeda timer", radius=33)
hit("MeterTimerSkipHit", 1616 - 26, 312 - 26, 52, 52,
    '[!CommandMeasure Script "SkipTimer()"]', "Lewati ke mode berikutnya", radius=26)

# ---------------------------------------------------------------------------
# jadwal salat
# ---------------------------------------------------------------------------
string("MeterPrayerTitle", 1310, 870, "Menuju —", "Fredoka SemiBold", 13, TEXT,
       "LeftCenter", w=430, h=18, clip=1,
       action='[!CommandMeasure Script "GantiDaerah()"]',
       tip="Klik untuk mengganti kota acuan jadwal salat Kemenag")
string("MeterPrayerSource", 1310, 887, "Kemenag - Jakarta", "Fredoka", 8.5, MUTED,
       "LeftCenter", w=300, h=12, clip=1,
       action='[!CommandMeasure Script "GantiDaerah()"]',
       tip="Klik untuk mengganti kota acuan jadwal salat Kemenag")
string("MeterPrayerCountdown", 1791, 870, "--:--:--", "Fredoka Bold", 17, TEXT, "RightCenter")

PRAYER_X = 1303
for i in range(5):
    x = PRAYER_X + i * 100
    shape(f"MeterPrayerActive{i + 1}", x, 903, 88, 60, 15, ACCENT, hidden=(i != 0))
    string(f"MeterPrayerName{i + 1}", x + 44, 919, "—", "Fredoka", 10,
           INK if i == 0 else MUTED, "CenterCenter")
    string(f"MeterPrayerTime{i + 1}", x + 44, 942, "--:--", "Fredoka SemiBold", 14.5,
           INK if i == 0 else TEXT, "CenterCenter")

# ---------------------------------------------------------------------------
# pemutar musik
# ---------------------------------------------------------------------------
image("MeterMediaPill", 549, 658, "#@#Images\\media.png", 683, 76)
image("MeterMediaCover", 562, 668, "", 56, 56, hidden=True,
      measure="MeasureMediaCover", mask="#@#Images\\cover-mask.png",
      tip="Buka Spotify", action='[!CommandMeasure Script "OpenSpotify()"]')
section("MeterMediaCoverRing")
opt("Meter", "Shape")
opt("Shape", "Ellipse 28,28,28 | Fill Color 0,0,0,0 | StrokeWidth 2 | Stroke Color 255,255,255,230")
opt("X", "562")
opt("Y", "668")
opt("AntiAlias", "1")
blank()
string("MeterMediaCoverNote", 590, 696, "♪", "Segoe UI Symbol", 22,
       "54,40,82,255", "CenterCenter", hidden=True)

string("MeterMediaTitle", 632, 675, "Belum ada musik", "Fredoka SemiBold", 14,
       "48,37,72,255", "LeftTop", w=350, h=24, clip=1)
string("MeterMediaArtist", 632, 702, "Buka Spotify untuk mulai", "Fredoka", 10.5,
       "79,63,108,255", "LeftTop", w=350, h=18, clip=1)

for index in range(4):
    section(f"MeterMediaBand{index}")
    opt("Meter", "Bar")
    opt("MeasureName", f"MeasureBand{index}")
    opt("X", str(996 + index * 8))
    opt("Y", "686")
    opt("W", "5")
    opt("H", "16")
    opt("BarOrientation", "Vertical")
    opt("BarColor", "54,40,82,255")
    opt("SolidColor", "0,0,0,0")
    opt("AntiAlias", "1")
    opt("UpdateDivider", "1")
    blank()

for label, cx, icon in (("Prev", 1072, "prev"), ("Play", 1132, "play"), ("Next", 1192, "next")):
    shape(f"MeterMedia{label}Circle", cx - 21, 675, 42, 42, 21, "235,226,255,235")
    section(f"MeterMedia{label}Icon")
    opt("Meter", "Shape")
    if icon == "prev":
        opt("Shape", "Rectangle 8,11,3,20,1.5 | Fill Color 54,40,82,255 | StrokeWidth 0")
        opt("Shape2", "Path Tri | Fill Color 54,40,82,255 | StrokeWidth 0")
        opt("Tri", "31,10 | LineTo 18,21 | LineTo 31,32 | ClosePath 1")
    elif icon == "play":
        opt("Shape", "Path Tri | Fill Color 54,40,82,255 | StrokeWidth 0")
        opt("Tri", "14,11 | LineTo 31,21 | LineTo 14,31 | ClosePath 1")
    else:
        opt("Shape", "Path Tri | Fill Color 54,40,82,255 | StrokeWidth 0")
        opt("Tri", "11,10 | LineTo 24,21 | LineTo 11,32 | ClosePath 1")
        opt("Shape2", "Rectangle 31,11,3,20,1.5 | Fill Color 54,40,82,255 | StrokeWidth 0")
    opt("X", f"{cx - 21:g}")
    opt("Y", "675")
    opt("AntiAlias", "1")
    blank()

section("MeterMediaPauseIcon")
opt("Meter", "Shape")
opt("Shape", "Rectangle 14,11,4,20,1.5 | Fill Color 54,40,82,255 | StrokeWidth 0")
opt("Shape2", "Rectangle 24,11,4,20,1.5 | Fill Color 54,40,82,255 | StrokeWidth 0")
opt("X", "1111")
opt("Y", "675")
opt("AntiAlias", "1")
opt("Hidden", "1")
blank()

hit("MeterMediaPrevHit", 1051, 675, 42, 42,
    '[!CommandMeasure Script "MediaPrevious()"]', "Lagu sebelumnya", radius=21)
hit("MeterMediaPlayHit", 1111, 675, 42, 42,
    '[!CommandMeasure Script "MediaPlayPause()"]', "Putar / jeda", radius=21)
hit("MeterMediaNextHit", 1171, 675, 42, 42,
    '[!CommandMeasure Script "MediaNext()"]', "Lagu berikutnya", radius=21)

# ---------------------------------------------------------------------------
# toast
# ---------------------------------------------------------------------------
shape("MeterToastBg", 750, 988, 420, 40, 20, "46,41,62,245", ACCENT, 1, hidden=True)
string("MeterToastText", 960, 1008, "", "Fredoka", 11.5, TEXT,
       "CenterCenter", hidden=True)

# ---------------------------------------------------------------------------
# pembaruan bersama
# ---------------------------------------------------------------------------
a("; ---- BOARDLAND PEMBARUAN (otomatis) ----")
a("; Label kecil di bawah papan. Hanya tampil saat manifest memuat versi")
a("; yang lebih baru dari versi terpasang.")
section("ScriptPembaruan")
opt("Measure", "Script")
opt("ScriptFile", "#@#Lua\\pembaruan_badge.lua")
opt("UpdateDivider", "5")
blank()
section("MeasurePembaruanManifest")
opt("Measure", "WebParser")
opt("URL", "#PembaruanManifest#")
opt("RegExp", "(?s)(.*)")
opt("UpdateRate", "7200")
opt("UpdateDivider", "1")
opt("FinishAction", '[!CommandMeasure ScriptPembaruan "CekSelesai()"]')
opt("OnConnectErrorAction", '[!CommandMeasure ScriptPembaruan "CekGagal()"]')
opt("OnRegExpErrorAction", '[!CommandMeasure ScriptPembaruan "CekGagal()"]')
blank()
shape("MeterPembaruanBayang", 58, 999, 310, 42, 10, "0,0,0,90", hidden=True,
      group="PembaruanBadge")
shape("MeterPembaruanBg", 54, 995, 310, 42, 10, PANEL, ACCENT, 1.5, hidden=True,
      group="PembaruanBadge")
shape("MeterPembaruanTitik", 72, 1009, 14, 14, 7, ACCENT, hidden=True,
      group="PembaruanBadge")
string("MeterPembaruanTeks", 96, 1016, "Pembaruan", "Fredoka Bold", 11,
       TEXT, "LeftCenter", hidden=True, tip="Lihat pembaruan yang tersedia",
       action='[!CommandMeasure ScriptPembaruan "Buka()"]',
       group="PembaruanBadge")
hit("MeterPembaruanHit", 54, 995, 310, 42,
    '[!CommandMeasure ScriptPembaruan "Buka()"]',
    "Lihat pembaruan yang tersedia", radius=10, group="PembaruanBadge")
a("; ---- AKHIR BOARDLAND PEMBARUAN ----")
blank()

text = "\n".join(lines) + "\n"
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(text, encoding="utf-16")
print(f"BlackBoard.ini: {OUT} ({OUT.stat().st_size} byte)")
