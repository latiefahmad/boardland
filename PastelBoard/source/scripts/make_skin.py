"""Membuat PastelBoard.ini dari geometri layout.py.

Kanvas 1920x1050. Wallpaper berisi kartu, tombol, dan ornamen; skrip ini
menambahkan teks serta meter interaktif di atasnya. Semua INI ditulis
UTF-16LE agar teks Indonesia tampil benar di Rainmeter.

Jalankan dari akar repo:
    py PastelBoard/source/scripts/make_skin.py
"""

from __future__ import annotations

from pathlib import Path

from layout import (
    CARDS, DOCK_CENTERS, DOCK_ICON, DOCK_LABEL_Y, DOCK_Y,
)

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "skin" / "PastelBoard.ini"

FREDOKA = "Fredoka"
FREDOKA_SB = "Fredoka SemiBold"
FREDOKA_B = "Fredoka Bold"
POPPINS = "Poppins"
PARISIENNE = "Parisienne"
SILKSCREEN = "Silkscreen"

INK = "61,44,43,255"
INK_SOFT = "104,84,78,255"
MUTED = "145,124,118,255"
CORAL = "184,74,74,255"
ROSE = "198,101,122,255"
YELLOW = "216,164,53,255"
YELLOW_DARK = "176,124,32,255"
TEAL = "49,128,126,255"
BLUE = "58,105,153,255"
PURPLE = "112,86,157,255"
GREEN = "74,122,84,255"
GREEN_SOFT = "111,160,119,255"
CARD_WHITE = "255,253,248,255"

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
    action: str | None = None,
    rclick: str | None = None,
    tooltip: str | None = None,
    hidden: bool = False,
    group: str | None = None,
    inline: str | None = None,
) -> None:
    section(name)
    a("Meter=String")
    opt("X", f"{x:g}")
    opt("Y", f"{y:g}")
    opt("StringAlign", align)
    opt("FontFace", font)
    if style:
        opt("StringStyle", style)
    opt("FontSize", f"{size:g}")
    opt("FontColor", color)
    a("AntiAlias=1")
    if width is not None:
        opt("W", f"{width:g}")
    if height is not None:
        opt("H", f"{height:g}")
    if clip is not None:
        opt("ClipString", clip)
    if inline:
        a(inline)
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
    opt("UpdateDivider", -1)


def image(name: str, path: str, x: float, y: float, w: float, h: float,
          *, hidden: bool = False) -> None:
    section(name)
    a("Meter=Image")
    opt("ImageName", path)
    opt("X", f"{x:g}")
    opt("Y", f"{y:g}")
    opt("W", f"{w:g}")
    opt("H", f"{h:g}")
    if hidden:
        opt("Hidden", 1)
    opt("UpdateDivider", -1)


QX, QY, QW, QH = CARDS["quick"]
CX, CY, CW, CH = CARDS["clock"]
TX, TY, TW, TH = CARDS["today"]
KX, KY, KW, KH = CARDS["calendar"]
PX, PY, PW, PH = CARDS["top3"]
FX, FY, FW, FH = CARDS["focus"]
AX, AY, AW, AH = CARDS["agenda"]
BX, BY, BW, BH = CARDS["purchasing"]
WX, WY, WW, WH = CARDS["weekly"]
NX, NY, NW, NH = CARDS["notes"]

CAL_LEFT = KX + 24
CAL_CW = (KW - 48) / 7
CAL_TOP = KY + 74
CAL_RH = 45


def kal_cx(i: int) -> float:
    col = (i - 1) % 7
    return CAL_LEFT + CAL_CW * (col + 0.5)


def kal_cy(i: int) -> float:
    row = (i - 1) // 7
    return CAL_TOP + CAL_RH * (row + 0.5)


# ------------------------------------------------------------------ header
a("; Pastel Board - papan pastel untuk hari yang lembut.")
a("; Semua koordinat memakai kanvas 1920x1050. Berkas INI ditulis")
a("; UTF-16LE. Jangan mengubah encoding tanpa menguji Rainmeter.")
a("; Dibuat oleh PastelBoard/source/scripts/make_skin.py.")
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
opt("ContextTitle3", "Muat ulang papan")
opt("ContextAction3", "[!Refresh]")

section("Metadata")
opt("Name", "Pastel Board")
opt("Author", "Latief Ahmad")
opt("Version", "1.0")
opt("License", "CC BY-NC 4.0")
opt(
    "Information",
    "Papan pastel 1920x1050: quick links, top 3, jam, task, timer fokus, "
    "kalender, agenda, pengeluaran harian, jadwal mingguan, catatan, dan "
    "dock aplikasi.",
)

section("Variables")
a("; ---- VARIABEL PEMBARUAN ----")
opt("PembaruanId", "pastelboard")
opt("PembaruanName", "Pastel Board")
opt("PembaruanVersion", "1.0")
opt(
    "PembaruanManifest",
    "https://latiefahmad.github.io/boardland/updates/pastelboard.txt",
)
opt("PembaruanAccent", "198,101,122")
a("; ---- AKHIR VARIABEL PEMBARUAN ----")

# ------------------------------------------------------------------ measures
section("MeasureInput")
a("Measure=Plugin")
a("Plugin=InputText.dll")
opt("X", 740)
opt("Y", 60)
opt("W", 240)
opt("H", 34)
opt("FontFace", FREDOKA)
opt("FontSize", 11)
opt("FontColor", INK)
opt("SolidColor", CARD_WHITE)
opt("BorderColor", ROSE)
opt("AntiAlias", 1)
opt("FocusDismiss", 1)
opt("InputLimit", 180)
opt("UpdateDivider", -1)
a("Command1=[]$UserInput$")
a('Command2=[!CommandMeasure Script "CommitInput()"]')
a('OnDismissAction=[!CommandMeasure Script "CancelInput()"]')

section("MeasurePilihFile")
a("Measure=Plugin")
a("Plugin=RunCommand")
a("Program=powershell.exe")
a(
    'Parameter=-NoProfile -STA -ExecutionPolicy Bypass -WindowStyle Hidden '
    '-File "#@#Scripts\\pilih_target.ps1" -Mode File'
)
a("State=Hide")
a("OutputType=UTF8")
a("UpdateDivider=-1")
a('FinishAction=[!CommandMeasure Script "PilihSelesai(\'file\')"]')

section("MeasurePilihFolder")
a("Measure=Plugin")
a("Plugin=RunCommand")
a("Program=powershell.exe")
a(
    'Parameter=-NoProfile -STA -ExecutionPolicy Bypass -WindowStyle Hidden '
    '-File "#@#Scripts\\pilih_target.ps1" -Mode Folder'
)
a("State=Hide")
a("OutputType=UTF8")
a("UpdateDivider=-1")
a('FinishAction=[!CommandMeasure Script "PilihSelesai(\'folder\')"]')

section("Script")
a("Measure=Script")
a("ScriptFile=#@#Lua\\pastelboard.lua")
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

# ------------------------------------------------------------------ background
image("MeterLatar", "#@#Images\\wallpaper.png", 0, 0, 1920, 1050)

# ------------------------------------------------------------------ quick links
string("MeterQuickJudul", QX + 48, QY + 18, "Quick Links",
       font=FREDOKA_SB, size=13, color=YELLOW_DARK)
string("MeterQuickSub", QX + QW - 24, QY + 20, "4 pintasan",
       size=8.5, color=MUTED, align="RightTop")
QUICK_ICONS = [
    "icon_arsip.png", "icon_unduhan.png", "icon_invoice.png",
    "icon_penawaran.png",
]
for i in range(4):
    cy = QY + 78 + i * 48
    image(
        f"MeterQuickIkon{i + 1}", f"#@#Images\\{QUICK_ICONS[i]}",
        QX + 30, cy - 13, 26, 26,
    )
    string(
        f"MeterQuickLabel{i + 1}", QX + 66, cy, f"Pintasan {i + 1}",
        font=FREDOKA_SB, size=10.6, color=INK, align="LeftCenter",
        width=QW - 126, clip=1,
        action=f'[!CommandMeasure Script "OpenLink({i + 1})"]',
        tooltip="Klik untuk membuka. Klik kanan untuk memilih aplikasi, folder, atau target manual.",
    )
# Area klik dibuat setelah ikon dan label supaya menjadi lapisan teratas:
# klik kanan di mana pun pada baris membuka menu pilihan target.
for i in range(4):
    shape(
        f"MeterQuickHit{i + 1}",
        f"Rectangle 0,0,{QW - 48},40,10 | Fill Color 0,0,0,1 | StrokeWidth 0",
        QX + 24, QY + 58 + i * 48,
        action=f'[!CommandMeasure Script "OpenLink({i + 1})"]',
        rclick=f'[!CommandMeasure Script "ContextLink({i + 1})"]',
        tooltip="Klik untuk membuka. Klik kanan untuk memilih aplikasi, folder, atau target manual.",
    )

# ------------------------------------------------------------------ top 3
string("MeterTop3Judul", PX + 48, PY + 18, "Top 3 Hari Ini",
       font=FREDOKA_SB, size=13, color=GREEN)
string("MeterTop3Sub", PX + PW - 24, PY + 20, "prioritas",
       size=8.5, color=MUTED, align="RightTop")
PRIO_NAMES = ["Draft penawaran vendor", "Cek invoice masuk", "Rapikan arsip PO"]
for i in range(3):
    cy = PY + 96 + i * 82
    string(
        f"MeterTop3Nomor{i + 1}", PX + 39, cy, str(i + 1),
        font=FREDOKA_B, size=10.5, color=GREEN, align="CenterCenter",
    )
    string(
        f"MeterTop3Teks{i + 1}", PX + 66, cy - 17, PRIO_NAMES[i],
        size=11, color=INK, width=PW - 96, height=34, clip=2,
        action=f'[!CommandMeasure Script "TogglePriority({i + 1})"]',
        rclick=f'[!CommandMeasure Script "EditPriority({i + 1})"]',
        tooltip="Klik untuk tandai selesai. Klik kanan untuk mengubah.",
    )
string("MeterTop3Hint", PX + 66, PY + 310,
       "Klik untuk selesai. Klik kanan untuk ubah.",
       size=7.8, color=MUTED, width=PW - 96, height=22, clip=2)

# ------------------------------------------------------------------ clock
string("MeterClockScript", CX + CW / 2, CY + 8, "Let's grow together",
       font=PARISIENNE, size=24, color=ROSE, align="CenterTop")
string("MeterClockSalam", CX + CW / 2, CY + 58, "Selamat malam, Latief",
       font=FREDOKA_SB, size=14, color=INK_SOFT, align="CenterTop",
       action='[!CommandMeasure Script "EditName()"]',
       tooltip="Klik untuk mengganti nama sapaan.")
string("MeterClockJam", CX + CW / 2, CY + 92, "--:--",
       font=POPPINS, size=58, color=INK, align="CenterTop")
string("MeterClockRingkas", CX + CW / 2, CY + 196, "0 task - 0 agenda",
       size=9.2, color=MUTED, align="CenterTop")
string("MeterClockTanggal", CX + CW / 2, CY + 252, "Memuat tanggal...",
       font=FREDOKA_SB, size=10, color=INK_SOFT, align="CenterCenter")

# ------------------------------------------------------------------ today task
string("MeterTodayJudul", TX + 48, TY + 18, "Today Task",
       font=FREDOKA_SB, size=13, color="201,138,75,255")
shape(
    "MeterTodayChipAktif",
    "Rectangle 0,0,128,30,15 | Fill Color 250,231,210,220 | "
    "StrokeWidth 1 | Stroke Color 201,138,75,255",
    TX + 24, TY + 56,
)
TODAY_FILTERS = ["Semua", "Aktif", "Selesai"]
for i, label in enumerate(TODAY_FILTERS):
    cx = TX + 88 + i * 136
    string(
        f"MeterTodayChip{i + 1}", cx, TY + 71, label,
        font=FREDOKA_SB, size=9.2, color=MUTED, align="CenterCenter",
        action=f'[!CommandMeasure Script "SetTodoFilter(\'{label.lower()}\')"]',
        tooltip="Saring daftar task.",
    )
string("MeterTodayRingkas", TX + 26, TY + 100, "0 dari 0 selesai",
       size=9.2, color=MUTED)
string("MeterTodayKosong", TX + TW / 2, TY + 300,
       "Belum ada task.\\nTambahkan lewat kolom di bawah.",
       size=10, color=MUTED, align="CenterCenter", width=TW - 60, height=44,
       clip=2, hidden=True)
for i in range(5):
    ry = TY + 128 + i * 80
    string(
        f"MeterTaskCek{i + 1}", TX + 50, ry + 32, "",
        font=FREDOKA_B, size=11, color=GREEN, align="CenterCenter",
        hidden=True,
    )
    string(
        f"MeterTaskTeks{i + 1}", TX + 74, ry + 10, "",
        size=10.2, color=INK, width=TW - 148, height=44, clip=2,
        action=f'[!CommandMeasure Script "EditVisibleTask({i + 1})"]',
        rclick=f'[!CommandMeasure Script "ToggleVisibleTask({i + 1})"]',
        tooltip="Klik untuk ubah. Klik kanan untuk selesai.",
        hidden=True,
    )
    shape(
        f"MeterTaskHapusHit{i + 1}",
        "Rectangle 0,0,28,26,7 | Fill Color 0,0,0,1 | StrokeWidth 0",
        TX + TW - 64, ry + 19,
        action=f'[!CommandMeasure Script "DeleteVisibleTask({i + 1})"]',
        tooltip="Hapus task.",
        hidden=True,
    )
    string(
        f"MeterTaskHapus{i + 1}", TX + TW - 50, ry + 32, "x",
        font=FREDOKA_SB, size=10.5, color="196,164,140,255",
        align="CenterCenter",
        action=f'[!CommandMeasure Script "DeleteVisibleTask({i + 1})"]',
        tooltip="Hapus task.",
        hidden=True,
    )
    shape(
        f"MeterTaskCekHit{i + 1}",
        "Rectangle 0,0,30,30,15 | Fill Color 0,0,0,1 | StrokeWidth 0",
        TX + 35, ry + 17,
        action=f'[!CommandMeasure Script "ToggleVisibleTask({i + 1})"]',
        tooltip="Tandai selesai atau buka lagi.",
        hidden=True,
    )
shape(
    "MeterTodayField",
    "Rectangle 0,0,340,38,12 | Fill Color 0,0,0,1 | StrokeWidth 0",
    TX + 24, TY + 604,
    action='[!CommandMeasure Script "AddTask()"]',
    tooltip="Klik untuk menambah task.",
)
string("MeterTodayInput", TX + 38, TY + 614, "Tambah task...",
       size=9.3, color=MUTED, width=280, clip=1,
       action='[!CommandMeasure Script "AddTask()"]',
       tooltip="Klik untuk menambah task.")
shape(
    "MeterTodayInputHit",
    "Rectangle 0,0,38,38,19 | Fill Color 0,0,0,1 | StrokeWidth 0",
    TX + 344, TY + 604,
    action='[!CommandMeasure Script "AddTask()"]',
    tooltip="Tambah task.",
)

# ------------------------------------------------------------------ focus timer
string("MeterFocusJudul", FX + 48, FY + 18, "Focus Timer",
       font=FREDOKA_SB, size=13, color=ROSE)
string("MeterFocusSub", FX + FW - 24, FY + 20, "25 menit",
       size=8.5, color=MUTED, align="RightTop")
string("MeterTimerStatus", FX + 131, FY + 70, "SESI FOKUS",
       font=FREDOKA_SB, size=8, color=ROSE, align="CenterTop")
string("MeterTimerJam", FX + 131, FY + 118, "25:00",
       font=FREDOKA_B, size=46, color=INK, align="CenterCenter")
shape(
    "MeterTimerBar",
    "Rectangle 0,0,1,8,4 | Fill Color 198,101,122,240 | StrokeWidth 0",
    FX + 26, FY + 174, hidden=True,
)
string("MeterTimerAktifTeks", FX + 349, FY + 70, "Fokus",
       font=FREDOKA_SB, size=9.5, color="255,240,238,255",
       align="CenterCenter")
string("MeterTimerRehatTeks", FX + 349, FY + 110, "Rehat",
       font=FREDOKA_SB, size=9.5, color=INK, align="CenterCenter")
string("MeterTimerPanjangTeks", FX + 349, FY + 150, "Panjang",
       font=FREDOKA_SB, size=9.5, color="74,52,112,255",
       align="CenterCenter")
shape(
    "MeterTimerAktif",
    "Rectangle 0,0,4,18,2 | Fill Color 255,240,238,230 | StrokeWidth 0",
    FX + 268, FY + 61,
)
for i, mode in enumerate(("fokus", "rehat", "panjang")):
    shape(
        f"MeterTimerModeHit{i + 1}",
        "Rectangle 0,0,174,32,8 | Fill Color 0,0,0,1 | StrokeWidth 0",
        FX + 262, FY + 54 + i * 40,
        action=f'[!CommandMeasure Script "SetTimerMode(\'{mode}\')"]',
        tooltip="Pilih mode timer.",
    )
string("MeterTimerNiat", FX + 274, FY + 198, "Niat: Menulis penawaran",
       size=8.2, color="120,94,88,255", width=140, clip=1,
       action='[!CommandMeasure Script "EditIntent()"]',
       tooltip="Klik untuk mengubah niat sesi.")
shape(
    "MeterTimerMulaiHit",
    "Rectangle 0,0,92,36,10 | Fill Color 0,0,0,1 | StrokeWidth 0",
    FX + 26, FY + 248,
    action='[!CommandMeasure Script "ToggleTimer()"]',
    tooltip="Mulai atau jeda timer.",
)
string("MeterTimerMulaiTeks", FX + 72, FY + 266, "Mulai",
       font=FREDOKA_SB, size=9.5, color="255,243,240,255",
       align="CenterCenter",
       action='[!CommandMeasure Script "ToggleTimer()"]',
       tooltip="Mulai atau jeda timer.")
shape(
    "MeterTimerResetHit",
    "Rectangle 0,0,92,36,10 | Fill Color 0,0,0,1 | StrokeWidth 0",
    FX + 126, FY + 248,
    action='[!CommandMeasure Script "ResetTimer()"]',
    tooltip="Atur ulang timer.",
)
string("MeterTimerResetTeks", FX + 172, FY + 266, "Reset",
       font=FREDOKA_SB, size=9.5, color="166,128,126,255",
       align="CenterCenter",
       action='[!CommandMeasure Script "ResetTimer()"]',
       tooltip="Atur ulang timer.")
string("MeterTimerSesi", FX + 26, FY + 294, "Fokus hari ini - 0 sesi",
       size=8.4, color=MUTED)
string("MeterTimerKutipan", FX + 26, FY + 312, "satu langkah kecil dulu",
       font=PARISIENNE, size=14, color=ROSE)

# ------------------------------------------------------------------ calendar
string("MeterKalBulan", KX + KW / 2, KY + 14, "Memuat...",
       font=FREDOKA_SB, size=13.5, color=BLUE, align="CenterTop")
shape(
    "MeterKalNavHit1",
    "Rectangle 0,0,34,32,8 | Fill Color 0,0,0,1 | StrokeWidth 0",
    KX + 12, KY + 12,
    action='[!CommandMeasure Script "PrevMonth()"]',
    tooltip="Bulan sebelumnya.",
)
shape(
    "MeterKalNavHit2",
    "Rectangle 0,0,34,32,8 | Fill Color 0,0,0,1 | StrokeWidth 0",
    KX + KW - 46, KY + 12,
    action='[!CommandMeasure Script "NextMonth()"]',
    tooltip="Bulan berikutnya.",
)
HARI_PENDEK = ["Sen", "Sel", "Rab", "Kam", "Jum", "Sab", "Min"]
for i, label in enumerate(HARI_PENDEK):
    cx = CAL_LEFT + CAL_CW * (i + 0.5)
    string(f"MeterKalNama{i + 1}", cx, KY + 54, label,
           font=FREDOKA_SB, size=8.3, color=MUTED, align="CenterCenter")
shape(
    "MeterKalPilih",
    "Rectangle 0,0,38,30,10 | Fill Color 226,240,251,240 | "
    "StrokeWidth 1 | Stroke Color 58,105,153,255",
    0, 0, hidden=True,
)
shape(
    "MeterKalHariIni",
    "Rectangle 0,0,38,30,10 | Fill Color 0,0,0,0 | "
    "StrokeWidth 1.2 | Stroke Color 198,101,122,255",
    0, 0, hidden=True,
)
for i in range(1, 43):
    cx, cy = kal_cx(i), kal_cy(i)
    shape(
        f"MeterKalHit{i}",
        "Rectangle 0,0,50,40,10 | Fill Color 0,0,0,1 | StrokeWidth 0",
        cx - 25, cy - 20,
        action=f'[!CommandMeasure Script "SelectCell({i})"]',
        tooltip="Pilih tanggal.",
    )
    string(f"MeterKalHari{i}", cx, cy, "",
           size=10.2, color=INK, align="CenterCenter")
    shape(
        f"MeterKalTitik{i}",
        "Ellipse 2,2,2 | Fill Color 198,101,122,255 | StrokeWidth 0",
        cx - 2, cy + 11, hidden=True,
    )
string("MeterKalTerpilih", KX + 24, KY + 372, "Memuat...",
       font=FREDOKA_SB, size=10.5, color=BLUE, width=300, clip=1,
       action='[!CommandMeasure Script "GoToday()"]',
       tooltip="Klik untuk kembali ke hari ini.")
string("MeterKalJumlah", KX + 24, KY + 392, "",
       size=8.5, color=MUTED, width=300, clip=1)
string("MeterKalPetunjuk", KX + 24, KY + 408,
       "Klik tanggal untuk membuka agenda.",
       size=8, color=MUTED, width=320, clip=1)
shape(
    "MeterKalHariIniBtn",
    "Rectangle 0,0,88,26,13 | Fill Color 255,253,248,240 | "
    "StrokeWidth 1 | Stroke Color 198,101,122,255",
    KX + KW - 112, KY + 368,
    action='[!CommandMeasure Script "GoToday()"]',
    tooltip="Kembali ke hari ini.",
)
string("MeterKalHariIniTeks", KX + KW - 68, KY + 381, "Hari ini",
       font=FREDOKA_SB, size=8.5, color=ROSE, align="CenterCenter",
       action='[!CommandMeasure Script "GoToday()"]',
       tooltip="Kembali ke hari ini.")

# ------------------------------------------------------------------ agenda
string("MeterAgendaJudul", AX + 52, AY + 18, "Agenda",
       font=FREDOKA_SB, size=13, color=BLUE)
string("MeterAgendaTanggal", AX + AW - 24, AY + 20, "",
       size=8.5, color=MUTED, align="RightTop")
shape(
    "MeterAgendaField",
    "Rectangle 0,0,344,32,10 | Fill Color 0,0,0,1 | StrokeWidth 0",
    AX + 22, AY + 44,
    action='[!CommandMeasure Script "AddAgenda()"]',
    tooltip="Klik untuk menambah agenda pada tanggal terpilih.",
)
string("MeterAgendaInput", AX + 58, AY + 52, "Tambah agenda...",
       size=9.3, color=MUTED, width=268, clip=1,
       action='[!CommandMeasure Script "AddAgenda()"]',
       tooltip="Klik untuk menambah agenda pada tanggal terpilih.")
shape(
    "MeterAgendaInputHit",
    "Rectangle 0,0,34,34,17 | Fill Color 0,0,0,1 | StrokeWidth 0",
    AX + 371, AY + 42,
    action='[!CommandMeasure Script "AddAgenda()"]',
    tooltip="Tambah agenda.",
)
for i in range(2):
    ry = AY + 86 + i * 48
    shape(
        f"MeterAgendaSlotHit{i + 1}",
        f"Rectangle 0,0,{AW - 44},42,9 | Fill Color 0,0,0,1 | StrokeWidth 0",
        AX + 22, ry,
        action='[!CommandMeasure Script "AddAgenda()"]',
        tooltip="Tambah agenda pada tanggal terpilih.",
        hidden=True,
    )
    shape(
        f"MeterAgendaJamBg{i + 1}",
        "Rectangle 0,0,50,24,7 | Fill Color 255,253,248,240 | "
        "StrokeWidth 1 | Stroke Color 58,105,153,255",
        AX + 28, ry + 9, hidden=True,
    )
    string(
        f"MeterAgendaJam{i + 1}", AX + 53, ry + 21, "",
        font=FREDOKA_SB, size=7.8, color=BLUE, align="CenterCenter",
        hidden=True,
    )
    string(
        f"MeterAgendaTeks{i + 1}", AX + 88, ry + 21, "",
        size=9.4, color=INK, align="LeftCenter", width=AW - 136,
        height=24, clip=1,
        action=f'[!CommandMeasure Script "EditAgendaSlot({i + 1})"]',
        rclick=f'[!CommandMeasure Script "DeleteAgendaSlot({i + 1})"]',
        tooltip="Klik untuk ubah. Klik kanan untuk hapus.",
        hidden=True,
    )
    string(
        f"MeterAgendaHapus{i + 1}", AX + AW - 34, ry + 21, "x",
        font=FREDOKA_SB, size=10, color="156,180,202,255",
        align="CenterCenter",
        action=f'[!CommandMeasure Script "DeleteAgendaSlot({i + 1})"]',
        tooltip="Hapus agenda.",
        hidden=True,
    )
string("MeterAgendaKosong", AX + AW / 2, AY + 118,
       "Tidak ada agenda di tanggal ini.",
       size=9.5, color=MUTED, align="CenterCenter", width=AW - 60,
       hidden=True)
string("MeterAgendaLagi", AX + 24, AY + 182, "",
       size=7.8, color=MUTED, width=300, clip=1, hidden=True)

# ------------------------------------------------------------------ pengeluaran
string("MeterExpenseJudul", BX + 48, BY + 18, "Pengeluaran Hari Ini",
       font=FREDOKA_SB, size=12.4, color=TEAL)
shape(
    "MeterExpenseTambahHit",
    "Rectangle 0,0,80,24,12 | Fill Color 0,0,0,1 | StrokeWidth 0",
    BX + BW - 104, BY + 12,
    action='[!CommandMeasure Script "AddExpense()"]',
    tooltip="Tambah pengeluaran. Tanggal, keterangan, lalu jumlah.",
)
string("MeterExpenseTambah", BX + BW - 64, BY + 24, "Tambah",
       font=FREDOKA_SB, size=8.4, color="255,253,248,255",
       align="CenterCenter",
       action='[!CommandMeasure Script "AddExpense()"]',
       tooltip="Tambah pengeluaran. Tanggal, keterangan, lalu jumlah.")
string("MeterExpenseHeader1", BX + 28, BY + 48, "Tanggal",
       font=FREDOKA_SB, size=7.8, color=MUTED)
string("MeterExpenseHeader2", BX + 104, BY + 48, "Keterangan",
       font=FREDOKA_SB, size=7.8, color=MUTED)
string("MeterExpenseHeader3", BX + BW - 52, BY + 48, "Jumlah",
       font=FREDOKA_SB, size=7.8, color=MUTED, align="RightTop")
for i in range(3):
    ry = BY + 68 + i * 38
    string(
        f"MeterExpenseTanggal{i + 1}", BX + 28, ry + 16, "",
        font=FREDOKA_SB, size=8.2, color=INK_SOFT, align="LeftCenter",
        width=70, clip=1,
        action=f'[!CommandMeasure Script "EditExpense({i + 1})"]',
        tooltip="Klik untuk ubah.",
        hidden=True,
    )
    string(
        f"MeterExpenseTeks{i + 1}", BX + 104, ry + 16, "",
        font=FREDOKA_SB, size=9.0, color=INK, align="LeftCenter",
        width=190, clip=1,
        action=f'[!CommandMeasure Script "EditExpense({i + 1})"]',
        tooltip="Klik untuk ubah.",
        hidden=True,
    )
    string(
        f"MeterExpenseJumlah{i + 1}", BX + BW - 52, ry + 16, "",
        font=FREDOKA_SB, size=9.0, color=TEAL, align="RightCenter",
        width=100, clip=1,
        action=f'[!CommandMeasure Script "EditExpense({i + 1})"]',
        tooltip="Klik untuk ubah.",
        hidden=True,
    )
    string(
        f"MeterExpenseHapus{i + 1}", BX + BW - 28, ry + 16, "x",
        font=FREDOKA_SB, size=9.5, color="150,196,190,255",
        align="CenterCenter",
        action=f'[!CommandMeasure Script "DeleteExpense({i + 1})"]',
        tooltip="Hapus pengeluaran.",
        hidden=True,
    )
string("MeterExpenseKosong", BX + BW / 2, BY + 112,
       "Belum ada pengeluaran.", size=9.5, color=MUTED,
       align="CenterCenter", width=BW - 60, hidden=True)
string("MeterExpenseTotalLabel", BX + 26, BY + 212, "Total hari ini",
       font=FREDOKA_SB, size=8.4, color=TEAL)
string("MeterExpenseTotal", BX + BW - 24, BY + 212, "Rp. 0",
       font=FREDOKA_B, size=10.5, color=TEAL, align="RightTop")
shape(
    "MeterExpensePrevHit",
    "Rectangle 0,0,22,28,8 | Fill Color 0,0,0,1 | StrokeWidth 0",
    BX + 146, BY + 198,
    action='[!CommandMeasure Script "PrevExpensePage()"]',
    tooltip="Halaman pengeluaran sebelumnya.",
    hidden=True,
)
string("MeterExpensePrev", BX + 157, BY + 212, "<",
       font=FREDOKA_SB, size=10, color=TEAL, align="CenterCenter",
       action='[!CommandMeasure Script "PrevExpensePage()"]',
       tooltip="Halaman pengeluaran sebelumnya.", hidden=True)
string("MeterExpensePage", BX + 186, BY + 212, "1/1",
       font=FREDOKA_SB, size=8.2, color=MUTED, align="CenterCenter",
       hidden=True)
shape(
    "MeterExpenseNextHit",
    "Rectangle 0,0,22,28,8 | Fill Color 0,0,0,1 | StrokeWidth 0",
    BX + 204, BY + 198,
    action='[!CommandMeasure Script "NextExpensePage()"]',
    tooltip="Halaman pengeluaran berikutnya.",
    hidden=True,
)
string("MeterExpenseNext", BX + 215, BY + 212, ">",
       font=FREDOKA_SB, size=10, color=TEAL, align="CenterCenter",
       action='[!CommandMeasure Script "NextExpensePage()"]',
       tooltip="Halaman pengeluaran berikutnya.", hidden=True)

# ------------------------------------------------------------------ weekly
string("MeterWeeklyJudul", WX + 48, WY + 18, "Jadwal Mingguan",
       font=FREDOKA_SB, size=13, color="201,138,75,255")
string("MeterWeeklyRentang", WX + 196, WY + 20, "Memuat...",
       size=8.5, color=MUTED, width=300, clip=1,
       action='[!CommandMeasure Script "WeekToday()"]',
       tooltip="Klik untuk kembali ke minggu ini.")
shape(
    "MeterWeeklyNavHit1",
    "Rectangle 0,0,26,28,8 | Fill Color 0,0,0,1 | StrokeWidth 0",
    WX + WW - 58, WY + 12,
    action='[!CommandMeasure Script "PrevWeek()"]',
    tooltip="Minggu sebelumnya.",
)
shape(
    "MeterWeeklyNavHit2",
    "Rectangle 0,0,26,28,8 | Fill Color 0,0,0,1 | StrokeWidth 0",
    WX + WW - 34, WY + 12,
    action='[!CommandMeasure Script "NextWeek()"]',
    tooltip="Minggu berikutnya.",
)
CATS = ["Kerja", "Pribadi", "Belajar", "Lain"]
CATCOLORS = [
    "92,69,130,255", "187,123,48,255", "187,91,62,255", "45,124,111,255",
]
for i, label in enumerate(CATS):
    string(
        f"MeterWeeklyChip{i + 1}", WX + 514 + i * 78, WY + 25, label,
        font=FREDOKA_SB, size=8.2, color=CATCOLORS[i],
        align="CenterCenter",
        action=f'[!CommandMeasure Script "ToggleCategory({i + 1})"]',
        tooltip="Klik untuk menyembunyikan atau menampilkan kategori.",
    )
shape(
    "MeterWeeklyHariIni",
    "Rectangle 0,0,123,154,10 | Fill Color 252,230,237,80 | StrokeWidth 0",
    0, 0, hidden=True,
)
for d in range(1, 8):
    cx = WX + 20 + 127.0 * (d - 0.5)
    string(
        f"MeterWeeklyHari{d}", cx, WY + 47, "",
        font=FREDOKA_SB, size=8.2, color=INK_SOFT, align="CenterTop",
    )
    for s in range(1, 4):
        string(
            f"MeterWeeklyEv{d}_{s}", cx, WY + 72 + (s - 1) * 26, "",
            size=7.5, color=INK, align="CenterTop", width=119, height=22,
            clip=1,
            action=f'[!CommandMeasure Script "EditWeekly({d},{s})"]',
            rclick=f'[!CommandMeasure Script "DeleteWeekly({d},{s})"]',
            tooltip="Klik untuk ubah. Klik kanan untuk hapus.",
            hidden=True,
        )
    string(
        f"MeterWeeklyLagi{d}", cx, WY + 148, "", size=7.2, color=MUTED,
        align="CenterTop", hidden=True,
    )
    shape(
        f"MeterWeeklyTambah{d}",
        "Rectangle 0,0,26,26,13 | Fill Color 0,0,0,1 | StrokeWidth 0",
        cx - 13, WY + 195,
        action=f'[!CommandMeasure Script "AddAgendaFor({d})"]',
        tooltip="Tambah agenda di hari ini.",
    )

# ------------------------------------------------------------------ notes
string("MeterNotesJudul", NX + 48, NY + 18, "Notes",
       font=FREDOKA_SB, size=13, color=PURPLE)
string("MeterNotesJumlah", NX + 283, NY + 26, "0 catatan",
       font=FREDOKA_SB, size=8.2, color="255,253,248,255",
       align="CenterCenter")
string("MeterNotesHalaman", NX + 374, NY + 26, "1/1",
       font=FREDOKA_B, size=8.6, color=PURPLE, align="CenterCenter",
       action='[!CommandMeasure Script "NextNotePage()"]',
       tooltip="Halaman catatan berikutnya.")
shape(
    "MeterNotesField",
    "Rectangle 0,0,340,32,10 | Fill Color 0,0,0,1 | StrokeWidth 0",
    NX + 22, NY + 50,
    action='[!CommandMeasure Script "AddNote()"]',
    tooltip="Klik untuk menulis catatan baru.",
)
string("MeterNotesInput", NX + 38, NY + 62, "Tulis catatan...",
       size=9.3, color=MUTED, width=280, clip=1,
       action='[!CommandMeasure Script "AddNote()"]',
       tooltip="Klik untuk menulis catatan baru.")
shape(
    "MeterNotesInputHit",
    "Rectangle 0,0,38,38,19 | Fill Color 0,0,0,1 | StrokeWidth 0",
    NX + 344, NY + 50,
    action='[!CommandMeasure Script "AddNote()"]',
    tooltip="Tambah catatan.",
)
for i in range(2):
    ry = NY + 90 + i * 58
    shape(
        f"MeterNotesDot{i + 1}",
        "Ellipse 4,4,4 | Fill Color 198,101,122,255 | StrokeWidth 0",
        NX + 30, ry + 23, hidden=True,
    )
    string(
        f"MeterNotesTeks{i + 1}", NX + 46, ry + 27, "",
        size=9.0, color=INK, width=396, height=42, clip=2,
        align="LeftCenter",
        action=f'[!CommandMeasure Script "EditNoteSlot({i + 1})"]',
        rclick=f'[!CommandMeasure Script "DeleteNoteSlot({i + 1})"]',
        tooltip="Klik untuk ubah. Klik kanan untuk hapus.",
        hidden=True,
    )
string("MeterNotesKosong", NX + NW / 2, NY + 112,
       "Belum ada catatan. Mulai dari hal kecil.",
       size=9.5, color=MUTED, align="CenterCenter", width=NW - 60,
       hidden=True)

# ------------------------------------------------------------------ dock
DOCK_LABELS = [
    "Arsip", "Unduhan", "Invoice", "PO", "Admin",
    "Penawaran", "Spesifikasi", "This PC", "Sampah",
]
DOCK_IMAGES = [
    "icon_arsip.png", "icon_unduhan.png", "icon_invoice.png",
    "icon_po.png", "icon_admin.png", "icon_penawaran.png",
    "icon_spesifikasi.png", "icon_thispc.png", "icon_recycle.png",
]
for i, (center, label, icon) in enumerate(
    zip(DOCK_CENTERS, DOCK_LABELS, DOCK_IMAGES)
):
    image(f"MeterDockIkon{i + 1}", f"#@#Images\\{icon}",
          center - DOCK_ICON / 2, DOCK_Y, DOCK_ICON, DOCK_ICON)
    string(f"MeterDockLabel{i + 1}", center, DOCK_LABEL_Y, label,
           font=SILKSCREEN, size=7.2, color=INK_SOFT,
           align="CenterTop", width=92, clip=1)
# Sama seperti Quick Links: area klik diletakkan paling atas agar klik kanan
# pada ikon atau label tetap membuka menu pilihan target.
for i, center in enumerate(DOCK_CENTERS):
    shape(
        f"MeterDockHit{i + 1}",
        "Rectangle 0,0,76,60,14 | Fill Color 0,0,0,1 | StrokeWidth 0",
        center - 38, 988,
        action=f'[!CommandMeasure Script "OpenApp({i + 1})"]',
        rclick=f'[!CommandMeasure Script "ContextApp({i + 1})"]',
        tooltip="Klik untuk membuka. Klik kanan untuk memilih aplikasi, folder, atau target manual.",
    )

# ------------------------------------------------------------------ update badge
shape(
    "MeterPembaruanBayang",
    "Rectangle 0,0,248,30,15 | Fill Color 112,78,68,40 | StrokeWidth 0",
    40, 994, hidden=True, group="PembaruanBadge",
)
shape(
    "MeterPembaruanBg",
    "Rectangle 0,0,248,30,15 | Fill Color 255,250,240,248 | "
    "StrokeWidth 1.2 | Stroke Color 241,200,214,255",
    38, 991, hidden=True, group="PembaruanBadge",
)
shape(
    "MeterPembaruanTitik",
    "Ellipse 5,5,5 | Fill Color 198,101,122,255 | StrokeWidth 0",
    52, 1003, hidden=True, group="PembaruanBadge",
)
string(
    "MeterPembaruanTeks", 72, 1006, "Pembaruan",
    font=FREDOKA_SB, size=9, color=INK, align="LeftCenter",
    action='[!CommandMeasure ScriptPembaruan "Buka()"]',
    tooltip="Lihat pembaruan yang tersedia.",
    hidden=True, group="PembaruanBadge",
)
shape(
    "MeterPembaruanHit",
    "Rectangle 0,0,248,30,15 | Fill Color 0,0,0,1 | StrokeWidth 0",
    38, 991,
    action='[!CommandMeasure ScriptPembaruan "Buka()"]',
    tooltip="Lihat pembaruan yang tersedia.",
    hidden=True, group="PembaruanBadge",
)
string("MeterVersi", 40, 1030, "Pastel Board 1.0 - BoardLand",
       size=7.5, color=MUTED)

# ------------------------------------------------------------------ toast
shape(
    "MeterToastBg",
    "Rectangle 0,0,620,34,17 | Fill Color 255,250,240,248 | "
    "StrokeWidth 1.2 | Stroke Color 229,205,180,255",
    650, 8, hidden=True, group="Toast",
)
string("MeterToastTeks", 960, 25, "", font=FREDOKA_SB, size=9.2,
       color=INK, align="CenterCenter", width=580, clip=1,
       hidden=True, group="Toast")

# ------------------------------------------------------------------ input
shape(
    "MeterInputFrame",
    "Rectangle 0,0,10,10,8 | Fill Color 255,253,248,255 | "
    "StrokeWidth 1.6 | Stroke Color 198,101,122,255",
    -100, -100, hidden=True,
)

text = "\n".join(PARTS).rstrip() + "\n"
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_bytes(b"\xff\xfe" + text.encode("utf-16-le"))
print(f"PastelBoard.ini: {OUT} ({OUT.stat().st_size} byte, {len(PARTS)} baris)")
