"""Membuat ClassicBoard.ini dari geometri layout.py.

Kanvas 1920x1050. Wallpaper berisi kartu, navigasi, ikon, kucing, buku
jurnal, dan ilustrasi album; skrip ini menambahkan teks serta meter
interaktif di atasnya. Semua INI ditulis UTF-16LE agar teks Indonesia
tampil benar di Rainmeter.

Jalankan dari akar repo:
    py ClassicBoard/source/scripts/make_skin.py
"""

from __future__ import annotations

from pathlib import Path

from layout import (
    BELL, BTN_FOCUS, BTN_TARGET, CAL_ADD, CAL_EVENT_H, CAL_EVENT_TOP,
    CAL_EVENT_W, CAL_EVENT_X, CAL_GRID_W, CAL_LEFT, CAL_NEXT, CAL_PREV,
    CAL_ROW_H, CAL_TOP, CAL_X, CAL_Y, CARDS, cell_cx, cell_cy,
    POMO_CX, POMO_CY, POMO_PLAY, POMO_PRESETS, POMO_RESET, POMO_RING,
    POMO_SKIP, POMO_TABS, PROD_BAR_W, PROD_BAR_X, PROD_CX, PROD_CY,
    PROD_LABEL_W, PROD_RING, PROD_STATS_STEP, PROD_STATS_Y, PROD_VALUE_W,
    QTE_BTN, QTE_TEXT,
    SHORTCUT_PANEL, SHORTCUT_TITLE, SHORTCUT_TILES,
    SHORTCUT_W, SHORTCUT_H, TGT_BAR, TGT_BOXES, TGT_BAR_COLOR, TGT_PERCENT,
    TOAST, TODO_ADD, TODO_FOOTER_Y, TODO_ROW_COUNT, TODO_ROW_H,
    TODO_ROW_TOP, TODO_ROW_W, TODO_ROW_X, TODO_TABS, UPDATE_BADGE,
    USER_CHIP, VERSION, WX_COLUMNS, WX_ICON, WX_STRIP, NAV_ITEMS,
    NAV_ACTIVE, JRN_DATE, JRN_ENTRY, JRN_HIT, JRN_PROMPT, JRN_SAVED,
    JRN_TITLE, MUS_ART, MUS_BAR, MUS_PLAY,
    MUS_PREV, MUS_NEXT, MUS_SHUFFLE, MUS_REPEAT, MUS_VOLUME_BAR,
    MUS_PLAYLIST, MUS_TEXT_X, MUS_TEXT_W, MUS_TITLE_Y, MUS_TITLE_H,
    MUS_ARTIST_Y, MUS_ALBUM_Y, MUS_SOURCE_Y,
)

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "skin" / "ClassicBoard.ini"
VERSION_TEXT = "1.0.0"

FREDOKA = "Fredoka"
FREDOKA_SB = "Fredoka SemiBold"
FREDOKA_B = "Fredoka Bold"
CHEWY = "Chewy"

INK = "62,44,36,255"
INK_SOFT = "118,92,77,255"
MUTED = "158,134,118,255"
ACCENT = "242,166,92,255"
ACCENT_DARK = "214,129,55,255"
ACCENT_SOFT = "252,231,209,255"
CREAM = "255,251,245,255"
GREEN = "150,176,124,255"
RED = "224,130,116,255"
PURPLE = "178,156,196,255"
BLUE = "142,169,193,255"
PAPER = "255,251,245,255"
CARD_EDGE = "243,225,209,255"

UNEDIT = "Klik kanan untuk mengubah tulisan."

PARTS: list[str] = []


def a(*lines: str) -> None:
    for line in lines:
        PARTS.append(line)


def blank() -> None:
    PARTS.append("")


def section(name: str) -> None:
    blank()
    a(f"[{name}]")


def opt(key: str, value: object) -> None:
    a(f"{key}={value}")


def string(
    name: str,
    x: float,
    y: float,
    text: str,
    *,
    font: str = FREDOKA,
    size: float = 10,
    color: str = INK,
    align: str = "LeftTop",
    width: float | None = None,
    height: float | None = None,
    clip: int | None = None,
    style: str | None = None,
    case: str | None = None,
    action: str | None = None,
    rclick: str | None = None,
    tooltip: str | None = None,
    hidden: bool = False,
    group: str | None = None,
    scrollUp: str | None = None,
    scrollDown: str | None = None,
) -> None:
    section(name)
    a("Meter=String")
    opt("X", f"{x:g}")
    opt("Y", f"{y:g}")
    opt("StringAlign", align)
    opt("FontFace", font)
    if style:
        opt("StringStyle", style)
    if case:
        opt("StringCase", case)
    opt("FontSize", f"{size:g}")
    opt("FontColor", color)
    a("AntiAlias=1")
    if width is not None:
        opt("W", f"{width:g}")
    if height is not None:
        opt("H", f"{height:g}")
    if clip is not None:
        opt("ClipString", clip)
    opt("Text", text)
    if hidden:
        opt("Hidden", 1)
    if group:
        opt("Group", group)
    if tooltip:
        opt("ToolTipText", tooltip)
    if action:
        opt("LeftMouseUpAction", action)
    if rclick:
        opt("RightMouseUpAction", rclick)
    if scrollUp:
        opt("MouseScrollUpAction", scrollUp)
    if scrollDown:
        opt("MouseScrollDownAction", scrollDown)
    opt("UpdateDivider", -1)


def shape(
    name: str,
    spec: str,
    x: float,
    y: float,
    *,
    action: str | None = None,
    rclick: str | None = None,
    tooltip: str | None = None,
    hidden: bool = False,
    group: str | None = None,
    scrollUp: str | None = None,
    scrollDown: str | None = None,
) -> None:
    section(name)
    a("Meter=Shape")
    opt("Shape", spec)
    opt("X", f"{x:g}")
    opt("Y", f"{y:g}")
    a("AntiAlias=1")
    if hidden:
        opt("Hidden", 1)
    if group:
        opt("Group", group)
    if tooltip:
        opt("ToolTipText", tooltip)
    if action:
        opt("LeftMouseUpAction", action)
    if rclick:
        opt("RightMouseUpAction", rclick)
    if scrollUp:
        opt("MouseScrollUpAction", scrollUp)
    if scrollDown:
        opt("MouseScrollDownAction", scrollDown)
    opt("UpdateDivider", -1)


def image(
    name: str,
    path: str,
    x: float,
    y: float,
    w: float,
    h: float,
    *,
    hidden: bool = False,
    group: str | None = None,
    action: str | None = None,
    rclick: str | None = None,
    tooltip: str | None = None,
) -> None:
    section(name)
    a("Meter=Image")
    opt("ImageName", path)
    opt("X", f"{x:g}")
    opt("Y", f"{y:g}")
    opt("W", f"{w:g}")
    opt("H", f"{h:g}")
    if hidden:
        opt("Hidden", 1)
    if group:
        opt("Group", group)
    if tooltip:
        opt("ToolTipText", tooltip)
    if action:
        opt("LeftMouseUpAction", action)
    if rclick:
        opt("RightMouseUpAction", rclick)
    opt("UpdateDivider", -1)


def roundline(
    name: str,
    x: float,
    y: float,
    w: float,
    h: float,
    *,
    line_start: float,
    line_length: float,
    line_width: float,
    color: str,
    measure: str | None = None,
    start: float = -1.5708,
    rotation: float = 6.2832,
    hidden: bool = False,
) -> None:
    section(name)
    a("Meter=Roundline")
    if measure:
        opt("MeasureName", measure)
    opt("X", f"{x:g}")
    opt("Y", f"{y:g}")
    opt("W", f"{w:g}")
    opt("H", f"{h:g}")
    opt("StartAngle", f"{start:g}")
    opt("RotationAngle", f"{rotation:g}")
    opt("LineStart", f"{line_start:g}")
    opt("LineLength", f"{line_length:g}")
    opt("LineWidth", f"{line_width:g}")
    opt("LineColor", color)
    a("Solid=1")
    a("AntiAlias=1")
    if hidden:
        opt("Hidden", 1)
    opt("UpdateDivider", -1)


def bar(name: str, measure: str, x: float, y: float, w: float, h: float,
        color: str) -> None:
    section(name)
    a("Meter=Bar")
    opt("MeasureName", measure)
    opt("X", f"{x:g}")
    opt("Y", f"{y:g}")
    opt("W", f"{w:g}")
    opt("H", f"{h:g}")
    a("BarOrientation=Horizontal")
    opt("BarColor", color)
    a("SolidColor=255,251,245,1")
    a("AntiAlias=1")


def hit(name: str, x: float, y: float, w: float, h: float, action: str,
        *, rclick: str | None = None, tooltip: str | None = None,
        radius: float = 10, group: str | None = None,
        hidden: bool = False, scrollUp: str | None = None,
        scrollDown: str | None = None) -> None:
    shape(
        name,
        f"Rectangle 0,0,{w:g},{h:g},{radius:g} | Fill Color 0,0,0,1 | "
        "StrokeWidth 0",
        x, y, action=action, rclick=rclick, tooltip=tooltip, group=group,
        hidden=hidden,
    )
    if scrollUp:
        opt("MouseScrollUpAction", scrollUp)
    if scrollDown:
        opt("MouseScrollDownAction", scrollDown)


TX, TY, TW, TH = CARDS["todo"]
PX_, PY_, PW_, PH_ = CARDS["pomodoro"]

# ------------------------------------------------------------------ header
a("; Classic Board - papan hangat dengan kucing, cuaca, target, dan kalender.")
a("; Semua koordinat memakai kanvas 1920x1050. Berkas INI ditulis")
a("; UTF-16LE. Jangan mengubah encoding tanpa menguji Rainmeter.")
a("; Dibuat oleh ClassicBoard/source/scripts/make_skin.py.")
blank()
section("Rainmeter")
opt("Update", 1000)
opt("AccurateText", 1)
opt("MouseActionCursor", 1)
opt("AlwaysOnTop", -2)
opt("Draggable", 0)
opt("DynamicWindowSize", 0)
opt("DefaultWindowX", 0)
opt("DefaultWindowY", 0)
opt("OnRefreshAction", "[!ZPos -2][!Draggable 0]")
opt("ContextTitle", "Pindah monitor")
opt("ContextAction", '[!CommandMeasure Script "PindahMonitor()"]')
opt("ContextTitle2", "Kembali ke hari ini")
opt("ContextAction2", '[!CommandMeasure Script "GoToday()"]')
opt("ContextTitle3", "Sinkron kalender")
opt("ContextAction3", '[!CommandMeasure Script "SinkronKalender()"]')
opt("ContextTitle4", "Sumber kalender (iCal/ICS)")
opt("ContextAction4", '[!CommandMeasure Script "KalenderSumber()"]')
opt("ContextTitle5", "Interval sinkron kalender (jam)")
opt("ContextAction5", '[!CommandMeasure Script "KalenderInterval()"]')
opt("ContextTitle6", "Label acara sepanjang hari")
opt("ContextAction6", '[!CommandMeasure Script "EditCopy(\'calendarAllDay\')"]')
opt("ContextTitle7", "Atur kota cuaca")
opt("ContextAction7", '[!CommandMeasure Script "AturKota()"]')
opt("ContextTitle8", "Segarkan cuaca")
opt("ContextAction8", '[!CommandMeasure Script "SinkronCuaca()"]')
opt("ContextTitle9", "Interval cuaca (menit)")
opt("ContextAction9", '[!CommandMeasure Script "CuacaInterval()"]')
opt("ContextTitle10", "Target fokus produktivitas (menit)")
opt("ContextAction10", '[!CommandMeasure Script "AturFokusGoal()"]')
opt("ContextTitle11", "Tentang Classic Board")
opt("ContextAction11", '[!CommandMeasure Script "Tentang()"]')
opt("ContextTitle12", "Muat ulang papan")
opt("ContextAction12", "[!Refresh]")
opt("ContextTitle13", "Buka jurnal")
opt("ContextAction13", '[!CommandMeasure Script "BukaJurnal()"]')

section("Metadata")
opt("Name", "Classic Board")
opt("Author", "Latief Ahmad")
opt("Version", VERSION_TEXT)
opt("License", "CC BY-NC 4.0")
opt(
    "Information",
    "Papan hangat 1920x1050 dengan kucing, jam, cuaca Open-Meteo, kalender "
    "iCal/ICS, to-do bertanggal, Pomodoro, produktivitas, musik, target "
    "harian, jurnal, dan kutipan.",
)

section("Variables")
a("; ---- VARIABEL PEMBARUAN ----")
opt("PembaruanId", "classicboard")
opt("PembaruanName", "Classic Board")
opt("PembaruanVersion", VERSION_TEXT)
opt(
    "PembaruanManifest",
    "https://latiefahmad.github.io/boardland/updates/classicboard.txt",
)
opt("PembaruanAccent", "242,166,92")
a("; ---- AKHIR VARIABEL PEMBARUAN ----")

# ------------------------------------------------------------------ measures
section("MeasureInput")
a("Measure=Plugin")
a("Plugin=InputText.dll")
opt("X", 760)
opt("Y", 60)
opt("W", 400)
opt("H", 36)
opt("FontFace", FREDOKA)
opt("FontSize", 11)
opt("FontColor", INK)
opt("SolidColor", PAPER)
opt("BorderColor", PAPER)
opt("AntiAlias", 1)
opt("FocusDismiss", 1)
opt("InputLimit", 600)
opt("UpdateDivider", -1)
a("Command1=[]$UserInput$")
a('Command2=[!CommandMeasure Script "CommitInput()"]')
a('OnDismissAction=[!CommandMeasure Script "CancelInput()"]')

section("MeasureKalender")
a("Measure=Plugin")
a("Plugin=RunCommand")
a("Program=powershell.exe")
a(
    'Parameter=-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden '
    '-File "#@#Scripts\\AmbilKalender.ps1"'
)
a("State=Hide")
a("OutputType=UTF8")
a("UpdateDivider=-1")
a('FinishAction=[!CommandMeasure Script "SinkronSelesai()"]')

section("MeasureCuaca")
a("Measure=Plugin")
a("Plugin=RunCommand")
a("Program=powershell.exe")
a(
    'Parameter=-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden '
    '-File "#@#Scripts\\AmbilCuaca.ps1"'
)
a("State=Hide")
a("OutputType=UTF8")
a("UpdateDivider=-1")
a('FinishAction=[!CommandMeasure Script "CuacaSelesai()"]')

section("Script")
a("Measure=Script")
a("ScriptFile=#@#Lua\\classicboard.lua")
opt("UpdateDivider", 1)

section("ScriptPembaruan")
a("Measure=Script")
a("ScriptFile=#@#Lua\\pembaruan_badge.lua")
opt("UpdateDivider", 5)

section("MeasurePembaruanManifest")
a("Measure=WebParser")
a("URL=#PembaruanManifest#")
a("RegExp=(?s)(.*)")
opt("UpdateRate", 7200)
opt("UpdateDivider", 1)
a('FinishAction=[!CommandMeasure ScriptPembaruan "CekSelesai()"]')
a('OnConnectErrorAction=[!CommandMeasure ScriptPembaruan "CekGagal()"]')
a('OnRegExpErrorAction=[!CommandMeasure ScriptPembaruan "CekGagal()"]')

section("MeasureMusik")
a("Measure=NowPlaying")
a("PlayerName=Windows")
a("PlayerType=TITLE")
a("DisableLeadingZero=1")

for suffix, kind in (
    ("Judul", "TITLE"), ("Artis", "ARTIST"), ("Album", "ALBUM"),
    ("Cover", "COVER"), ("Posisi", "POSITION"), ("Durasi", "DURATION"),
    ("Progres", "PROGRESS"), ("Status", "STATUS"), ("State", "STATE"),
    ("Acak", "SHUFFLE"), ("Ulang", "REPEAT"), ("Volume", "VOLUME"),
):
    section(f"MeasureMusik{suffix}")
    a("Measure=NowPlaying")
    a("PlayerName=[MeasureMusik]")
    a(f"PlayerType={kind}")
    opt("UpdateDivider", 2)

section("MeasureMediaKey")
a("Measure=MediaKey")
opt("UpdateDivider", -1)

section("MeasureVolume")
a("Measure=Plugin")
a("Plugin=Win7AudioPlugin")

for name in (
    "MeasurePomoProgres", "MeasureProdTotal", "MeasureProdTugas",
    "MeasureProdFokus", "MeasureProdBelajar", "MeasureProdOlahraga",
):
    section(name)
    a("Measure=Calc")
    a("Formula=0")
    opt("MinValue", 0)
    opt("MaxValue", 1)
    opt("UpdateDivider", -1)

# ------------------------------------------------------------------ background
image("MeterLatar", "#@#Images\\wallpaper.png", 0, 0, 1920, 1050)

# ------------------------------------------------------------------ navigation
string("MeterMerek", 96, 48, "PurrlyPulse",
       font=FREDOKA_B, size=15.5, color=INK, align="LeftCenter",
       width=230, clip=1,
       rclick='[!CommandMeasure Script "EditCopy(\'brand\')"]',
       tooltip="Klik kanan untuk mengubah nama merek.")
string("MeterChip", 1833, 48, "Purrly!",
       font=FREDOKA_SB, size=9.4, color=ACCENT_DARK,
       align="CenterCenter", width=62, clip=1,
       action='[!CommandMeasure Script "EditCatName()"]',
       rclick='[!CommandMeasure Script "EditCopy(\'chipSuffix\')"]')
NAV_TIPS = {
    "dashboard": "Kembali ke tanggal hari ini. Klik kanan untuk ubah label.",
    "tasks": "Buka tab to-do Hari Ini di kartu To-Do List. "
             "Klik kanan untuk ubah label.",
    "habits": "Sorot kartu Target Harian dan tampilkan progres. "
              "Klik kanan untuk ubah label.",
    "stats": "Sorot kartu Produktivitas dan tampilkan ringkasan. "
             "Klik kanan untuk ubah label.",
    "settings": "Buka menu skin Rainmeter. Klik kanan untuk ubah label.",
}
for item_id, x, w, ix, lx, key in NAV_ITEMS:
    active = item_id == "dashboard"
    string(
        f"MeterNav{item_id.title()}", lx, 48,
        {"dashboard": "Dashboard", "tasks": "Task Manager",
         "habits": "Habit Tracker", "stats": "Productivity",
         "settings": "Settings"}[item_id],
        font=FREDOKA_SB, size=9.3,
        color=ACCENT_DARK if active else INK_SOFT, align="LeftCenter",
        width=w - 26, clip=1,
        action=f'[!CommandMeasure Script "Nav{item_id.title()}()"]',
        rclick=f'[!CommandMeasure Script "EditCopy(\'{key}\')"]')
    hit(f"MeterNavHit{item_id.title()}", x, 28, w, 40,
        f'[!CommandMeasure Script "Nav{item_id.title()}()"]',
        rclick=f'[!CommandMeasure Script "EditCopy(\'{key}\')"]',
        tooltip=NAV_TIPS[item_id], radius=12)
hit("MeterBellHit", *BELL,
    '[!CommandMeasure Script "NotifInfo()"]',
    tooltip="Notifikasi dan pengingat.")
hit("MeterChipHit", *USER_CHIP,
    '[!CommandMeasure Script "EditCatName()"]',
    rclick='[!CommandMeasure Script "EditCopy(\'chipSuffix\')"]',
    tooltip="Klik untuk nama kucing. Klik kanan untuk akhiran chip.",
    radius=20)

# ------------------------------------------------------------------ hero
string("MeterSalam", 76, 112, "Selamat pagi, Purrly!",
       font=FREDOKA_SB, size=11.6, color=INK, width=344, height=22,
       clip=1,
       action='[!CommandMeasure Script "EditCatName()"]',
       rclick='[!CommandMeasure Script "EditCopy(\'greeting\')"]',
       tooltip="Klik untuk nama kucing. Klik kanan untuk pola sapaan.")
string("MeterTanggalHero", 76, 139, "Senin, 7 Desember 2026",
       size=8.6, color=MUTED, width=344, clip=1)
string("MeterJam", 76, 144, "17  39",
       font=FREDOKA_B, size=72, color=INK, width=300, height=94,
       rclick='[!CommandMeasure Script "EditCopy(\'greeting\')"]',
       tooltip="Jam mengikuti waktu komputer.")
string("MeterJamTitik", 159, 144, ":",
       font=FREDOKA_B, size=72, color=INK, align="CenterTop",
       width=20, height=94,
       rclick='[!CommandMeasure Script "EditCopy(\'greeting\')"]',
       tooltip="Jam mengikuti waktu komputer.")
string("MeterHeroSub", 76, 250, "Waktunya tetap fokus dan produktif!",
       size=9.1, color=INK_SOFT, width=344, clip=1,
       rclick='[!CommandMeasure Script "EditCopy(\'heroSub\')"]',
       tooltip=UNEDIT)
shape("MeterTombolFokusBg",
      f"Rectangle 0,0,{BTN_FOCUS[2]},{BTN_FOCUS[3]},12 | "
      "Fill Color 242,166,92,255 | StrokeWidth 0",
      BTN_FOCUS[0], BTN_FOCUS[1],
      action='[!CommandMeasure Script "ToggleTimer()"]',
      tooltip="Mulai atau jeda timer fokus.")
string("MeterTombolFokus", BTN_FOCUS[0] + 83, BTN_FOCUS[1] + 21,
       "Mulai Fokus", font=FREDOKA_SB, size=9.8, color=CREAM,
       align="CenterCenter", width=158, clip=1,
       action='[!CommandMeasure Script "ToggleTimer()"]',
       rclick='[!CommandMeasure Script "EditCopy(\'btnFocus\')"]',
       tooltip="Mulai atau jeda timer fokus.")
shape("MeterTombolTargetBg",
      f"Rectangle 0,0,{BTN_TARGET[2]},{BTN_TARGET[3]},12 | "
      "Fill Color 255,250,244,255 | "
      "StrokeWidth 1.2 | Stroke Color 243,215,189,255",
      BTN_TARGET[0], BTN_TARGET[1],
      action='[!CommandMeasure Script "EditTargetMinutes(1)"]',
      tooltip="Atur target belajar hari ini.")
string("MeterTombolTarget", BTN_TARGET[0] + 83, BTN_TARGET[1] + 21,
       "Atur Target", font=FREDOKA_SB, size=9.8, color=INK_SOFT,
       align="CenterCenter", width=158, clip=1,
       action='[!CommandMeasure Script "EditTargetMinutes(1)"]',
       rclick='[!CommandMeasure Script "EditCopy(\'btnTarget\')"]',
       tooltip="Atur target belajar hari ini.")
string("MeterHeroRingkas", 76, 347, "3 tugas selesai - 1 sesi fokus",
       size=8.2, color=MUTED, width=344, height=18, clip=1,
       rclick='[!CommandMeasure Script "EditCopy(\'heroSummary\')"]',
       tooltip=UNEDIT)

string("MeterShortcutJudul", SHORTCUT_TITLE[0], SHORTCUT_TITLE[1],
       "Pintasan",
       font=FREDOKA_SB, size=8.6, color=ACCENT_DARK, width=120, clip=1,
       rclick='[!CommandMeasure Script "EditCopy(\'shortcutTitle\')"]',
       tooltip=UNEDIT)
SHORTCUT_LABELS = {
    "shortNotes": "Catatan", "shortStudy": "Belajar",
    "shortProject": "Proyek", "shortSchedule": "Jadwal",
    "shortStats": "Statistik", "shortMore": "Lainnya",
}
SHORTCUT_ACTIONS = {
    "shortNotes": "BukaJurnal()", "shortStudy": "EditTargetMinutes(1)",
    "shortProject": "AddTask()", "shortSchedule": "TambahAcara()",
    "shortStats": "ProdInfo()", "shortMore": "BukaMenu()",
}
for key, tx, ty in SHORTCUT_TILES:
    string(f"MeterShortcut{key[5:]}", tx + 38, ty + 27,
           SHORTCUT_LABELS[key], font=FREDOKA_SB, size=8.2, color=INK_SOFT,
           align="LeftCenter", width=72, clip=1,
           rclick=f'[!CommandMeasure Script "EditCopy(\'{key}\')"]')
    hit(f"MeterShortcutHit{key[5:]}", tx, ty, SHORTCUT_W, SHORTCUT_H,
        f'[!CommandMeasure Script "{SHORTCUT_ACTIONS[key]}"]',
        rclick=f'[!CommandMeasure Script "EditCopy(\'{key}\')"]',
        tooltip="Buka pintasan. Klik kanan untuk ubah label.", radius=11)

# ------------------------------------------------------------------ weather
string("MeterCuacaJudul", WX_ICON[0] - 309, WX_ICON[1] - 42, "Cuaca",
       font=FREDOKA_SB, size=13.5, color=INK, width=180, clip=1,
       rclick='[!CommandMeasure Script "EditCopy(\'weatherTitle\')"]',
       tooltip=UNEDIT)
string("MeterCuacaKota", WX_ICON[0] - 309, WX_ICON[1] - 18, "Malang, Jawa Timur",
       size=8.8, color=MUTED, width=290, clip=1,
       action='[!CommandMeasure Script "AturKota()"]',
       tooltip="Klik untuk mengganti kota cuaca.")
string("MeterCuacaSuhu", WX_ICON[0] - 309, WX_ICON[1] - 8, "25°C",
       font=FREDOKA_B, size=52, color=INK, width=280, height=70, clip=1)
string("MeterCuacaKondisi", WX_ICON[0] - 309, WX_ICON[1] + 68, "Berawan",
       font=FREDOKA_SB, size=11.2, color=ACCENT_DARK, width=290, clip=1)
string("MeterCuacaDetail", WX_ICON[0] - 309, WX_ICON[1] + 92,
       "Terasa 30°C - Lembap 91%",
       size=8.3, color=MUTED, width=300, clip=1,
       rclick='[!CommandMeasure Script "EditCopy(\'wxDetail\')"]',
       tooltip="Klik kanan untuk mengubah pola detail cuaca.")
string("MeterCuacaHighLow", WX_ICON[0] - 309, WX_ICON[1] + 110,
       "Tinggi 30° - Rendah 22°",
       size=8.3, color=MUTED, width=300, clip=1,
       rclick='[!CommandMeasure Script "EditCopy(\'wxHighLow\')"]',
       tooltip="Klik kanan untuk mengubah pola suhu tinggi/rendah.")
image("MeterCuacaIkon", "#@#Images\\Ikon\\cuaca-berawan.png",
      WX_ICON[0], WX_ICON[1], WX_ICON[2], WX_ICON[3],
      action='[!CommandMeasure Script "SinkronCuaca()"]',
      tooltip="Klik untuk menyegarkan cuaca.")
for i, (key, label) in enumerate((("sunrise", "Terbit"),
                                  ("sunset", "Terbenam"),
                                  ("rain", "Hujan"))):
    cx = WX_COLUMNS[i]
    string(f"MeterCuacaLabel{i + 1}", cx, WX_STRIP[1] + 26, label,
           size=8.8, color=MUTED, align="CenterTop", width=120, clip=1,
           rclick=f'[!CommandMeasure Script "EditCopy(\'wx{key.title()}\')"]',
           tooltip=UNEDIT)
    string(f"MeterCuacaNilai{i + 1}", cx, WX_STRIP[1] + 42, "-",
           font=FREDOKA_SB, size=11.0, color=INK_SOFT,
           align="CenterTop", width=120, clip=1)
string("MeterCuacaUpdate", WX_ICON[0] + WX_ICON[2], WX_ICON[1] - 38, "-",
       size=7.2, color=MUTED, align="RightTop", width=140, clip=1,
       action='[!CommandMeasure Script "SinkronCuaca()"]',
       rclick='[!CommandMeasure Script "EditCopy(\'wxUpdated\')"]',
       tooltip="Klik untuk menyegarkan cuaca. Klik kanan untuk mengubah pola waktu.")

# ------------------------------------------------------------------ calendar
KX, KY, KW, KH = CARDS["calendar"]
string("MeterKalJudul", CAL_LEFT, KY + 14, "Kalender",
       font=FREDOKA_SB, size=13.5, color=INK, width=180, clip=1,
       rclick='[!CommandMeasure Script "EditCopy(\'calendarTitle\')"]',
       tooltip=UNEDIT)
string("MeterKalBulan", CAL_LEFT + CAL_GRID_W / 2, KY + 48, "Desember 2026",
       font=FREDOKA_SB, size=13.2, color=ACCENT_DARK,
       align="CenterTop", width=190, clip=1,
       action='[!CommandMeasure Script "GoToday()"]',
       rclick='[!CommandMeasure Script "SinkronKalender()"]',
       tooltip="Klik untuk hari ini. Klik kanan untuk sinkron kalender.")
shape("MeterKalPrevHit", "Rectangle 0,0,28,28,9 | Fill Color 0,0,0,1 | "
      "StrokeWidth 0", CAL_PREV[0], CAL_PREV[1],
      action='[!CommandMeasure Script "PrevMonth()"]',
      tooltip="Bulan sebelumnya.")
shape("MeterKalNextHit", "Rectangle 0,0,28,28,9 | Fill Color 0,0,0,1 | "
      "StrokeWidth 0", CAL_NEXT[0], CAL_NEXT[1],
      action='[!CommandMeasure Script "NextMonth()"]',
      tooltip="Bulan berikutnya.")
string("MeterKalTambah", CAL_ADD[0] + CAL_ADD[2] / 2, CAL_ADD[1] + CAL_ADD[3] / 2,
       "+ Acara", font=FREDOKA_SB, size=8.4, color=ACCENT_DARK,
       align="CenterCenter", width=CAL_ADD[2], clip=1,
       action='[!CommandMeasure Script "TambahAcara()"]',
       rclick='[!CommandMeasure Script "EditCopy(\'calendarAdd\')"]')
hit("MeterKalTambahHit", *CAL_ADD,
    '[!CommandMeasure Script "TambahAcara()"]',
    rclick='[!CommandMeasure Script "EditCopy(\'calendarAdd\')"]',
    tooltip="Tambah acara. Klik kanan untuk ubah label.")
for i, label in enumerate(("Sen", "Sel", "Rab", "Kam", "Jum", "Sab", "Min")):
    string(f"MeterKalNama{i + 1}", cell_cx(i + 1), KY + 89, label,
           font=FREDOKA_SB, size=7.8, color=MUTED,
           align="CenterCenter", width=54, clip=1,
           rclick='[!CommandMeasure Script "EditCopy(\'weekdays\')"]',
           tooltip="Klik kanan untuk mengubah nama hari (pisahkan dengan |).")
shape("MeterKalPilih", "Rectangle 0,0,44,24,8 | Fill Color 252,231,209,220 | "
      "StrokeWidth 1.2 | Stroke Color 242,190,143,255", 0, 0, hidden=True)
shape("MeterKalHariIni", "Rectangle 0,0,44,24,8 | Fill Color 0,0,0,0 | "
      "StrokeWidth 1.4 | Stroke Color 242,166,92,255", 0, 0, hidden=True)
for i in range(1, 43):
    cx, cy = cell_cx(i), cell_cy(i)
    shape(
        f"MeterKalHit{i}",
        "Rectangle 0,0,54,26,8 | Fill Color 0,0,0,1 | StrokeWidth 0",
        cx - 27, cy - 13,
        action=f'[!CommandMeasure Script "SelectCell({i})"]',
        tooltip="Pilih tanggal.",
    )
    string(f"MeterKalHari{i}", cx, cy, "",
           size=9.6, color=INK, align="CenterCenter", width=54, clip=1,
           action=f'[!CommandMeasure Script "SelectCell({i})"]')
    shape(
        f"MeterKalTitik{i}",
        "Ellipse 2.2,2.2,2.2 | Fill Color 242,166,92,255 | StrokeWidth 0",
        cx - 2.2, cy + 9.4, hidden=True,
    )
string("MeterKalAgenda", CAL_EVENT_X, KY + 14, "Agenda",
       font=FREDOKA_SB, size=9.2, color=INK, width=110, clip=1,
       rclick='[!CommandMeasure Script "EditCopy(\'calendarAgenda\')"]',
       tooltip=UNEDIT)
string("MeterKalSinkron", CAL_EVENT_X + CAL_EVENT_W, KY + 50, "Sinkron",
       font=FREDOKA_SB, size=7.2, color=ACCENT_DARK, align="RightTop",
       width=80, clip=1,
       action='[!CommandMeasure Script "SinkronKalender()"]',
       rclick='[!CommandMeasure Script "EditCopy(\'calendarSync\')"]',
       tooltip="Klik untuk sinkron. Klik kanan untuk ubah label.")
for i in range(3):
    ry = CAL_EVENT_TOP + i * CAL_EVENT_H + CAL_EVENT_H / 2
    shape(
        f"MeterKalAcaraBg{i + 1}",
        f"Rectangle 0,0,{CAL_EVENT_W},50,10 | Fill Color 255,250,242,200 | "
        "StrokeWidth 1 | Stroke Color 243,228,214,255",
        CAL_EVENT_X, ry - 25, hidden=True,
    )
    shape(
        f"MeterKalAcaraHit{i + 1}",
        f"Rectangle 0,0,{CAL_EVENT_W},50,10 | Fill Color 0,0,0,1 | "
        "StrokeWidth 0",
        CAL_EVENT_X, ry - 25,
        action=f'[!CommandMeasure Script "KlikAcara({i + 1})"]',
        rclick=f'[!CommandMeasure Script "HapusAcara({i + 1})"]',
        tooltip="Klik untuk ubah acara manual. Klik kanan untuk menghapus.",
        hidden=True,
    )
    shape(
        f"MeterKalTitikAcara{i + 1}",
        "Ellipse 2.4,2.4,2.4 | Fill Color 242,166,92,255 | StrokeWidth 0",
        CAL_EVENT_X + 10, ry - 2.4, hidden=True,
    )
    string(
        f"MeterKalAcara{i + 1}", CAL_EVENT_X + 20, ry, "",
        font=FREDOKA_SB, size=7.8, color=ACCENT_DARK, align="LeftCenter",
        width=46, clip=1, hidden=True,
        action=f'[!CommandMeasure Script "KlikAcara({i + 1})"]',
        rclick=f'[!CommandMeasure Script "HapusAcara({i + 1})"]',
    )
    string(
        f"MeterKalTeks{i + 1}", CAL_EVENT_X + 68, ry, "",
        size=8.2, color=INK_SOFT, align="LeftCenter",
        width=CAL_EVENT_W - 74, height=42, clip=2, hidden=True,
        action=f'[!CommandMeasure Script "KlikAcara({i + 1})"]',
        rclick=f'[!CommandMeasure Script "HapusAcara({i + 1})"]',
    )
string("MeterKalKosong", CAL_EVENT_X + CAL_EVENT_W / 2, KY + 135,
       "Belum ada acara. Klik + Acara untuk menambah.",
       size=8.8, color=MUTED, align="CenterTop", width=CAL_EVENT_W,
       height=70, clip=2, hidden=True,
       rclick='[!CommandMeasure Script "EditCopy(\'calendarEmpty\')"]',
       tooltip=UNEDIT)

# ------------------------------------------------------------------ to-do
string("MeterTodoJudul", TODO_ROW_X + 27, TY + 12, "To-Do List",
       font=FREDOKA_SB, size=13.5, color=INK, width=180, clip=1,
       rclick='[!CommandMeasure Script "EditCopy(\'todoTitle\')"]',
       tooltip=UNEDIT)
string("MeterTodoTanggal", TODO_ROW_X + 27, TY + 36, "Hari Ini - 7 Des 2026",
       size=8.2, color=MUTED, width=400, clip=1,
       rclick='[!CommandMeasure Script "EditCopy(\'todoDate\')"]',
       tooltip=UNEDIT)
shape("MeterTodoTabBg", "Rectangle 0,0,96,34,10 | Fill Color 252,231,209,255 | "
      "StrokeWidth 1 | Stroke Color 242,210,180,255", 52, 452, hidden=True)
for tab_id, x, y, w, h in TODO_TABS:
    label = {"today": "Hari Ini", "tomorrow": "Besok",
             "week": "Minggu Ini"}[tab_id]
    key = {"today": "tabToday", "tomorrow": "tabTomorrow",
           "week": "tabWeek"}[tab_id]
    string(f"MeterTodoTab{tab_id.title()}", x + w / 2, y + h / 2, label,
           font=FREDOKA_SB, size=8.2, color=MUTED,
           align="CenterCenter", width=w - 8, clip=1,
           action=f'[!CommandMeasure Script "SetTodoTab(\'{tab_id}\')"]',
           rclick=f'[!CommandMeasure Script "EditCopy(\'{key}\')"]')
    hit(f"MeterTodoTabHit{tab_id.title()}", x, y, w, h,
        f'[!CommandMeasure Script "SetTodoTab(\'{tab_id}\')"]',
        rclick=f'[!CommandMeasure Script "EditCopy(\'{key}\')"]',
        tooltip="Pindah daftar tugas. Klik kanan untuk ubah label.", radius=10)
TODO_SCROLL_UP = '[!CommandMeasure Script "TodoPage(-1)"]'
TODO_SCROLL_DOWN = '[!CommandMeasure Script "TodoPage(1)"]'
shape(
    "MeterTodoPageHit",
    f"Rectangle 0,0,{TODO_ROW_W},{TODO_ROW_COUNT * TODO_ROW_H},10 | "
    "Fill Color 0,0,0,1 | StrokeWidth 0",
    TODO_ROW_X, TODO_ROW_TOP,
    tooltip="Gulir untuk berpindah halaman tugas.",
    scrollUp=TODO_SCROLL_UP, scrollDown=TODO_SCROLL_DOWN,
)
for i in range(1, TODO_ROW_COUNT + 1):
    ry = TODO_ROW_TOP + (i - 1) * TODO_ROW_H
    shape(
        f"MeterTodoBaris{i}",
        f"Rectangle 0,0,{TODO_ROW_W},42,10 | Fill Color 255,250,242,180 | "
        "StrokeWidth 1 | Stroke Color 243,228,214,255",
        TODO_ROW_X, ry + 3, hidden=True,
        scrollUp=TODO_SCROLL_UP, scrollDown=TODO_SCROLL_DOWN,
    )
    shape(
        f"MeterTodoKotak{i}",
        "Rectangle 0,0,20,20,6 | Fill Color 255,251,245,255 | "
        "StrokeWidth 1.4 | Stroke Color 209,174,137,255",
        TODO_ROW_X + 12, ry + 14, hidden=True,
    )
    string(
        f"MeterTodoCek{i}", TODO_ROW_X + 22, ry + 24, "",
        font=FREDOKA_B, size=9.6, color=GREEN, align="CenterCenter",
        width=20, hidden=True,
    )
    string(
        f"MeterTodoTeks{i}", TODO_ROW_X + 42, ry + 24, "",
        size=9.2, color=INK, align="LeftCenter", width=396, clip=1,
        action=f'[!CommandMeasure Script "EditVisibleTask({i})"]',
        rclick=f'[!CommandMeasure Script "ToggleVisibleTask({i})"]',
        tooltip="Klik untuk ubah. Klik kanan untuk selesai atau buka lagi.",
        hidden=True,
        scrollUp=TODO_SCROLL_UP, scrollDown=TODO_SCROLL_DOWN,
    )
    image(
        f"MeterTodoBintang{i}", "#@#Images\\Ikon\\bintang-off.png",
        TODO_ROW_X + 456, ry + 16, 16, 16, hidden=True,
        action=f'[!CommandMeasure Script "TogglePrio({i})"]',
        tooltip="Tandai tugas penting.",
    )
    string(
        f"MeterTodoHapus{i}", TODO_ROW_X + 494, ry + 24, "x",
        font=FREDOKA_SB, size=11, color="196,164,140,255",
        align="CenterCenter", width=20,
        action=f'[!CommandMeasure Script "DeleteVisibleTask({i})"]',
        tooltip="Hapus tugas.", hidden=True,
    )
    shape(
        f"MeterTodoCekHit{i}",
        "Rectangle 0,0,30,30,15 | Fill Color 0,0,0,1 | StrokeWidth 0",
        TODO_ROW_X + 7, ry + 9,
        action=f'[!CommandMeasure Script "ToggleVisibleTask({i})"]',
        tooltip="Tandai selesai atau buka lagi.", hidden=True,
        scrollUp=TODO_SCROLL_UP, scrollDown=TODO_SCROLL_DOWN,
    )
    shape(
        f"MeterTodoBintangHit{i}",
        "Rectangle 0,0,26,26,13 | Fill Color 0,0,0,1 | StrokeWidth 0",
        TODO_ROW_X + 451, ry + 11,
        action=f'[!CommandMeasure Script "TogglePrio({i})"]',
        tooltip="Tandai tugas penting.", hidden=True,
        scrollUp=TODO_SCROLL_UP, scrollDown=TODO_SCROLL_DOWN,
    )
    shape(
        f"MeterTodoHapusHit{i}",
        "Rectangle 0,0,26,26,13 | Fill Color 0,0,0,1 | StrokeWidth 0",
        TODO_ROW_X + 483, ry + 11,
        action=f'[!CommandMeasure Script "DeleteVisibleTask({i})"]',
        tooltip="Hapus tugas.", hidden=True,
        scrollUp=TODO_SCROLL_UP, scrollDown=TODO_SCROLL_DOWN,
    )
string("MeterTodoKosong", 306, TY + 180,
       "Belum ada tugas di daftar ini. Tambah satu hal kecil.",
       size=9.2, color=MUTED, align="CenterTop", width=440,
       height=50, clip=2, hidden=True,
       rclick='[!CommandMeasure Script "EditCopy(\'todoEmpty\')"]',
       tooltip=UNEDIT)
string("MeterTodoInput", TODO_ADD[0] + 36, TODO_ADD[1] + 20,
       "Tambah tugas...", size=9.2, color=MUTED, align="LeftCenter",
       width=420, clip=1,
       action='[!CommandMeasure Script "AddTask()"]',
       rclick='[!CommandMeasure Script "EditCopy(\'todoAdd\')"]',
       tooltip="Klik untuk menambah tugas. Klik kanan untuk mengubah tulisan.")
hit("MeterTodoInputHit", TODO_ADD[0] + 10, TODO_ADD[1] + 4, 34, 34,
    '[!CommandMeasure Script "AddTask()"]',
    tooltip="Tambah tugas.", radius=17)
string("MeterTodoProgres", TODO_ROW_X, TODO_FOOTER_Y, "0/0 selesai",
       size=8.2, color=INK_SOFT, width=200, clip=1,
       rclick='[!CommandMeasure Script "EditCopy(\'todoProgress\')"]',
       tooltip=UNEDIT)
string("MeterTodoPrev", 260, TODO_FOOTER_Y, "<",
       font=FREDOKA_SB, size=9.2, color=MUTED, width=16, clip=1,
       action='[!CommandMeasure Script "TodoPage(-1)"]',
       tooltip="Halaman tugas sebelumnya.")
string("MeterTodoPage", 280, TODO_FOOTER_Y, "1/1",
       font=FREDOKA_SB, size=8.2, color=INK_SOFT, align="CenterTop",
       width=40, clip=1,
       action='[!CommandMeasure Script "TodoPage(1)"]',
       rclick='[!CommandMeasure Script "TodoPage(-1)"]',
       tooltip="Klik untuk halaman berikutnya. Klik kanan untuk kembali.")
string("MeterTodoNext", 324, TODO_FOOTER_Y, ">",
       font=FREDOKA_SB, size=9.2, color=MUTED, width=16, clip=1,
       action='[!CommandMeasure Script "TodoPage(1)"]',
       tooltip="Halaman tugas berikutnya.")
string("MeterTodoFooter", TODO_ROW_X + TODO_ROW_W - 2, TODO_FOOTER_Y,
       "Keep going!", size=8.2, color=ACCENT_DARK, align="RightTop",
       width=220, clip=1,
       rclick='[!CommandMeasure Script "EditCopy(\'todoFooter\')"]',
       tooltip=UNEDIT)

# ------------------------------------------------------------------ pomodoro
string("MeterPomoJudul", PX_ + 51, PY_ + 12, "Pomodoro",
       font=FREDOKA_SB, size=13.5, color=INK, width=180, clip=1,
       rclick='[!CommandMeasure Script "EditCopy(\'pomodoroTitle\')"]',
       tooltip=UNEDIT)
for i, (x, y, w, h) in enumerate(POMO_TABS):
    mode = "fokus" if i == 0 else "rehat"
    key = "pomodoroFocus" if i == 0 else "pomodoroBreak"
    shape(
        f"MeterPomoTabBg{i + 1}",
        f"Rectangle 0,0,{w},{h},9 | Fill Color 242,166,92,255 | StrokeWidth 0",
        x, y, hidden=True,
    )
    string(
        f"MeterPomoTab{i + 1}", x + w / 2, y + h / 2,
        "Fokus" if i == 0 else "Istirahat",
        font=FREDOKA_SB, size=8.4, color=INK_SOFT,
        align="CenterCenter", width=w - 8, clip=1,
        action=f'[!CommandMeasure Script "SetTimerMode(\'{mode}\')"]',
        rclick=f'[!CommandMeasure Script "EditCopy(\'{key}\')"]',
    )
    hit(f"MeterPomoTabHit{i + 1}", x, y, w, h,
        f'[!CommandMeasure Script "SetTimerMode(\'{mode}\')"]',
        rclick=f'[!CommandMeasure Script "EditCopy(\'{key}\')"]',
        tooltip="Pindah mode timer. Klik kanan untuk ubah label.", radius=9)
roundline("MeterPomoRingBg", *POMO_RING, line_start=72, line_length=86,
          line_width=14, color="250,232,214,255", rotation=6.30)
roundline("MeterPomoRing", *POMO_RING, line_start=72, line_length=86,
          line_width=14, color=ACCENT, measure="MeasurePomoProgres",
          rotation=6.30)
string("MeterPomoJam", POMO_CX, POMO_CY - 9, "25:00",
       font=FREDOKA_B, size=26, color=INK, align="CenterCenter",
       width=120, height=36, clip=1,
       action='[!CommandMeasure Script "ToggleTimer()"]',
       tooltip="Klik untuk mulai atau jeda.")
string("MeterPomoMode", POMO_CX, POMO_CY + 21, "FOKUS",
       font=FREDOKA_SB, size=7.2, color=ACCENT_DARK, align="CenterCenter",
       width=100, clip=1, case="Upper")
string("MeterPomoSesiLabel", 826, 462, "Sesi hari ini",
       size=8.0, color=MUTED, width=250, clip=1,
       rclick='[!CommandMeasure Script "EditCopy(\'pomodoroSessionLabel\')"]',
       tooltip=UNEDIT)
string("MeterPomoSesi", 826, 477, "0 sesi - 0 mnt",
       font=FREDOKA_SB, size=10.6, color=INK_SOFT, width=250, clip=1,
       rclick='[!CommandMeasure Script "EditCopy(\'pomodoroSession\')"]',
       tooltip=UNEDIT)
shape("MeterPomoPlayHit", "Rectangle 0,0,48,48,24 | Fill Color 0,0,0,1 | "
      "StrokeWidth 0", POMO_PLAY[0] - 24, POMO_PLAY[1] - 24,
      action='[!CommandMeasure Script "ToggleTimer()"]',
      tooltip="Mulai, jeda, atau lanjutkan timer.")
shape("MeterPomoResetHit", "Rectangle 0,0,38,38,19 | Fill Color 0,0,0,1 | "
      "StrokeWidth 0", POMO_RESET[0] - 19, POMO_RESET[1] - 19,
      action='[!CommandMeasure Script "ResetTimer()"]',
      tooltip="Atur ulang timer.")
shape("MeterPomoSkipHit", "Rectangle 0,0,38,38,19 | Fill Color 0,0,0,1 | "
      "StrokeWidth 0", POMO_SKIP[0] - 19, POMO_SKIP[1] - 19,
      action='[!CommandMeasure Script "SkipTimer()"]',
      tooltip="Lewati sesi ini.")
image("MeterPomoIkon", "#@#Images\\Ikon\\putar.png",
      POMO_PLAY[0] - 7, POMO_PLAY[1] - 7, 14, 14,
      action='[!CommandMeasure Script "ToggleTimer()"]')
PRESET_LABELS = ["25", "5", "15", "Atur"]
PRESET_KEYS = ["preset25", "preset5", "preset15", "presetCustom"]
for i, (value, x, y, w, h) in enumerate(POMO_PRESETS):
    string(f"MeterPomoPreset{i + 1}", x + w / 2, y + h / 2, PRESET_LABELS[i],
           font=FREDOKA_SB, size=9.4, color=INK_SOFT,
           align="CenterCenter", width=w - 6, clip=1,
           action=f'[!CommandMeasure Script "SetPreset({i + 1})"]',
           rclick=f'[!CommandMeasure Script "EditCopy(\'{PRESET_KEYS[i]}\')"]')
    hit(f"MeterPomoPresetHit{i + 1}", x, y, w, h,
        f'[!CommandMeasure Script "SetPreset({i + 1})"]',
        rclick=f'[!CommandMeasure Script "EditCopy(\'{PRESET_KEYS[i]}\')"]',
        tooltip="Pakai durasi ini. Klik kanan untuk ubah label.", radius=10)
string("MeterPomoHint", 826, 630, "25 menit fokus - 5 menit rehat",
       size=8.0, color=MUTED, width=250, height=28, clip=2,
       rclick='[!CommandMeasure Script "EditCopy(\'pomodoroHint\')"]',
       tooltip=UNEDIT)

# ------------------------------------------------------------------ productivity
QX, QY, QW, QH = CARDS["productivity"]
string("MeterProdJudul", QX + 51, QY + 12, "Produktivitas",
       font=FREDOKA_SB, size=13.5, color=INK, width=190, clip=1,
       rclick='[!CommandMeasure Script "EditCopy(\'productivityTitle\')"]',
       tooltip=UNEDIT)
string("MeterProdSub", QX + QW - 24, QY + 14, "Hari Ini",
       font=FREDOKA_SB, size=8.0, color=MUTED, align="RightTop",
       width=90, clip=1,
       rclick='[!CommandMeasure Script "EditCopy(\'productivitySub\')"]',
       tooltip=UNEDIT)
roundline("MeterProdRingBg", *PROD_RING, line_start=46, line_length=60,
          line_width=14, color="247,232,218,255", rotation=6.30)
SEGMENTS = [
    ("Tugas", "MeasureProdTugas", "150,176,124,255"),
    ("Fokus", "MeasureProdFokus", "242,166,92,255"),
    ("Belajar", "MeasureProdBelajar", "178,156,196,255"),
    ("Olahraga", "MeasureProdOlahraga", "224,130,116,255"),
]
SEG_ARC = 6.2832 / 4
SEG_GAP = 0.10
for i, (_, measure, color) in enumerate(SEGMENTS):
    start = -1.5708 + i * SEG_ARC + SEG_GAP / 2
    roundline(f"MeterProdSeg{i + 1}", *PROD_RING, line_start=46,
              line_length=60, line_width=14, color=color, measure=measure,
              start=start, rotation=SEG_ARC - SEG_GAP)
string("MeterProdPersen", PROD_CX, PROD_CY - 8, "0%",
       font=FREDOKA_B, size=21, color=INK, align="CenterCenter",
       width=90, height=28, clip=1)
string("MeterProdCenter", PROD_CX, PROD_CY + 16, "produktif",
       size=7.0, color=MUTED, align="CenterCenter", width=90, clip=1,
       rclick='[!CommandMeasure Script "EditCopy(\'prodCenter\')"]',
       tooltip=UNEDIT)
for i, (label, _, color) in enumerate(SEGMENTS):
    ry = PROD_STATS_Y + i * PROD_STATS_STEP
    string(f"MeterProdLabel{i + 1}", QX + 24, ry, label,
           size=8.2, color=INK_SOFT, width=PROD_LABEL_W, clip=1,
           rclick=f'[!CommandMeasure Script "EditCopy(\'prodLabel{i + 1}\')"]',
           tooltip=UNEDIT)
    shape(
        f"MeterProdBarBg{i + 1}",
        f"Rectangle 0,0,{PROD_BAR_W},6,3 | Fill Color 247,234,221,255 | "
        "StrokeWidth 0",
        PROD_BAR_X, ry + 4,
    )
    shape(
        f"MeterProdBar{i + 1}",
        "Rectangle 0,0,1,6,3 | Fill Color %s | StrokeWidth 0" % color,
        PROD_BAR_X, ry + 4, hidden=True,
    )
    string(f"MeterProdNilai{i + 1}", QX + QW - 24, ry, "0",
           font=FREDOKA_SB, size=8.2, color=INK_SOFT, align="RightTop",
           width=PROD_VALUE_W, clip=1)

# ------------------------------------------------------------------ music
MX, MY, MW, MH = CARDS["music"]
string("MeterMusikJudulKartu", MX + 49, MY + 12, "Sedang Diputar",
       font=FREDOKA_SB, size=13.5, color=INK, width=220, clip=1,
       rclick='[!CommandMeasure Script "EditCopy(\'musicTitle\')"]',
       tooltip=UNEDIT)
shape("MeterMusikCoverBack",
      "Rectangle 0,0,92,92,14 | Fill Color 255,251,245,255 | "
      "StrokeWidth 0",
      MUS_ART[0], MUS_ART[1], hidden=True)
section("MeterMusikCoverArt")
a("Meter=Image")
a("ImageName=#@#Images\\music-placeholder.png")
opt("X", MUS_ART[0])
opt("Y", MUS_ART[1])
opt("W", MUS_ART[2])
opt("H", MUS_ART[3])
a("MaskImageName=#@#Images\\mask-album.png")
a("PreserveAspectRatio=1")
a("AntiAlias=1")
opt("Hidden", 1)
section("MeterMusikCover")
a("Meter=Image")
a("MeasureName=MeasureMusikCover")
opt("X", MUS_ART[0])
opt("Y", MUS_ART[1])
opt("W", MUS_ART[2])
opt("H", MUS_ART[3])
a("MaskImageName=#@#Images\\mask-album.png")
a("PreserveAspectRatio=1")
a("AntiAlias=1")
opt("Hidden", 1)
shape("MeterMusikCoverEdge",
      "Rectangle 0,0,92,92,14 | Fill Color 0,0,0,0 | "
      "StrokeWidth 1.2 | Stroke Color 243,225,209,255",
      MUS_ART[0], MUS_ART[1])
string("MeterMusikJudul", MUS_TEXT_X, MUS_TITLE_Y,
       "Belum ada musik diputar",
       font=FREDOKA_SB, size=10.8, color=INK, width=MUS_TEXT_W,
       height=MUS_TITLE_H, clip=2,
       action='[!CommandMeasure Script "BukaMusik()"]',
       rclick='[!CommandMeasure Script "EditCopy(\'musicEmpty\')"]',
       tooltip="Klik untuk memutar atau menjeda. Klik kanan untuk teks cadangan.")
string("MeterMusikArtis", MUS_TEXT_X, MUS_ARTIST_Y,
       "Buka pemutar yang didukung NowPlaying.",
       size=8.6, color=MUTED, width=MUS_TEXT_W, clip=1,
       rclick='[!CommandMeasure Script "EditCopy(\'musicEmptyHint\')"]',
       tooltip=UNEDIT)
string("MeterMusikAlbum", MUS_TEXT_X, MUS_ALBUM_Y,
       "", size=7.4, color=MUTED, width=MUS_TEXT_W, clip=1, hidden=True)
string("MeterMusikSumber", MUS_TEXT_X, MUS_SOURCE_Y,
       "NowPlaying", size=7.0, color=ACCENT_DARK, width=MUS_TEXT_W, clip=1,
       rclick='[!CommandMeasure Script "EditCopy(\'musicSource\')"]',
       tooltip=UNEDIT)
bar("MeterMusikBar", "MeasureMusikProgres", MUS_BAR[0], MUS_BAR[1],
    MUS_BAR[2], MUS_BAR[3], ACCENT)
string("MeterMusikPosisi", MUS_BAR[0], MUS_BAR[1] + 9, "0:00",
       size=7.4, color=MUTED, width=80, clip=1)
string("MeterMusikDurasi", MUS_BAR[0] + MUS_BAR[2], MUS_BAR[1] + 9, "0:00",
       size=7.4, color=MUTED, align="RightTop", width=80, clip=1)
image("MeterMusikAcak", "#@#Images\\Ikon\\acak.png",
      MUS_SHUFFLE[0] - 10, MUS_SHUFFLE[1] - 10, 20, 20, hidden=True)
hit("MeterMusikAcakHit", MUS_SHUFFLE[0] - 13, MUS_SHUFFLE[1] - 13, 26, 26,
    '[!CommandMeasure MeasureMusik "SetShuffle -1"]',
    tooltip="Acak lagu (didukung NowPlaying).", radius=13, hidden=True)
hit("MeterMusikPrevHit", MUS_PREV[0] - 20, MUS_PREV[1] - 20, 40, 40,
    '[!CommandMeasure MeasureMediaKey "PrevTrack"]',
    tooltip="Lagu sebelumnya.", radius=20)
image("MeterMusikIkon", "#@#Images\\Ikon\\putar.png",
      MUS_PLAY[0] - 7, MUS_PLAY[1] - 7, 14, 14)
hit("MeterMusikPlayHit", MUS_PLAY[0] - 26, MUS_PLAY[1] - 26, 52, 52,
    '[!CommandMeasure MeasureMediaKey "PlayPause"]',
    tooltip="Putar atau jeda.", radius=26)
hit("MeterMusikNextHit", MUS_NEXT[0] - 20, MUS_NEXT[1] - 20, 40, 40,
    '[!CommandMeasure MeasureMediaKey "NextTrack"]',
    tooltip="Lagu berikutnya.", radius=20)
image("MeterMusikUlang", "#@#Images\\Ikon\\ulang.png",
      MUS_REPEAT[0] - 10, MUS_REPEAT[1] - 10, 20, 20, hidden=True)
hit("MeterMusikUlangHit", MUS_REPEAT[0] - 13, MUS_REPEAT[1] - 13, 26, 26,
    '[!CommandMeasure MeasureMusik "SetRepeat -1"]',
    tooltip="Ulang lagu (didukung NowPlaying).", radius=13, hidden=True)
shape("MeterMusikVolumeMute",
      "Line 0,18,18,0 | StrokeWidth 2.4 | Stroke Color 214,129,55,255",
      1488, 648, hidden=True)
hit("MeterMusikVolumeHit", 1480, 640, 42, 34,
    '[!CommandMeasure MeasureVolume "ToggleMute"]',
    tooltip="Klik untuk bisukan. Gulir untuk volume sistem.", radius=10,
    scrollUp='[!CommandMeasure MeasureVolume "ChangeVolume 5"]',
    scrollDown='[!CommandMeasure MeasureVolume "ChangeVolume -5"]')
bar("MeterMusikVolume", "MeasureVolume", MUS_VOLUME_BAR[0],
    MUS_VOLUME_BAR[1], MUS_VOLUME_BAR[2], MUS_VOLUME_BAR[3],
    ACCENT_DARK)
string("MeterMusikVolumeTeks", MUS_VOLUME_BAR[0] + MUS_VOLUME_BAR[2] + 6,
       MUS_VOLUME_BAR[1] - 3, "50%", size=7.2, color=MUTED,
       width=48, clip=1)
hit("MeterMusikVolumeBarHit", MUS_VOLUME_BAR[0] - 6,
    MUS_VOLUME_BAR[1] - 9, MUS_VOLUME_BAR[2] + 12, 24,
    '[!CommandMeasure Script "SetVolumeAt($MouseX$)"]',
    tooltip="Klik atau gulir untuk mengatur volume sistem.", radius=8,
    scrollUp='[!CommandMeasure MeasureVolume "ChangeVolume 5"]',
    scrollDown='[!CommandMeasure MeasureVolume "ChangeVolume -5"]')
string("MeterMusikInfo", MUS_PLAYLIST[0] + 38, MUS_PLAYLIST[1] + 15, "Info",
       font=FREDOKA_SB, size=8.2, color=INK_SOFT, align="LeftCenter",
       width=64, clip=1)
hit("MeterMusikInfoHit", *MUS_PLAYLIST,
    '[!CommandMeasure Script "MusikInfo()"]',
    rclick='[!CommandMeasure Script "EditCopy(\'musicInfo\')"]',
    tooltip="Tentang pemutar musik.")

# ------------------------------------------------------------------ targets
GX, GY, GW, GH = CARDS["targets"]
string("MeterTargetJudul", GX + 51, GY + 12, "Target Harian",
       font=FREDOKA_SB, size=13.5, color=INK, width=230, clip=1,
       rclick='[!CommandMeasure Script "EditCopy(\'targetTitle\')"]',
       tooltip=UNEDIT)
string("MeterTargetHint", GX + 51, GY + 34,
       "Klik kartu untuk mengubah menit.",
       size=8.0, color=MUTED, width=370, clip=1,
       rclick='[!CommandMeasure Script "EditCopy(\'targetHint\')"]',
       tooltip=UNEDIT)
BAR_X, BAR_Y, BAR_W, BAR_H = TGT_BAR
for i, (bx, by, bw, bh) in enumerate(TGT_BOXES):
    tint = TGT_BAR_COLOR[i]
    tint_hex = f"{tint[0]},{tint[1]},{tint[2]},255"
    deep = TGT_PERCENT[i]
    deep_hex = f"{deep[0]},{deep[1]},{deep[2]},255"
    string(f"MeterTargetLabel{i + 1}", bx + 16, by + 14, "Belajar",
           font=FREDOKA_SB, size=9.6, color=INK, width=120, clip=1,
           rclick=f'[!CommandMeasure Script "EditTargetMeta({i + 1})"]')
    # H=48 memberi ruang untuk overshoot digit Fredoka 32 pt (baseline
    # 41,6 px + 0,9 px); H=42 memotong baris terbawah angka 0.
    string(f"MeterTargetNilai{i + 1}", bx + 16, by + 38, "0",
           font=FREDOKA_B, size=32, color=INK, width=90, height=48, clip=1,
           action=f'[!CommandMeasure Script "EditTargetMinutes({i + 1})"]')
    string(f"MeterTargetUnit{i + 1}", bx + 94, by + 58, "mnt",
           size=8.8, color=INK_SOFT, width=44, clip=1,
           rclick='[!CommandMeasure Script "EditCopy(\'unitMinutes\')"]')
    string(f"MeterTargetGoal{i + 1}", bx + 16, by + 86, "dari 60 mnt",
           size=8.0, color=INK_SOFT, width=148, clip=1,
           action=f'[!CommandMeasure Script "EditTargetMeta({i + 1})"]',
           rclick='[!CommandMeasure Script "EditCopy(\'targetGoal\')"]')
    shape(
        f"MeterTargetBar{i + 1}",
        f"Rectangle 0,0,1,{BAR_H},{BAR_H / 2:g} | Fill Color {tint_hex} | "
        "StrokeWidth 0",
        bx + BAR_X, by + BAR_Y, hidden=True,
    )
    string(f"MeterTargetPersen{i + 1}", bx + 16, by + 152, "0%",
           font=FREDOKA_SB, size=9.4, color=deep_hex, width=100, clip=1)
    string(f"MeterTargetFootnote{i + 1}", bx + 16, by + 207,
           "Klik untuk ubah", size=7.2, color=MUTED, width=148, clip=1,
           rclick=f'[!CommandMeasure Script "EditCopy(\'targetFoot\')"]')
    hit(f"MeterTargetHit{i + 1}", bx, by, bw, bh,
        f'[!CommandMeasure Script "EditTargetMinutes({i + 1})"]',
        rclick=f'[!CommandMeasure Script "EditTargetMeta({i + 1})"]',
        tooltip="Klik untuk ubah menit. Klik kanan untuk ubah teks.",
        radius=16)
    # Dua sasaran kecil di atas hit utama supaya satuan dan catatan kaki
    # tetap bisa diubah. Tanpa tooltip agar tidak menumpuk dengan hit utama.
    hit(f"MeterTargetUnitHit{i + 1}", bx + 94, by + 56, 44, 18,
        f'[!CommandMeasure Script "EditTargetMinutes({i + 1})"]',
        rclick='[!CommandMeasure Script "EditCopy(\'unitMinutes\')"]',
        radius=4)
    hit(f"MeterTargetFootHit{i + 1}", bx + 16, by + 201, 148, 20,
        f'[!CommandMeasure Script "EditTargetMinutes({i + 1})"]',
        rclick='[!CommandMeasure Script "EditCopy(\'targetFoot\')"]',
        radius=4)

# ------------------------------------------------------------------ journal
string("MeterJurnalJudul", JRN_TITLE[0], JRN_TITLE[1], "Jurnal",
       font=FREDOKA_SB, size=13.5, color=INK, width=180, clip=1,
       rclick='[!CommandMeasure Script "EditCopy(\'journalTitle\')"]',
       tooltip=UNEDIT)
string("MeterJurnalTanggal", JRN_DATE[0], JRN_DATE[1], "7 Des",
       font=FREDOKA_SB, size=8.0, color=ACCENT_DARK, align="RightTop",
       width=100, clip=1)
string("MeterJurnalPrompt", JRN_PROMPT[0], JRN_PROMPT[1],
       "Apa satu hal baik hari ini?",
       font=FREDOKA_SB, size=8.4, color=INK_SOFT, align="CenterTop",
       width=JRN_PROMPT[2], height=JRN_PROMPT[3], clip=1,
       rclick='[!CommandMeasure Script "EditCopy(\'journalPrompt\')"]',
       tooltip=UNEDIT)
string("MeterJurnalIsi", JRN_ENTRY[0], JRN_ENTRY[1], "",
       size=8.3, color=INK_SOFT, align="CenterTop",
       width=JRN_ENTRY[2], height=JRN_ENTRY[3], clip=2,
       rclick='[!CommandMeasure Script "EditCopy(\'journalEmpty\')"]',
       tooltip=UNEDIT)
string("MeterJurnalSimpan", JRN_SAVED[0], JRN_SAVED[1], "Tersimpan otomatis",
       size=7.2, color=MUTED, align="CenterTop",
       width=JRN_SAVED[2], height=JRN_SAVED[3], clip=1,
       rclick='[!CommandMeasure Script "EditCopy(\'journalSaved\')"]',
       tooltip=UNEDIT)
hit("MeterJurnalHit", JRN_HIT[0], JRN_HIT[1], JRN_HIT[2], JRN_HIT[3],
    '[!ActivateConfig "ClassicBoard\\Jurnal" "Jurnal.ini"]',
    tooltip="Buka jurnal hari ini", radius=10)

# ------------------------------------------------------------------ quote
RX, RY, RW, RH = CARDS["quote"]
string("MeterQuoteJudul", RX + 48, RY + 14, "Kutipan Hari Ini",
       font=FREDOKA_SB, size=8.2, color=MUTED, width=220, clip=1,
       case="Upper",
       rclick='[!CommandMeasure Script "EditCopy(\'quoteTitle\')"]',
       tooltip=UNEDIT)
string("MeterQuoteTeks", QTE_TEXT[0], QTE_TEXT[1], "Fokus sekarang, rayakan nanti.",
       font=CHEWY, size=18.5, color=INK, width=QTE_TEXT[2],
       height=112, clip=2, align="CenterTop",
       action='[!CommandMeasure Script "EditQuote()"]',
       rclick='[!CommandMeasure Script "NextQuote()"]',
       tooltip="Klik untuk ubah kutipan. Klik kanan untuk kutipan lain.")
string("MeterQuoteNote", QTE_TEXT[0], QTE_TEXT[1] + 140,
       "satu langkah kecil dulu",
       size=8.8, color=MUTED, width=380, clip=1, align="CenterTop",
       rclick='[!CommandMeasure Script "EditCopy(\'quoteNote\')"]',
       tooltip=UNEDIT)
string("MeterQuoteGanti", QTE_BTN[0] + 4, QTE_BTN[1] + QTE_BTN[3] / 2, "Ganti",
       font=FREDOKA_SB, size=7.8, color=INK_SOFT, align="LeftCenter",
       width=42, clip=1,
       action='[!CommandMeasure Script "NextQuote()"]',
       rclick='[!CommandMeasure Script "EditCopy(\'quoteNext\')"]',
       tooltip="Kutipan berikutnya.")
hit("MeterQuoteHit", *QTE_BTN,
    '[!CommandMeasure Script "NextQuote()"]',
    rclick='[!CommandMeasure Script "EditCopy(\'quoteNext\')"]',
    tooltip="Kutipan berikutnya.")

# ------------------------------------------------------------------ sorot kartu
# Sorotan singkat dari navigasi atas: menandai kartu tujuan tanpa
# membuat halaman baru. Tersembunyi sampai Lua menampilkannya.
for name, box in (
    ("MeterSorotTodo", CARDS["todo"]),
    ("MeterSorotProd", CARDS["productivity"]),
    ("MeterSorotTarget", CARDS["targets"]),
):
    sx, sy, sw, sh = box
    shape(
        name,
        f"Rectangle 2,2,{sw - 4:g},{sh - 4:g},17 | "
        "Fill Color 0,0,0,0 | StrokeWidth 2.2 | "
        "Stroke Color 242,166,92,215",
        sx, sy, hidden=True,
    )

# ------------------------------------------------------------------ footer
string("MeterVersi", VERSION[0], VERSION[1],
       f"Classic Board {VERSION_TEXT} - BoardLand",
       size=7.2, color=MUTED, width=380, clip=1,
       rclick='[!CommandMeasure Script "EditCopy(\'versionText\')"]',
       tooltip=UNEDIT)
BX, BY, BW, BH = UPDATE_BADGE
shape(
    "MeterPembaruanBayang",
    "Rectangle 0,0,244,30,15 | Fill Color 70,46,33,55 | StrokeWidth 0",
    BX + 2, BY + 2, hidden=True, group="PembaruanBadge",
)
shape(
    "MeterPembaruanBg",
    "Rectangle 0,0,244,30,15 | Fill Color 255,249,238,245 | "
    "StrokeWidth 1.2 | Stroke Color 235,197,158,255",
    BX, BY, hidden=True, group="PembaruanBadge",
)
shape(
    "MeterPembaruanTitik",
    "Ellipse 5,5,5 | Fill Color 242,166,92,255 | StrokeWidth 0",
    BX + 16, BY + 10, hidden=True, group="PembaruanBadge",
)
string(
    "MeterPembaruanTeks", BX + 34, BY + 8, "Pembaruan",
    font=FREDOKA_SB, size=8.4, color=INK,
    action='[!CommandMeasure ScriptPembaruan "Buka()"]',
    tooltip="Lihat pembaruan yang tersedia.",
    hidden=True, group="PembaruanBadge",
)
shape(
    "MeterPembaruanHit",
    "Rectangle 0,0,244,30,15 | Fill Color 0,0,0,1 | StrokeWidth 0",
    BX, BY,
    action='[!CommandMeasure ScriptPembaruan "Buka()"]',
    tooltip="Lihat pembaruan yang tersedia.",
    hidden=True, group="PembaruanBadge",
)

# ------------------------------------------------------------------ toast
shape(
    "MeterToastBg",
    "Rectangle 0,0,620,30,15 | Fill Color 255,249,238,248 | "
    "StrokeWidth 1.2 | Stroke Color 235,197,158,255",
    TOAST[0], TOAST[1], hidden=True, group="Toast",
)
string("MeterToastTeks", TOAST[0] + TOAST[2] / 2, TOAST[1] + 15, "",
       font=FREDOKA_SB, size=8.8, color=INK, align="CenterCenter",
       width=TOAST[2] - 40, clip=1,
       hidden=True, group="Toast")

# ------------------------------------------------------------------ input
shape(
    "MeterInputDim",
    "Rectangle 0,0,1920,1050 | Fill Color 46,32,23,64 | StrokeWidth 0",
    0, 0,
    action='[!CommandMeasure Script "CancelInput()"]',
    hidden=True,
)
shape(
    "MeterInputShadow",
    "Rectangle 0,0,10,10,12 | Fill Color 80,50,30,42 | StrokeWidth 0",
    -100, -100, hidden=True,
)
shape(
    "MeterInputFrame",
    "Rectangle 0,0,10,10,10 | Fill Color 255,251,245,255 | "
    "StrokeWidth 1.6 | Stroke Color 242,166,92,255",
    -100, -100, hidden=True,
)
string("MeterInputLabel", -100, -100, "",
       font=FREDOKA_SB, size=8.2, color=ACCENT_DARK,
       align="LeftCenter", width=320, height=18, clip=1, hidden=True)

text = "\n".join(PARTS).rstrip() + "\n"
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_bytes(b"\xff\xfe" + text.encode("utf-16-le"))
print(f"ClassicBoard.ini: {OUT} ({OUT.stat().st_size} byte, {len(PARTS)} baris)")
