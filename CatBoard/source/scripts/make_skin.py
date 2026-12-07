"""Membuat CatBoard.ini dari geometri layout.py.

Kanvas 1920x1050. Wallpaper berisi kartu, rak kayu, kucing, tanaman, buku,
dan tombol; skrip ini menambahkan teks serta meter interaktif di atasnya.
Semua INI ditulis UTF-16LE agar teks Indonesia tampil benar di Rainmeter.

Jalankan dari akar repo:
    py CatBoard/source/scripts/make_skin.py
"""

from __future__ import annotations

import json
from pathlib import Path

from layout import (
    BADGE, CARDS, CATEGORY_STYLE, CLOCK, DESK_Y, SIGN,
    TARGET_ADD_Y, TARGET_BAR_Y, TARGET_CHIP_Y, TARGET_HINT_Y,
    TARGET_NAME_Y, TARGET_PROGRESS_Y, TARGET_STEP_COUNT, TARGET_STEP_H,
    TARGET_STEP_TOP, TODO_ADD_Y, TODO_FOOT_Y, TODO_ROW_H, TODO_TOP,
    POMO_BAR_Y, POMO_BUTTON_H, POMO_BUTTON_Y, POMO_HINT_Y, POMO_PANEL_Y,
    POMO_SESSION_Y, POMO_TAB_H, POMO_TAB_Y, CAL_CW, CAL_EVENT_GAP,
    CAL_EVENT_H, CAL_EVENT_TOP, CAL_LEFT, CAL_ROW_H, CAL_TOP, cal_cx,
    cal_cy,
)

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "skin" / "CatBoard.ini"
VERSION = next(
    skin["version"]
    for skin in json.loads(
        (ROOT.parent / "versions.json").read_text(encoding="utf-8")
    )["skins"]
    if skin["id"] == "catboard"
)

FREDOKA = "Fredoka"
FREDOKA_SB = "Fredoka SemiBold"
FREDOKA_B = "Fredoka Bold"
CHEWY = "Chewy"

INK = "75,51,40,255"
INK_SOFT = "112,84,66,255"
MUTED = "154,126,104,255"
BROWN = "107,74,54,255"
BROWN_DARK = "84,56,41,255"
ORANGE = "232,163,61,255"
ORANGE_DARK = "201,128,39,255"
PINK = "232,154,139,255"
GREEN = "126,158,106,255"
BLUE = "126,157,184,255"
PURPLE = "167,139,192,255"
RED = "217,119,107,255"
PAPER = "255,250,241,255"
CREAM = "255,249,238,255"
CREAM_SOFT = "255,244,224,255"
MUTED_DESK = "255,240,215,190"

CAT_FILL = ["246,217,140,255", "243,201,185,255", "207,228,196,255",
            "220,207,238,255"]
CAT_EDGE = ["217,174,77,255", "216,154,132,255", "159,190,141,255",
            "179,157,206,255"]
CAT_TEXT = ["140,100,35,255", "154,85,64,255", "88,116,66,255",
            "108,84,136,255"]

HARI_PENDEK = ["Sen", "Sel", "Rab", "Kam", "Jum", "Sab", "Min"]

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
    solid: str | None = None,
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
    if solid:
        opt("SolidColor", solid)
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


KX, KY, KW, KH = CARDS["calendar"]
TX, TY, TW, TH = CARDS["todo"]
QX, QY, QW, QH = CARDS["quote"]
GX, GY, GW, GH = CARDS["target"]
PX, PY, PW, PH = CARDS["pomodoro"]
CX, CY, CW, CH = CARDS["cat"]
BX, BY, BW, BH = CLOCK
SX, SY, SW, SH = SIGN

UNEDIT = "Klik kanan untuk mengubah tulisan."

# ------------------------------------------------------------------ header
a("; Cat Board - papan hangat dengan kucing, target, dan kalender.")
a("; Semua koordinat memakai kanvas 1920x1050. Berkas INI ditulis")
a("; UTF-16LE. Jangan mengubah encoding tanpa menguji Rainmeter.")
a("; Dibuat oleh CatBoard/source/scripts/make_skin.py.")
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
opt("ContextTitle6", "Ubah label acara sepanjang hari")
opt("ContextAction6", '[!CommandMeasure Script "EditCopy(\'calendarAllDay\')"]')
opt("ContextTitle7", "Muat ulang papan")
opt("ContextAction7", "[!Refresh]")

section("Metadata")
opt("Name", "Cat Board")
opt("Author", "Latief Ahmad")
opt("Version", VERSION)
opt("License", "CC BY-NC 4.0")
opt(
    "Information",
    "Papan hangat 1920x1050 dengan rak kucing, jam, target harian, kalender "
    "iCal/ICS, to-do, kutipan, Pomodoro, dan pesan penyemangat.",
)

section("Variables")
a("; ---- VARIABEL PEMBARUAN ----")
opt("PembaruanId", "catboard")
opt("PembaruanName", "Cat Board")
opt("PembaruanVersion", VERSION)
opt(
    "PembaruanManifest",
    "https://latiefahmad.github.io/boardland/updates/catboard.txt",
)
opt("PembaruanAccent", "232,163,61")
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
opt("BorderColor", ORANGE)
opt("AntiAlias", 1)
opt("FocusDismiss", 1)
opt("InputLimit", 220)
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

section("Script")
a("Measure=Script")
a("ScriptFile=#@#Lua\\catboard.lua")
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

# ------------------------------------------------------------------ clock
string("MeterJam", BX + BW / 2, BY + 8, "17  39",
       font=FREDOKA_B, size=76, color=CREAM_SOFT, align="CenterTop",
       width=BW - 30, height=94,
       rclick='[!CommandMeasure Script "EditGreeting()"]',
       tooltip="Jam mengikuti waktu komputer. Klik kanan untuk mengubah sapaan.")
string("MeterJamTitik", BX + BW / 2, BY + 8, ":",
       font=FREDOKA_B, size=76, color=CREAM_SOFT, align="CenterTop",
       height=94,
       rclick='[!CommandMeasure Script "EditGreeting()"]',
       tooltip="Jam mengikuti waktu komputer. Klik kanan untuk mengubah sapaan.")
string("MeterTanggal", BX + BW / 2, BY + 112, "Sabtu, 05 Desember 2026",
       font=FREDOKA_SB, size=14, color="242,215,180,255",
       align="CenterTop", width=BW - 30)
string("MeterSalam", BX + BW / 2, BY + 136, "Selamat sore!",
       font=FREDOKA, size=10.2, color="231,199,164,255",
       align="CenterTop", width=BW - 30,
       rclick='[!CommandMeasure Script "EditGreeting()"]',
       tooltip=UNEDIT)

# ------------------------------------------------------------------ target sign
string("MeterSignJudul", SX + SW / 2, SY + 9, "Progres Target Hari Ini",
       font=FREDOKA_B, size=11, color="250,232,203,255",
       align="CenterTop", width=SW - 24, clip=1,
       rclick='[!CommandMeasure Script "EditCopy(\'signTitle\')"]',
       tooltip=UNEDIT)
string("MeterSignJumlah", SX + 162, SY + 52, "0/0",
       font=FREDOKA_B, size=22, color=CREAM_SOFT, align="CenterTop",
       width=116, clip=1)
string("MeterSignPersen", SX + 162, SY + 82, "0%",
       font=FREDOKA_SB, size=8.2, color="244,214,176,255",
       align="CenterTop", width=100)
shape(
    "MeterSignBar",
    "Rectangle 0,0,1,8,4 | Fill Color 232,163,61,255 | StrokeWidth 0",
    SX + 24, SY + 114, hidden=True,
)
string("MeterSignFooter", SX + SW / 2, SY + 126, "Sedikit lagi, kamu bisa!",
       font=FREDOKA, size=7.2, color="244,214,176,255",
       align="CenterTop", width=SW - 30, clip=2,
       rclick='[!CommandMeasure Script "EditCopy(\'signDone\')"]',
       tooltip=UNEDIT)

# ------------------------------------------------------------------ badge
string("MeterBadgeTeks", BADGE[0] + BADGE[2] / 2, BADGE[1] + 9, "0%",
       font=FREDOKA_SB, size=9.4, color=BROWN, align="CenterTop",
       width=BADGE[2] - 26)

# ------------------------------------------------------------------ calendar
string("MeterKalJudul", KX + 52, KY + 12, "Kalender",
       font=FREDOKA_SB, size=13.5, color=BROWN, width=150, clip=1,
       rclick='[!CommandMeasure Script "EditCopy(\'calendarTitle\')"]',
       tooltip=UNEDIT)
string("MeterKalBulan", KX + 340, KY + 13, "Desember 2026",
       font=FREDOKA_SB, size=13.2, color=ORANGE_DARK, align="CenterTop",
       width=130, clip=1)
shape(
    "MeterKalPrevHit",
    "Rectangle 0,0,30,32,10 | Fill Color 0,0,0,1 | StrokeWidth 0",
    KX + 232, KY + 12,
    action='[!CommandMeasure Script "PrevMonth()"]',
    tooltip="Bulan sebelumnya.",
)
shape(
    "MeterKalNextHit",
    "Rectangle 0,0,30,32,10 | Fill Color 0,0,0,1 | StrokeWidth 0",
    KX + 414, KY + 12,
    action='[!CommandMeasure Script "NextMonth()"]',
    tooltip="Bulan berikutnya.",
)
shape(
    "MeterKalGearHit",
    "Rectangle 0,0,30,30,10 | Fill Color 0,0,0,1 | StrokeWidth 0",
    KX + 443, KY + 15,
    action='[!CommandMeasure Script "KalenderSumber()"]',
    tooltip="Atur sumber iCal/ICS, lalu sinkronkan kalender.",
)
for i, label in enumerate(HARI_PENDEK):
    cx = CAL_LEFT + CAL_CW * (i + 0.5)
    string(f"MeterKalNama{i + 1}", cx, KY + 62, label,
           font=FREDOKA_SB, size=8.2, color=MUTED, align="CenterTop",
           rclick='[!CommandMeasure Script "EditCopy(\'weekdays\')"]',
           tooltip="Klik kanan untuk mengubah nama hari (pisahkan dengan |).")
shape(
    "MeterKalPilih",
    "Rectangle 0,0,42,28,9 | Fill Color 246,217,140,190 | "
    "StrokeWidth 1.4 | Stroke Color 217,174,77,255",
    0, 0, hidden=True,
)
shape(
    "MeterKalHariIni",
    "Rectangle 0,0,42,28,9 | Fill Color 0,0,0,0 | "
    "StrokeWidth 1.5 | Stroke Color 232,163,61,255",
    0, 0, hidden=True,
)
for i in range(1, 43):
    cx, cy = cal_cx(i), cal_cy(i)
    shape(
        f"MeterKalHit{i}",
        "Rectangle 0,0,54,30,9 | Fill Color 0,0,0,1 | StrokeWidth 0",
        cx - 27, cy - 15,
        action=f'[!CommandMeasure Script "SelectCell({i})"]',
        tooltip="Pilih tanggal.",
    )
    string(f"MeterKalHari{i}", cx, cy, "",
           size=10.3, color=INK, align="CenterCenter",
           action=f'[!CommandMeasure Script "SelectCell({i})"]',
           tooltip="Pilih tanggal.")
    shape(
        f"MeterKalTitik{i}",
        "Ellipse 2.2,2.2,2.2 | Fill Color 232,163,61,255 | StrokeWidth 0",
        cx - 2.2, cy + 10, hidden=True,
    )
string("MeterKalKosong", KX + KW / 2, KY + 298,
       "Belum ada acara. Klik + untuk menambah.",
       size=9.0, color=MUTED, align="CenterTop", width=KW - 110,
       height=40, clip=2, hidden=True,
       rclick='[!CommandMeasure Script "EditCopy(\'calendarEmpty\')"]',
       tooltip=UNEDIT)
for i in range(3):
    ry = (KY + CAL_EVENT_TOP + i * (CAL_EVENT_H + CAL_EVENT_GAP) +
          CAL_EVENT_H / 2)
    shape(
        f"MeterKalAcaraHit{i + 1}",
        f"Rectangle 0,0,{KW - 64},24,8 | Fill Color 0,0,0,1 | StrokeWidth 0",
        KX + 20, ry - 12,
        action=f'[!CommandMeasure Script "KlikAcara({i + 1})"]',
        rclick=f'[!CommandMeasure Script "HapusAcara({i + 1})"]',
        tooltip="Klik untuk mengubah acara manual. Klik kanan untuk menghapus.",
        hidden=True,
    )
    shape(
        f"MeterKalTitikAcara{i + 1}",
        "Ellipse 3.4,3.4,3.4 | Fill Color 232,163,61,255 | StrokeWidth 0",
        KX + 30, ry - 3.4, hidden=True,
    )
    string(
        f"MeterKalAcara{i + 1}", KX + 40, ry, "",
        font=FREDOKA_SB, size=8.2, color=ORANGE_DARK,
        align="LeftCenter", width=48, clip=1, hidden=True,
        action=f'[!CommandMeasure Script "KlikAcara({i + 1})"]',
        rclick=f'[!CommandMeasure Script "HapusAcara({i + 1})"]',
        tooltip="Klik untuk mengubah acara manual. Klik kanan untuk menghapus.",
    )
    string(
        f"MeterKalTeks{i + 1}", KX + 92, ry, "",
        size=9.3, color=INK, align="LeftCenter", width=KW - 172,
        height=24, clip=1,
        action=f'[!CommandMeasure Script "KlikAcara({i + 1})"]',
        rclick=f'[!CommandMeasure Script "HapusAcara({i + 1})"]',
        tooltip="Klik untuk mengubah acara manual. Klik kanan untuk menghapus.",
        hidden=True,
    )
shape(
    "MeterKalTambahHit",
    "Rectangle 0,0,30,30,15 | Fill Color 0,0,0,1 | StrokeWidth 0",
    KX + KW - 45, KY + 273,
    action='[!CommandMeasure Script "TambahAcara()"]',
    tooltip="Tambah acara pada tanggal terpilih.",
)

# ------------------------------------------------------------------ to-do
string("MeterTodoJudul", TX + 52, TY + 12, "To-Do List",
       font=FREDOKA_SB, size=13.5, color=BROWN, width=160, clip=1,
       rclick='[!CommandMeasure Script "EditCopy(\'todoTitle\')"]',
       tooltip=UNEDIT)
string("MeterTodoTanggal", TX + TW - 54, TY + 14, "Hari Ini - 5 Des",
       size=8.6, color=MUTED, align="RightTop", width=170, clip=1,
       rclick='[!CommandMeasure Script "EditCopy(\'todoDate\')"]',
       tooltip=UNEDIT)
shape(
    "MeterTodoTambahHit",
    "Rectangle 0,0,32,32,16 | Fill Color 0,0,0,1 | StrokeWidth 0",
    TX + TW - 44, TY + 12,
    action='[!CommandMeasure Script "AddTask()"]',
    tooltip="Tambah tugas baru.",
)
for i in range(5):
    ry = TY + TODO_TOP + i * TODO_ROW_H
    shape(
        f"MeterTodoBaris{i + 1}",
        f"Rectangle 0,0,{TW - 44},34,10 | Fill Color 255,250,241,170 | "
        "StrokeWidth 1 | Stroke Color 232,209,180,255",
        TX + 22, ry, hidden=True,
    )
    shape(
        f"MeterTodoKotak{i + 1}",
        "Rectangle 0,0,24,24,7 | Fill Color 255,251,243,255 | "
        "StrokeWidth 1.5 | Stroke Color 205,164,116,255",
        TX + 30, ry + 5, hidden=True,
    )
    string(
        f"MeterTodoCek{i + 1}", TX + 42, ry + 17, "",
        font=FREDOKA_B, size=11, color=GREEN, align="CenterCenter",
        hidden=True,
    )
    string(
        f"MeterTodoTeks{i + 1}", TX + 64, ry + 17, "",
        size=10.3, color=INK, align="LeftCenter", width=TW - 148,
        clip=1,
        action=f'[!CommandMeasure Script "EditVisibleTask({i + 1})"]',
        rclick=f'[!CommandMeasure Script "ToggleVisibleTask({i + 1})"]',
        tooltip="Klik untuk ubah. Klik kanan untuk selesai atau buka lagi.",
        hidden=True,
    )
    string(
        f"MeterTodoHapus{i + 1}", TX + TW - 36, ry + 17, "×",
        font=FREDOKA_SB, size=12, color="196,164,140,255",
        align="CenterCenter",
        action=f'[!CommandMeasure Script "DeleteVisibleTask({i + 1})"]',
        tooltip="Hapus tugas.",
        hidden=True,
    )
    shape(
        f"MeterTodoCekHit{i + 1}",
        "Rectangle 0,0,30,30,15 | Fill Color 0,0,0,1 | StrokeWidth 0",
        TX + 25, ry + 2,
        action=f'[!CommandMeasure Script "ToggleVisibleTask({i + 1})"]',
        tooltip="Tandai selesai atau buka lagi.",
        hidden=True,
    )
    shape(
        f"MeterTodoHapusHit{i + 1}",
        "Rectangle 0,0,26,26,13 | Fill Color 0,0,0,1 | StrokeWidth 0",
        TX + TW - 49, ry + 4,
        action=f'[!CommandMeasure Script "DeleteVisibleTask({i + 1})"]',
        tooltip="Hapus tugas.",
        hidden=True,
    )
string("MeterTodoKosong", TX + TW / 2, TY + 145,
       "Belum ada tugas. Tambah satu hal kecil.",
       size=9.4, color=MUTED, align="CenterTop", width=TW - 90,
       height=40, clip=2, hidden=True,
       rclick='[!CommandMeasure Script "EditCopy(\'todoEmpty\')"]',
       tooltip=UNEDIT)
string("MeterTodoInput", TX + 36, TY + TODO_ADD_Y + 16, "Tambah tugas...",
       size=9.4, color=MUTED, align="LeftCenter", width=TW - 120, clip=1,
       action='[!CommandMeasure Script "AddTask()"]',
       rclick='[!CommandMeasure Script "EditCopy(\'todoAdd\')"]',
       tooltip="Klik untuk menambah tugas. Klik kanan untuk mengubah tulisan.")
shape(
    "MeterTodoInputHit",
    "Rectangle 0,0,34,34,17 | Fill Color 0,0,0,1 | StrokeWidth 0",
    TX + TW - 50, TY + TODO_ADD_Y - 1,
    action='[!CommandMeasure Script "AddTask()"]',
    tooltip="Tambah tugas.",
)
string("MeterTodoProgres", TX + 24, TY + TODO_FOOT_Y, "0/5 selesai",
       size=8.1, color=MUTED, width=180, clip=1,
       rclick='[!CommandMeasure Script "EditCopy(\'todoProgress\')"]',
       tooltip=UNEDIT)
string("MeterTodoFooter", TX + TW - 24, TY + TODO_FOOT_Y, "Keep going!",
       size=8.1, color=BROWN, align="RightTop", width=220, clip=1,
       rclick='[!CommandMeasure Script "EditCopy(\'todoFooter\')"]',
       tooltip=UNEDIT)

# ------------------------------------------------------------------ quote
string("MeterQuoteTeks", QX + 198, QY + 50,
       "Fokus sekarang, rayakan nanti.",
       font=CHEWY, size=21, color=BROWN, width=QW - 232, height=58,
       clip=2,
       action='[!CommandMeasure Script "EditCopy(\'quote\')"]',
       tooltip="Klik untuk mengubah kutipan.")
string("MeterQuoteKecil", QX + 200, QY + 110, "satu langkah kecil dulu",
       size=9.2, color=MUTED, width=QW - 250, clip=1,
       rclick='[!CommandMeasure Script "EditCopy(\'quoteNote\')"]',
       tooltip=UNEDIT)

# ------------------------------------------------------------------ target
string("MeterTargetJudul", GX + 54, GY + 12, "Target Hari Ini",
       font=FREDOKA_SB, size=13.5, color=BROWN, width=180, clip=1,
       rclick='[!CommandMeasure Script "EditCopy(\'targetTitle\')"]',
       tooltip=UNEDIT)
string("MeterTargetCount", GX + 54, GY + 36, "Target 1/1",
       size=7.7, color=MUTED, width=180, clip=1,
       rclick='[!CommandMeasure Script "NewTarget()"]',
       tooltip="Klik kanan untuk menambah target baru.")
shape(
    "MeterTargetPrevHit",
    "Rectangle 0,0,30,30,15 | Fill Color 0,0,0,1 | StrokeWidth 0",
    GX + 12, GY + 14,
    action='[!CommandMeasure Script "PrevTarget()"]',
    tooltip="Target sebelumnya.",
)
string("MeterTargetHapus", GX + GW - 86, GY + 20, "Hapus",
       font=FREDOKA_SB, size=8.2, color=RED, align="RightTop", width=46,
       action='[!CommandMeasure Script "HapusTarget()"]',
       rclick='[!CommandMeasure Script "EditCopy(\'targetDelete\')"]',
       tooltip="Klik untuk menghapus target. Klik kanan untuk mengubah label.")
shape(
    "MeterTargetHapusHit",
    "Rectangle 0,0,44,32,8 | Fill Color 0,0,0,1 | StrokeWidth 0",
    GX + GW - 122, GY + 14,
    action='[!CommandMeasure Script "HapusTarget()"]',
    tooltip="Hapus target ini.",
)
string("MeterTargetSelesai", GX + GW - 22, GY + 20, "Selesai",
       font=FREDOKA_SB, size=8.2, color=ORANGE_DARK, align="RightTop",
       width=52,
       action='[!CommandMeasure Script "SelesaiTarget()"]',
       rclick='[!CommandMeasure Script "EditCopy(\'targetDone\')"]',
       tooltip="Tandai semua langkah selesai. Klik kanan untuk mengubah label.")
shape(
    "MeterTargetSelesaiHit",
    "Rectangle 0,0,50,32,8 | Fill Color 0,0,0,1 | StrokeWidth 0",
    GX + GW - 60, GY + 14,
    action='[!CommandMeasure Script "SelesaiTarget()"]',
    tooltip="Tandai semua langkah selesai.",
)
shape(
    "MeterTargetNamaHit",
    "Rectangle 0,0,380,36,11 | Fill Color 0,0,0,1 | StrokeWidth 0",
    GX + 22, GY + TARGET_NAME_Y,
    action='[!CommandMeasure Script "EditTargetName()"]',
    rclick='[!CommandMeasure Script "EditCopy(\'targetName\')"]',
    tooltip="Klik untuk mengubah nama target. Klik kanan untuk mengubah teks contoh.",
)
string("MeterTargetNama", GX + 38, GY + TARGET_NAME_Y + 18, "",
       font=FREDOKA_SB, size=10.8, color=INK, align="LeftCenter",
       width=350, clip=1,
       action='[!CommandMeasure Script "EditTargetName()"]',
       rclick='[!CommandMeasure Script "EditCopy(\'targetName\')"]',
       tooltip="Klik untuk mengubah nama target. Klik kanan untuk mengubah teks contoh.")
shape(
    "MeterTargetTanggalHit",
    "Rectangle 0,0,226,36,11 | Fill Color 0,0,0,1 | StrokeWidth 0",
    GX + 412, GY + TARGET_NAME_Y,
    action='[!CommandMeasure Script "EditTargetDate()"]',
    tooltip="Klik untuk mengubah tanggal target.",
)
string("MeterTargetTanggal", GX + 428, GY + TARGET_NAME_Y + 18,
       "Tanggal", size=9.2, color=INK_SOFT, align="LeftCenter",
       width=165, clip=1,
       action='[!CommandMeasure Script "EditTargetDate()"]',
       rclick='[!CommandMeasure Script "EditCopy(\'targetDate\')"]',
       tooltip="Klik untuk mengubah tanggal target. Klik kanan untuk mengubah teks contoh.")
for i in range(4):
    cx = GX + 22 + i * 118 + 55
    string(
        f"MeterTargetKategori{i + 1}", cx, GY + TARGET_CHIP_Y + 15,
        ["Belajar", "Proyek", "Sehat", "Personal"][i],
        font=FREDOKA_SB, size=8.5, color=CAT_TEXT[i],
        align="CenterCenter", width=104, clip=1,
        action=f'[!CommandMeasure Script "PilihKategori({i + 1})"]',
        rclick=f'[!CommandMeasure Script "EditKategori({i + 1})"]',
        tooltip="Klik untuk memilih kategori. Klik kanan untuk mengubah nama.",
    )
shape(
    "MeterTargetChipPilih",
    "Rectangle 0,0,110,30,15 | Fill Color 0,0,0,0 | "
    "StrokeWidth 2.6 | Stroke Color 107,74,54,255",
    GX + 22, GY + TARGET_CHIP_Y, hidden=True,
)
string("MeterTargetPersen", GX + GW - 24, GY + TARGET_CHIP_Y + 6, "0%",
       font=FREDOKA_SB, size=12, color=ORANGE_DARK, align="RightTop",
       width=90)
string("MeterTargetLangkahLabel", GX + 24, GY + 139, "Langkah",
       font=FREDOKA_SB, size=8.2, color=MUTED, width=100,
       rclick='[!CommandMeasure Script "EditCopy(\'targetStepLabel\')"]',
       tooltip=UNEDIT)
shape(
    "MeterTargetBar",
    "Rectangle 0,0,1,10,5 | Fill Color 232,163,61,255 | StrokeWidth 0",
    GX + 22, GY + TARGET_BAR_Y, hidden=True,
)
for i in range(TARGET_STEP_COUNT):
    ry = GY + TARGET_STEP_TOP + i * TARGET_STEP_H
    shape(
        f"MeterTargetStepBaris{i + 1}",
        f"Rectangle 0,0,{GW - 44},32,10 | Fill Color 255,250,241,180 | "
        "StrokeWidth 1 | Stroke Color 232,209,180,255",
        GX + 22, ry, hidden=True,
    )
    shape(
        f"MeterTargetStepKotak{i + 1}",
        "Rectangle 0,0,24,24,7 | Fill Color 255,251,243,255 | "
        "StrokeWidth 1.5 | Stroke Color 205,164,116,255",
        GX + 36, ry + 4, hidden=True,
    )
    string(
        f"MeterTargetStepCek{i + 1}", GX + 48, ry + 16, "",
        font=FREDOKA_B, size=10.5, color=GREEN, align="CenterCenter",
        hidden=True,
    )
    string(
        f"MeterTargetStepTeks{i + 1}", GX + 70, ry + 16, "",
        size=9.5, color=INK, align="LeftCenter", width=GW - 154, clip=1,
        action=f'[!CommandMeasure Script "EditStep({i + 1})"]',
        rclick=f'[!CommandMeasure Script "ToggleStep({i + 1})"]',
        tooltip="Klik untuk ubah. Klik kanan untuk selesai atau buka lagi.",
        hidden=True,
    )
    string(
        f"MeterTargetStepHapus{i + 1}", GX + GW - 38, ry + 16, "×",
        font=FREDOKA_SB, size=11.5, color="196,164,140,255",
        align="CenterCenter",
        action=f'[!CommandMeasure Script "HapusStep({i + 1})"]',
        tooltip="Hapus langkah.",
        hidden=True,
    )
    shape(
        f"MeterTargetStepCekHit{i + 1}",
        "Rectangle 0,0,30,30,15 | Fill Color 0,0,0,1 | StrokeWidth 0",
        GX + 33, ry + 1,
        action=f'[!CommandMeasure Script "ToggleStep({i + 1})"]',
        tooltip="Tandai selesai atau buka lagi.",
        hidden=True,
    )
    shape(
        f"MeterTargetStepHapusHit{i + 1}",
        "Rectangle 0,0,26,26,13 | Fill Color 0,0,0,1 | StrokeWidth 0",
        GX + GW - 51, ry + 3,
        action=f'[!CommandMeasure Script "HapusStep({i + 1})"]',
        tooltip="Hapus langkah.",
        hidden=True,
    )
string("MeterTargetKosong", GX + GW / 2, GY + 228,
       "Belum ada langkah. Tambah satu.",
       size=9.4, color=MUTED, align="CenterTop", width=GW - 100,
       height=40, clip=2, hidden=True,
       rclick='[!CommandMeasure Script "EditCopy(\'targetEmpty\')"]',
       tooltip=UNEDIT)
string("MeterTargetTambah", GX + 58, GY + TARGET_ADD_Y + 16,
       "Tambah langkah, lalu Enter...",
       size=9.2, color=MUTED, align="LeftCenter", width=GW - 112, clip=1,
       action='[!CommandMeasure Script "TambahStep()"]',
       rclick='[!CommandMeasure Script "EditCopy(\'targetMilestoneAdd\')"]',
       tooltip="Klik untuk menambah langkah. Klik kanan untuk mengubah tulisan.")
shape(
    "MeterTargetTambahHit",
    "Rectangle 0,0,34,34,17 | Fill Color 0,0,0,1 | StrokeWidth 0",
    GX + 32, GY + TARGET_ADD_Y - 1,
    action='[!CommandMeasure Script "TambahStep()"]',
    tooltip="Tambah langkah.",
)
string("MeterTargetProgresTeks", GX + 22, GY + TARGET_PROGRESS_Y,
       "0 dari 0 langkah", size=8.5, color=BROWN, width=420, clip=1,
       rclick='[!CommandMeasure Script "EditCopy(\'targetProgress\')"]',
       tooltip=UNEDIT)
string("MeterTargetHint", GX + 22, GY + TARGET_HINT_Y,
       "Klik untuk centang. Klik kanan untuk ubah.",
       size=8.1, color=MUTED, width=GW - 48, clip=1,
       rclick='[!CommandMeasure Script "EditCopy(\'targetHint\')"]',
       tooltip=UNEDIT)

# ------------------------------------------------------------------ pomodoro
string("MeterPomoJudul", PX + 56, PY + 12, "Pomodoro",
       font=FREDOKA_SB, size=13.5, color=BROWN, width=180, clip=1,
       rclick='[!CommandMeasure Script "EditCopy(\'pomodoroTitle\')"]',
       tooltip=UNEDIT)
shape(
    "MeterPomoGearHit",
    "Rectangle 0,0,30,30,15 | Fill Color 0,0,0,1 | StrokeWidth 0",
    PX + PW - 44, PY + 15,
    action='[!CommandMeasure Script "AturDurasiPomodoro()"]',
    tooltip="Atur durasi fokus dan rehat.",
)
shape(
    "MeterPomoTabFokusBg",
    "Rectangle 0,0,240,38,14 | Fill Color 232,163,61,255 | StrokeWidth 0",
    PX + 24, PY + POMO_TAB_Y, hidden=True,
)
shape(
    "MeterPomoTabIstirahatBg",
    "Rectangle 0,0,262,38,14 | Fill Color 232,163,61,255 | StrokeWidth 0",
    PX + 274, PY + POMO_TAB_Y, hidden=True,
)
string("MeterPomoFokus", PX + 144, PY + POMO_TAB_Y + 19, "Fokus",
       font=FREDOKA_SB, size=10.1, color=INK, align="CenterCenter",
       width=230,
       action='[!CommandMeasure Script "SetTimerMode(\'fokus\')"]',
       rclick='[!CommandMeasure Script "EditCopy(\'pomodoroFocus\')"]',
       tooltip="Klik untuk mode fokus. Klik kanan untuk mengubah label.")
string("MeterPomoIstirahat", PX + 405, PY + POMO_TAB_Y + 19, "Istirahat",
       font=FREDOKA_SB, size=10.1, color=INK, align="CenterCenter",
       width=250,
       action='[!CommandMeasure Script "SetTimerMode(\'rehat\')"]',
       rclick='[!CommandMeasure Script "EditCopy(\'pomodoroBreak\')"]',
       tooltip="Klik untuk mode istirahat. Klik kanan untuk mengubah label.")
string("MeterPomoJam", PX + PW / 2, PY + POMO_PANEL_Y + 8, "25:00",
       font=FREDOKA_B, size=64, color="255,244,224,255",
       align="CenterTop", width=PW - 60, height=100)
shape(
    "MeterPomoMulaiHit",
    "Rectangle 0,0,512,46,16 | Fill Color 0,0,0,1 | StrokeWidth 0",
    PX + 24, PY + POMO_BUTTON_Y,
    action='[!CommandMeasure Script "ToggleTimer()"]',
    tooltip="Mulai, jeda, atau lanjutkan timer. Klik kanan untuk mengubah label.",
)
string("MeterPomoMulai", PX + PW / 2, PY + POMO_BUTTON_Y + 23, "Mulai",
       font=FREDOKA_SB, size=15, color="255,250,240,255",
       align="CenterCenter", width=PW - 90,
       action='[!CommandMeasure Script "ToggleTimer()"]',
       rclick='[!CommandMeasure Script "EditTimerLabel()"]',
       tooltip="Mulai, jeda, atau lanjutkan timer. Klik kanan untuk mengubah label.")
string("MeterPomoReset", PX + PW - 56, PY + 362, "Reset",
       font=FREDOKA_SB, size=7.8, color=MUTED, align="RightTop", width=50,
       action='[!CommandMeasure Script "ResetTimer()"]',
       rclick='[!CommandMeasure Script "EditCopy(\'pomodoroReset\')"]',
       tooltip="Atur ulang timer. Klik kanan untuk mengubah label.")
string("MeterPomoSesi", PX + PW / 2, PY + POMO_SESSION_Y,
       "Sesi hari ini: 0 · 25/5 mnt",
       size=8.5, color=MUTED, align="CenterTop", width=PW - 60, clip=1,
       rclick='[!CommandMeasure Script "EditCopy(\'pomodoroSession\')"]',
       tooltip=UNEDIT)
shape(
    "MeterPomoBar",
    "Rectangle 0,0,1,8,4 | Fill Color 232,163,61,255 | StrokeWidth 0",
    PX + 24, PY + POMO_BAR_Y, hidden=True,
)
string("MeterPomoHint", PX + PW / 2, PY + POMO_HINT_Y,
       "25 menit fokus, 5 menit rehat.",
       size=7.9, color=MUTED, align="CenterTop", width=PW - 190, clip=1,
       rclick='[!CommandMeasure Script "EditCopy(\'pomodoroHint\')"]',
       tooltip=UNEDIT)

# ------------------------------------------------------------------ cat bubble
string("MeterCatBubble", CX + 198, CY + 64,
       "Kamu sudah hebat hari ini!",
       font=CHEWY, size=20, color=BROWN, align="CenterTop",
       width=312, height=86, clip=2,
       action='[!CommandMeasure Script "EditCopy(\'catBubble\')"]',
       tooltip="Klik untuk mengubah pesan penyemangat.")
string("MeterCatHint", CX + 198, CY + 124,
       "Tetap pelan-pelan, ya.",
       size=8.4, color=MUTED, align="CenterTop", width=300, clip=1,
       rclick='[!CommandMeasure Script "EditCopy(\'catBubbleHint\')"]',
       tooltip=UNEDIT)

# ------------------------------------------------------------------ desk / version
string("MeterVersi", 210, DESK_Y + 50, f"Cat Board {VERSION} - BoardLand",
       size=7.4, color=MUTED_DESK, width=360, clip=1,
       rclick='[!CommandMeasure Script "EditCopy(\'versionText\')"]',
       tooltip=UNEDIT)
shape(
    "MeterPembaruanBayang",
    "Rectangle 0,0,244,30,15 | Fill Color 70,46,33,70 | StrokeWidth 0",
    1352, DESK_Y + 41, hidden=True, group="PembaruanBadge",
)
shape(
    "MeterPembaruanBg",
    "Rectangle 0,0,244,30,15 | Fill Color 255,249,238,245 | "
    "StrokeWidth 1.2 | Stroke Color 217,182,139,255",
    1350, DESK_Y + 38, hidden=True, group="PembaruanBadge",
)
shape(
    "MeterPembaruanTitik",
    "Ellipse 5,5,5 | Fill Color 232,163,61,255 | StrokeWidth 0",
    1364, DESK_Y + 50, hidden=True, group="PembaruanBadge",
)
string(
    "MeterPembaruanTeks", 1382, DESK_Y + 46, "Pembaruan",
    font=FREDOKA_SB, size=8.8, color=BROWN, align="LeftTop",
    action='[!CommandMeasure ScriptPembaruan "Buka()"]',
    tooltip="Lihat pembaruan yang tersedia.",
    hidden=True, group="PembaruanBadge",
)
shape(
    "MeterPembaruanHit",
    "Rectangle 0,0,244,30,15 | Fill Color 0,0,0,1 | StrokeWidth 0",
    1350, DESK_Y + 38,
    action='[!CommandMeasure ScriptPembaruan "Buka()"]',
    tooltip="Lihat pembaruan yang tersedia.",
    hidden=True, group="PembaruanBadge",
)

# ------------------------------------------------------------------ toast
shape(
    "MeterToastBg",
    "Rectangle 0,0,620,34,17 | Fill Color 255,249,238,248 | "
    "StrokeWidth 1.2 | Stroke Color 217,182,139,255",
    650, 8, hidden=True, group="Toast",
)
string("MeterToastTeks", 960, 25, "", font=FREDOKA_SB, size=9.2,
       color=BROWN, align="CenterCenter", width=580, clip=1,
       hidden=True, group="Toast")

# ------------------------------------------------------------------ input
shape(
    "MeterInputFrame",
    "Rectangle 0,0,10,10,8 | Fill Color 255,250,241,255 | "
    "StrokeWidth 1.6 | Stroke Color 232,163,61,255",
    -100, -100, hidden=True,
)

text = "\n".join(PARTS).rstrip() + "\n"
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_bytes(b"\xff\xfe" + text.encode("utf-16-le"))
print(f"CatBoard.ini: {OUT} ({OUT.stat().st_size} byte, {len(PARTS)} baris)")
