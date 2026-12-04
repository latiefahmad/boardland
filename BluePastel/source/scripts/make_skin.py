"""Membuat berkas INI BluePastel.

Jalankan dari mana saja:
    py D:\\Pegboard\\BluePastel\\source\\scripts\\make_skin.py
"""

from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SKIN = ROOT / "skin"

INK = "58,42,92,255"
MUTE = "150,132,180,255"
PURPLE = "124,92,224,255"
LAV = "196,178,240,255"
PALE = "232,223,255,255"
WHITE = "255,253,250,255"
RED = "214,90,106,255"
BLUE = "150,205,245,220"

NOTE_X = [72, 202, 332, 462]
NOTE_Y = [718, 833]
NOTE_W, NOTE_H = 120, 95
NOTE_COLS = 4

CAL_X0, CAL_Y0 = 1510.0, 135.0
CAL_DX, CAL_DY = 47.0, 26.5

TASK_X_CHECK = 769
TASK_X_TEXT = 808
TASK_X_DEL = 1082
TASK_Y0 = 423
TASK_RH = 47
TASK_BAR_W = 340
MAX_TASKS = 7

# Kotak luar gelas air pada wallpaper. Isian memakai kontur dalam
# masing-masing gelas supaya selalu pas di tengah.
WATER_BOXES = [
    (1177, 362, 1221, 416), (1243, 361, 1286, 416),
    (1309, 362, 1352, 416), (1376, 361, 1419, 416),
    (1178, 435, 1221, 491), (1243, 435, 1286, 491),
    (1310, 435, 1352, 491), (1376, 435, 1419, 491),
]

WATER_PATHS = [
    "4,4 | LineTo 5,7 | LineTo 6,18 | LineTo 7,27 | LineTo 8,37 | "
    "LineTo 9,45 | LineTo 10,49 | LineTo 11,50 | LineTo 12,51 | "
    "LineTo 32,51 | LineTo 33,50 | LineTo 34,49 | LineTo 35,48 | "
    "LineTo 36,47 | LineTo 37,38 | LineTo 38,27 | LineTo 39,18 | "
    "LineTo 40,6 | LineTo 40,4",
    "3,4 | LineTo 4,5 | LineTo 5,15 | LineTo 6,24 | LineTo 7,34 | "
    "LineTo 8,42 | LineTo 9,50 | LineTo 10,51 | LineTo 12,52 | "
    "LineTo 32,52 | LineTo 33,51 | LineTo 34,50 | LineTo 35,49 | "
    "LineTo 36,41 | LineTo 37,31 | LineTo 38,21 | LineTo 39,12 | "
    "LineTo 39,4",
    "4,4 | LineTo 5,8 | LineTo 6,19 | LineTo 7,28 | LineTo 8,39 | "
    "LineTo 9,47 | LineTo 10,49 | LineTo 11,50 | LineTo 12,51 | "
    "LineTo 32,51 | LineTo 33,50 | LineTo 34,49 | LineTo 35,48 | "
    "LineTo 36,45 | LineTo 37,36 | LineTo 38,26 | LineTo 39,16 | "
    "LineTo 40,5 | LineTo 40,4",
    "4,4 | LineTo 5,14 | LineTo 6,23 | LineTo 7,30 | LineTo 8,41 | "
    "LineTo 9,49 | LineTo 10,51 | LineTo 12,52 | LineTo 32,52 | "
    "LineTo 33,51 | LineTo 34,50 | LineTo 35,49 | LineTo 36,43 | "
    "LineTo 37,33 | LineTo 38,24 | LineTo 39,12 | LineTo 40,4",
    "3,4 | LineTo 4,10 | LineTo 5,20 | LineTo 6,28 | LineTo 7,39 | "
    "LineTo 8,49 | LineTo 9,51 | LineTo 10,52 | LineTo 12,53 | "
    "LineTo 30,53 | LineTo 32,52 | LineTo 33,51 | LineTo 34,50 | "
    "LineTo 35,48 | LineTo 36,39 | LineTo 37,28 | LineTo 38,18 | "
    "LineTo 39,8 | LineTo 39,4",
    "4,4 | LineTo 5,14 | LineTo 6,24 | LineTo 7,33 | LineTo 8,42 | "
    "LineTo 9,50 | LineTo 10,51 | LineTo 11,52 | LineTo 13,53 | "
    "LineTo 30,53 | LineTo 32,52 | LineTo 33,51 | LineTo 34,50 | "
    "LineTo 35,49 | LineTo 36,40 | LineTo 37,30 | LineTo 38,20 | "
    "LineTo 39,10 | LineTo 39,4",
    "3,4 | LineTo 4,8 | LineTo 5,20 | LineTo 6,29 | LineTo 7,39 | "
    "LineTo 8,47 | LineTo 9,51 | LineTo 10,52 | LineTo 12,53 | "
    "LineTo 30,53 | LineTo 32,52 | LineTo 33,51 | LineTo 34,50 | "
    "LineTo 35,48 | LineTo 36,39 | LineTo 37,28 | LineTo 38,17 | "
    "LineTo 39,5 | LineTo 39,4",
    "4,4 | LineTo 5,12 | LineTo 6,21 | LineTo 7,29 | LineTo 8,39 | "
    "LineTo 9,49 | LineTo 10,51 | LineTo 11,52 | LineTo 13,53 | "
    "LineTo 31,53 | LineTo 33,52 | LineTo 34,51 | LineTo 35,50 | "
    "LineTo 36,47 | LineTo 37,36 | LineTo 38,25 | LineTo 39,14 | "
    "LineTo 39,4",
]


def header(title: str) -> str:
    return f"; {title}\n"


def string(
    name: str,
    x: float,
    y: float,
    text: str = "",
    font: str = "Fredoka",
    size: float = 10,
    color: str = INK,
    align: str = "LeftTop",
    w: float | None = None,
    h: float | None = None,
    clip: int | None = None,
    action: str | None = None,
    tooltip: str | None = None,
    hidden: bool = False,
    underline: bool = False,
    strike: bool = False,
    group: str | None = None,
) -> str:
    out = [
        f"[{name}]",
        "Meter=String",
        f"X={x}",
        f"Y={y}",
        f"StringAlign={align}",
        f"FontFace={font}",
        f"FontSize={size}",
        f"FontColor={color}",
        "AntiAlias=1",
    ]
    if w is not None:
        out.append(f"W={w}")
    if h is not None:
        out.append(f"H={h}")
    if clip is not None:
        out.append(f"ClipString={clip}")
    if underline:
        out.append("FontUnderline=1")
    if strike:
        out.append("FontStrikeout=1")
    if group:
        out.append(f"Group={group}")
    if hidden:
        out.append("Hidden=1")
    if action:
        out.append(f"LeftMouseUpAction={action}")
    if tooltip:
        out.append(f"ToolTipText={tooltip}")
    out.append(f"Text={text}")
    return "\n".join(out)


def shape(
    name: str,
    x: float,
    y: float,
    body: str,
    hidden: bool = False,
    action: str | None = None,
    right: str | None = None,
    middle: str | None = None,
    tooltip: str | None = None,
    group: str | None = None,
) -> str:
    out = [
        f"[{name}]",
        "Meter=Shape",
        f"Shape={body}",
        f"X={x}",
        f"Y={y}",
        "AntiAlias=1",
    ]
    if group:
        out.append(f"Group={group}")
    if hidden:
        out.append("Hidden=1")
    if action:
        out.append(f"LeftMouseUpAction={action}")
    if right:
        out.append(f"RightMouseUpAction={right}")
    if middle:
        out.append(f"MiddleMouseUpAction={middle}")
    if tooltip:
        out.append(f"ToolTipText={tooltip}")
    return "\n".join(out)


def hit(name: str, x: float, y: float, w: float, h: float, action: str,
        tooltip: str | None = None, right: str | None = None,
        hidden: bool = False, group: str | None = None) -> str:
    return shape(name, x, y,
                 f"Rectangle 0,0,{w},{h},0 | Fill Color 0,0,0,0 | StrokeWidth 0",
                 action=action, right=right, tooltip=tooltip, hidden=hidden,
                 group=group)


def dashed(name: str, x: float, y: float, w: float) -> str:
    return "\n".join([
        f"[{name}]",
        "Meter=Shape",
        f"Shape=Line 0,0,{w},0 | StrokeWidth 1 | Stroke Color 222,212,242,255",
        "StrokeDashes=4,3",
        f"X={x}",
        f"Y={y}",
        "AntiAlias=1",
    ])


def main_ini() -> str:
    out: list[str] = []
    out.append("; BluePastel - papan utama")
    out.append("; Kanvas 1920x1080, diskalakan otomatis mengikuti monitor.")
    out.append("")
    out.append("[Rainmeter]")
    out.append("Update=1000")
    out.append("AccurateText=1")
    out.append("MouseActionCursor=1")
    out.append("AlwaysOnTop=-2")
    out.append("Draggable=0")
    out.append("DynamicWindowSize=0")
    out.append("DefaultWindowX=0")
    out.append("DefaultWindowY=0")
    out.append('OnRefreshAction=[!ZPos -2][!Draggable 0][!ActivateConfig "BluePastel\\Hewan" "Hewan.ini"]')
    out.append('OnCloseAction=[!DeactivateConfig "BluePastel\\Hewan" "Hewan.ini"]')
    out.append("")
    out.append("ContextTitle=Pindah monitor")
    out.append('ContextAction=[!CommandMeasure Script "PindahMonitor()"]')
    out.append("ContextTitle2=Buka pengaturan")
    out.append('ContextAction2=[!CommandMeasure Script "OpenSettings()"]')
    out.append("ContextTitle3=Muat ulang papan")
    out.append("ContextAction3=[!Refresh]")
    out.append("")
    out.append("; Papan selalu di lapisan desktop agar taskbar tetap di atas.")
    out.append("[MeasureDesktopGuard]")
    out.append("Measure=Calc")
    out.append("Formula=1")
    out.append("UpdateDivider=1")
    out.append('OnUpdateAction=[!ZPos -2 "BluePastel"]')
    out.append("")
    out.append("[Metadata]")
    out.append("Name=BluePastel")
    out.append("Author=Latief Ahmad")
    out.append("Version=1.0")
    out.append("License=CC BY-NC 4.0")
    out.append("Information=Papan kerja pastel biru untuk desktop 1920x1080.")
    out.append("")
    out.append("[Variables]")
    out.append(f"Ink={INK}")
    out.append(f"Mute={MUTE}")
    out.append(f"Purple={PURPLE}")
    out.append(f"Lavender={LAV}")
    out.append(f"Paper={WHITE}")
    out.append(f"Blue={BLUE}")
    out.append(f"Red={RED}")
    out.append("")
    out.append("[MeasureInput]")
    out.append("Measure=Plugin")
    out.append("Plugin=InputText.dll")
    out.append("X=770")
    out.append("Y=120")
    out.append("W=332")
    out.append("H=96")
    out.append("FontFace=Fredoka")
    out.append("FontSize=11.5")
    out.append(f"FontColor={INK}")
    out.append(f"SolidColor={WHITE}")
    out.append(f"BorderColor={PURPLE}")
    out.append("AntiAlias=1")
    out.append("FocusDismiss=1")
    out.append("InputLimit=0")
    out.append("UpdateDivider=-1")
    out.append("Command1=[]$UserInput$")
    out.append('Command2=[!CommandMeasure Script "CommitInput()"]')
    out.append('OnDismissAction=[!CommandMeasure Script "CancelInput()"]')
    out.append("")
    out.append("[Script]")
    out.append("Measure=Script")
    out.append("ScriptFile=#@#Lua\\bluepastel.lua")
    out.append("")
    out.append("[MeterBoard]")
    out.append("Meter=Image")
    out.append("ImageName=#@#Images\\wallpaper.png")
    out.append("X=0")
    out.append("Y=0")
    out.append("W=1920")
    out.append("H=1080")
    out.append("AntiAlias=1")
    out.append("")

    # ---------------------------------------------------------------- kepala
    out.append(header("kepala papan"))
    out.append(string("MeterDate", 186, 75, "", "Fredoka SemiBold", 13.5, INK, "CenterCenter"))
    out.append(string("MeterClock", 386, 75, "", "Fredoka Bold", 20, WHITE, "CenterCenter"))
    out.append(string("MeterGreeting", 462, 57, "", "Fredoka SemiBold", 17, PURPLE,
                      "LeftTop", w=280, h=28, clip=1))
    out.append(string("MeterStatus", 462, 91, "", "Fredoka", 9, MUTE,
                      "LeftTop", w=280, h=16, clip=1))
    out.append("")

    # ---------------------------------------------------------------- kata-kata
    out.append(header("kata-kata hari ini"))
    out.append(string("MeterVerseTitle", 936, 104, "Kata-kata hari ini",
                      "Fredoka SemiBold", 13.5, INK, "CenterCenter"))
    out.append(string("MeterVerseText", 936, 122, "", "Fredoka", 11.5, INK,
                      "CenterTop", w=332, h=94, clip=2))
    out.append(string("MeterVerseRef", 760, 222, "", "Fredoka", 10, MUTE,
                      "LeftTop", w=250, h=20, clip=1))
    out.append(hit("MeterVerseHit", 752, 116, 360, 104,
                   '[!CommandMeasure Script "EditVerseText()"]',
                   "Klik untuk menulis kata-kata"))
    out.append(hit("MeterVerseRefHit", 758, 218, 254, 26,
                   '[!CommandMeasure Script "EditVerseRef()"]',
                   "Klik untuk menulis sumber"))
    out.append(hit("MeterVerseHistoryHit", 1020, 228, 85, 32,
                   '[!CommandMeasure Script "HistoryVerse()"]',
                   "Lihat riwayat kata-kata"))
    out.append(string("MeterVerseHistoryText", 1062, 244, "riwayat",
                      "Fredoka", 9, PURPLE, "CenterCenter"))
    out.append("")

    # ---------------------------------------------------------------- to-do
    out.append(header("to-do"))
    out.append(string("MeterTaskTitle", 765, 334, "to-do hari ini",
                      "Fredoka Bold", 15, INK))
    out.append(string("MeterTaskCount", 765, 368, "", "Fredoka", 9.5, MUTE))
    out.append(shape("MeterTaskBarBg", 765, 406,
                     "Rectangle 0,0,340,10,5 | Fill Color 232,223,255,255 | "
                     "StrokeWidth 2 | Stroke Color 196,178,240,255"))
    out.append(shape("MeterTaskBarFill", 765, 406,
                     "Rectangle 0,0,14,10,5 | Fill Color 124,92,224,255 | StrokeWidth 0",
                     hidden=True))
    for i in range(1, MAX_TASKS + 1):
        top = TASK_Y0 + (i - 1) * TASK_RH
        out.append(shape(f"MeterTaskCheckBg{i}", TASK_X_CHECK, top + 13,
                         "Rectangle 0,0,30,28,7 | Fill Color 0,0,0,0 | "
                         "StrokeWidth 0",
                         action=f'[!CommandMeasure Script "ToggleTask({i})"]',
                         tooltip="Tandai selesai"))
        out.append(string(f"MeterTaskCheck{i}", TASK_X_CHECK + 15, top + 27,
                          "✓", "Segoe UI Symbol", 11, WHITE, "CenterCenter",
                          hidden=True))
        out.append(string(f"MeterTaskText{i}", TASK_X_TEXT, top + 4, "",
                          "Fredoka SemiBold", 10.5, INK, "LeftTop",
                          w=260, h=40, clip=2,
                          action=f'[!CommandMeasure Script "EditTask({i})"]',
                          tooltip="Klik untuk mengubah tugas"))
        out.append(string(f"MeterTaskDel{i}", TASK_X_DEL + 6, top + 16,
                          "×", "Fredoka", 13, LAV, "CenterCenter",
                          action=f'[!CommandMeasure Script "DeleteTask({i})"]',
                          tooltip="Hapus tugas", hidden=True))
        out.append(hit(f"MeterTaskDelHit{i}", TASK_X_DEL - 6, top + 4, 24, 24,
                       f'[!CommandMeasure Script "DeleteTask({i})"]',
                       "Hapus tugas"))
        out.append(hit(f"MeterTaskHit{i}", TASK_X_TEXT - 4, top + 2, 270, 43,
                       f'[!CommandMeasure Script "EditTask({i})"]',
                       "Klik untuk mengubah tugas"))
        if i < MAX_TASKS:
            out.append(dashed(f"MeterTaskLine{i}", 765, top + 48, TASK_BAR_W))
    out.append(string("MeterTaskAddText", 782, 929, "tambah tugas...",
                      "Fredoka", 9.5, LAV, "LeftTop", w=260, h=20))
    out.append(hit("MeterTaskAddHit", 770, 918, 285, 36,
                   '[!CommandMeasure Script "AddTask()"]',
                   "Tambah tugas baru"))
    out.append(hit("MeterTaskPlusHit", 1060, 916, 45, 44,
                   '[!CommandMeasure Script "AddTask()"]',
                   "Tambah tugas baru"))
    out.append("")

    # ---------------------------------------------------------------- self-care
    out.append(header("self-care"))
    out.append(string("MeterCareTitle", 1165, 305, "self-care",
                      "Fredoka Bold", 15, INK))
    for idx, (bx0, by0, bx1, by1) in enumerate(WATER_BOXES, start=1):
        out.append("\n".join([
            f"[MeterWaterFill{idx}]",
            "Meter=Shape",
            "Shape=Path WaterFill | Fill Color 150,205,245,210 | StrokeWidth 0",
            f"WaterFill={WATER_PATHS[idx - 1]}",
            f"X={bx0}",
            f"Y={by0}",
            "AntiAlias=1",
            "Hidden=1",
        ]))
        out.append(hit(f"MeterWaterHit{idx}", bx0 - 3, by0 - 3,
                       bx1 - bx0 + 7, by1 - by0 + 7,
                       f'[!CommandMeasure Script "ToggleWater({idx})"]',
                       f"Isi air sampai gelas {idx}"))
    out.append(string("MeterWaterCount", 1300, 508, "", "Fredoka", 10, INK,
                      "CenterTop", w=280, h=20))
    habits = ["Mandi Pagi", "Gym / Lari", "Makan Siang", "Tidur Cukup"]
    for i, label in enumerate(habits, start=1):
        y = 540 + (i - 1) * 39
        out.append(shape(f"MeterHabitBg{i}", 1169, y,
                         "Rectangle 0,0,26,25,6 | Fill Color 0,0,0,0 | "
                         "StrokeWidth 0",
                         action=f'[!CommandMeasure Script "ToggleHabit({i})"]',
                         tooltip="Tandai kebiasaan"))
        out.append(string(f"MeterHabitCheck{i}", 1182, y + 12.5, "✓",
                          "Segoe UI Symbol", 11, WHITE, "CenterCenter", hidden=True))
        out.append(string(f"MeterHabitText{i}", 1202, y - 2, label,
                          "Fredoka", 10.5, INK, "LeftTop", w=196, h=24))
        out.append(string(f"MeterHabitEdit{i}", 1424, y + 10.5, "ubah",
                          "Fredoka", 7.5, LAV, "CenterCenter",
                          action=f'[!CommandMeasure Script "EditHabit({i})"]',
                          tooltip="Ubah nama kebiasaan"))
        out.append(hit(f"MeterHabitHit{i}", 1166, y - 6, 236, 32,
                       f'[!CommandMeasure Script "ToggleHabit({i})"]',
                       "Tandai kebiasaan"))
        out.append(hit(f"MeterHabitEditHit{i}", 1404, y - 6, 40, 32,
                       f'[!CommandMeasure Script "EditHabit({i})"]',
                       "Ubah nama kebiasaan"))
    out.append(string("MeterCareHistory", 1300, 700, "atur & riwayat",
                      "Fredoka SemiBold", 10, PURPLE, "CenterTop",
                      w=280, h=20, underline=True))
    out.append(hit("MeterCareHistoryHit", 1160, 694, 280, 30,
                   '[!CommandMeasure Script "OpenSettings()"]',
                   "Buka pengaturan"))
    out.append("")

    # ---------------------------------------------------------------- kalender
    out.append(header("kalender & agenda"))
    out.append(string("MeterCalTitle", 1495, 57, "", "Fredoka Bold", 15, INK,
                      "LeftTop", w=250, h=26))
    out.append(hit("MeterCalPrevHit", 1745, 62, 38, 38,
                   '[!CommandMeasure Script "PrevMonth()"]', "Bulan sebelumnya"))
    out.append(hit("MeterCalNextHit", 1791, 62, 38, 38,
                   '[!CommandMeasure Script "NextMonth()"]', "Bulan berikutnya"))
    weekdays = ["Sen", "Sel", "Rab", "Kam", "Jum", "Sab", "Min"]
    for i, label in enumerate(weekdays):
        cx = CAL_X0 + i * CAL_DX
        color = RED if i >= 5 else MUTE
        out.append(string(f"MeterCalHdr{i + 1}", cx, 110, label,
                          "Fredoka SemiBold", 8.5, color, "CenterCenter"))
    out.append(shape("MeterCalSel", 0, 0,
                     "Ellipse 14,14,14 | Fill Color 124,92,224,255 | StrokeWidth 0",
                     hidden=True))
    for i in range(1, 43):
        col = (i - 1) % 7
        row = (i - 1) // 7
        cx = CAL_X0 + col * CAL_DX
        cy = CAL_Y0 + row * CAL_DY
        out.append(string(f"MeterCalDay{i}", cx, cy, "", "Fredoka SemiBold",
                          10.5, INK, "CenterCenter"))
        out.append(shape(f"MeterCalDot{i}", cx - 2.5, cy + 8,
                         "Ellipse 2.5,2.5,2.5 | Fill Color 124,92,224,255 | StrokeWidth 0",
                         hidden=True))
        out.append(hit(f"MeterCalHit{i}", cx - 23, cy - 12, 46, 24,
                       f'[!CommandMeasure Script "SelectDay({i})"]',
                       "Pilih tanggal"))
    out.append(string("MeterAgendaTitle", 1495, 310, "agenda hari ini",
                      "Fredoka SemiBold", 10.5, INK))
    out.append(string("MeterAgendaPage", 1748, 318, "", "Fredoka", 8.5, PURPLE,
                      "CenterCenter", w=60, h=20,
                      action='[!CommandMeasure Script "NextAgendaPage()"]',
                      tooltip="Halaman agenda berikutnya"))
    out.append(string("MeterAgendaEmpty", 1503, 330, "belum ada agenda",
                      "Fredoka", 9.5, LAV, "LeftTop", w=280, h=18))
    for i in range(1, 3):
        y = 330 + (i - 1) * 20
        out.append(string(f"MeterAgendaText{i}", 1503, y, "", "Fredoka", 9.2, INK,
                          "LeftTop", w=280, h=18, clip=2,
                          action=f'[!CommandMeasure Script "EditAgenda({i})"]',
                          tooltip="Klik untuk mengubah agenda"))
        out.append(hit(f"MeterAgendaHit{i}", 1500, y - 2, 290, 19,
                       f'[!CommandMeasure Script "EditAgenda({i})"]',
                       "Klik untuk mengubah agenda"))
        out.append(string(f"MeterAgendaDel{i}", 1810, y + 8, "×", "Fredoka", 10,
                          LAV, "CenterCenter",
                          action=f'[!CommandMeasure Script "DeleteAgenda({i})"]',
                          tooltip="Hapus agenda"))
        out.append(hit(f"MeterAgendaDelHit{i}", 1800, y - 1, 20, 20,
                       f'[!CommandMeasure Script "DeleteAgenda({i})"]',
                       "Hapus agenda"))
    out.append(string("MeterAgendaTimeText", 1546, 395, "12:30",
                      "Fredoka", 9.5, LAV, "CenterCenter"))
    out.append(hit("MeterAgendaTimeHit", 1490, 380, 92, 31,
                   '[!CommandMeasure Script "EditAgendaTime()"]',
                   "Atur jam agenda"))
    out.append(string("MeterAgendaTextInput", 1600, 388, "tambah agenda...",
                      "Fredoka", 9.5, LAV, "LeftTop", w=188, h=20, clip=1))
    out.append(hit("MeterAgendaInputHit", 1590, 380, 198, 31,
                   '[!CommandMeasure Script "EditAgendaText()"]',
                   "Tulis judul agenda"))
    out.append(hit("MeterAgendaPlusHit", 1795, 380, 36, 31,
                   '[!CommandMeasure Script "AddAgenda()"]',
                   "Tambah agenda"))
    out.append("")

    # ---------------------------------------------------------------- fokus fm
    out.append(header("fokus fm"))
    out.append(string("MeterFocusTitle", 1490, 460, "fokus fm",
                      "Fredoka Bold", 14, INK))
    out.append(string("MeterFocusTime", 1661, 544, "25:00",
                      "Fredoka Bold", 31, WHITE, "CenterCenter", w=338, h=90))
    # Tombol menutup pil pada wallpaper persis, tanpa garis tepi tambahan.
    modes = [("fokus", 1491, 597, 106, 40, "fokus 25m"),
             ("istirahat", 1607, 598, 105, 40, "rehat 5m"),
             ("panjang", 1723, 598, 106, 40, "rehat lama 15m")]
    for i, (key, x, y, w, h, label) in enumerate(modes, start=1):
        out.append(shape(f"MeterModeBg{i}", x, y,
                         f"Rectangle 0,0,{w},{h},10 | Fill Color 255,253,250,255 | "
                         "StrokeWidth 0",
                         action=f'[!CommandMeasure Script "SetMode(\'{key}\')"]',
                         tooltip=label))
        out.append(string(f"MeterModeText{i}", x + w / 2, y + h / 2, label,
                          "Fredoka SemiBold", 8.6, INK, "CenterCenter"))
        out.append(hit(f"MeterModeHit{i}", x, y, w, h,
                       f'[!CommandMeasure Script "SetMode(\'{key}\')"]', label))
    out.append(shape("MeterFocusResetBg", 1531, 657,
                     "Rectangle 0,0,79,36,10 | Fill Color 255,253,250,255 | "
                     "StrokeWidth 0"))
    out.append(string("MeterFocusResetText", 1570.5, 675, "ulang",
                      "Fredoka SemiBold", 9.5, PURPLE, "CenterCenter"))
    out.append(hit("MeterFocusResetHit", 1531, 657, 79, 36,
                   '[!CommandMeasure Script "ResetTimer()"]', "Ulang timer"))
    out.append("\n".join([
        "[MeterFocusPlayIcon]",
        "Meter=Image",
        "ImageName=#@#Images\\Focus\\play.png",
        "X=1627.5",
        "Y=648",
        "W=60",
        "H=60",
        "AntiAlias=1",
    ]))
    out.append(hit("MeterFocusPlayHit", 1628, 646, 60, 60,
                   '[!CommandMeasure Script "StartTimer()"]',
                   "Mulai atau jeda timer"))
    out.append(shape("MeterFocusSkipBg", 1705, 657,
                     "Rectangle 0,0,83,36,10 | Fill Color 255,253,250,255 | "
                     "StrokeWidth 0"))
    out.append(string("MeterFocusSkipText", 1746.5, 675, "lewat",
                      "Fredoka SemiBold", 9.5, PURPLE, "CenterCenter"))
    out.append(hit("MeterFocusSkipHit", 1705, 657, 83, 36,
                   '[!CommandMeasure Script "SkipTimer()"]', "Lewati sesi"))
    out.append(string("MeterFocusSessionLabel", 1490, 703, "sesi hari ini: 0",
                      "Fredoka", 9, INK, "LeftTop", w=105, h=18))
    out.append("")

    # ---------------------------------------------------------------- toples
    out.append(header("toples hari ini"))
    out.append(string("MeterToplesTitle", 1490, 762, "toples hari ini",
                      "Fredoka Bold", 14, INK))
    out.append(shape("MeterBottleFill", 1510, 936,
                     "Rectangle 0,0,96,6,8 | Fill Color 150,205,245,220 | "
                     "StrokeWidth 0", hidden=True))
    stats = [("1", "sesi fokus", 810), ("2", "menit fokus", 857),
             ("3", "tugas selesai", 905)]
    for num, label, y in stats:
        out.append(shape(f"MeterStatBg{num}", 1638, y,
                         "Rectangle 0,0,190,38,12 | Fill Color 255,253,250,255 | "
                         "StrokeWidth 2 | Stroke Color 220,210,240,255"))
        out.append(string(f"MeterStatNum{num}", 1652, y + 8, "0",
                          "Fredoka Bold", 12.5, INK, "LeftTop", w=40, h=22))
        out.append(string(f"MeterStatLbl{num}", 1692, y + 10, label,
                          "Fredoka", 9.5, MUTE, "LeftTop", w=130, h=20))
    out.append("")

    # ---------------------------------------------------------------- catatan
    out.append(header("catatan"))
    for slot in range(1, 9):
        x = NOTE_X[(slot - 1) % NOTE_COLS]
        y = NOTE_Y[(slot - 1) // NOTE_COLS]
        out.append(shape(f"MeterNoteBg{slot}", x, y,
                         f"Rectangle 0,0,{NOTE_W},{NOTE_H},8 | "
                         "Fill Color 255,240,184,255 | StrokeWidth 2 | "
                         "Stroke Color 190,175,225,255", hidden=True))
        out.append(string(f"MeterNoteText{slot}", x + 8, y + 8, "",
                          "Fredoka", 9.5, INK, "LeftTop", w=NOTE_W - 16,
                          h=68, clip=2,
                          action=f'[!CommandMeasure Script "EditNote({slot})"]',
                          tooltip="Klik untuk mengubah catatan"))
        out.append(string(f"MeterNoteBook{slot}", x + 8, y + 78, "buku",
                          "Fredoka", 8, MUTE, "LeftTop", w=50, h=12,
                          hidden=True))
        out.append(hit(f"MeterNoteHit{slot}", x, y, NOTE_W, NOTE_H,
                       f'[!CommandMeasure Script "EditNote({slot})"]',
                       "Klik untuk mengubah catatan",
                       right=f'[!CommandMeasure Script "CycleNoteColor({slot})"]'))
        out.append(string(f"MeterNoteDel{slot}", x + 106, y + 8, "×",
                          "Fredoka", 11, MUTE, "CenterCenter",
                          action=f'[!CommandMeasure Script "DeleteNote({slot})"]',
                          tooltip="Hapus catatan", hidden=True))
        out.append(hit(f"MeterNoteDelHit{slot}", x + 98, y + 1, 20, 20,
                       f'[!CommandMeasure Script "DeleteNote({slot})"]',
                       "Hapus catatan"))
    out.append(string("MeterAddBookText", 646, 815, "+ buku",
                      "Fredoka SemiBold", 9.5, PURPLE, "CenterCenter"))
    out.append(hit("MeterAddBookHit", 590, 793, 112, 45,
                   '[!CommandMeasure Script "AddBook()"]',
                   "Tambah buku catatan"))
    out.append(string("MeterAddStickyText", 646, 875, "+ sticky",
                      "Fredoka SemiBold", 9.5, PURPLE, "CenterCenter"))
    out.append(hit("MeterAddStickyHit", 590, 853, 112, 45,
                   '[!CommandMeasure Script "AddSticky()"]',
                   "Tambah catatan tempel"))
    out.append("")

    # ---------------------------------------------------------------- pemilih jam
    out.append(header("pemilih jam (overlay)"))
    out.append(shape("MeterTimeDismiss", 0, 0,
                     "Rectangle 0,0,1920,1080,0 | Fill Color 0,0,0,0 | StrokeWidth 0",
                     action='[!CommandMeasure Script "CloseTimePicker()"]',
                     hidden=True, group="TimePicker"))
    out.append(shape("MeterTimePanel", 1470, 112,
                     "Rectangle 0,0,350,266,16 | Fill Color 255,253,250,255 | "
                     "StrokeWidth 2 | Stroke Color 124,92,224,255",
                     hidden=True, group="TimePicker"))
    out.append(string("MeterTimeTitle", 1487, 124, "pilih jam",
                      "Fredoka Bold", 12, INK, hidden=True, group="TimePicker"))
    out.append(string("MeterTimePreview", 1786, 132, "12:30",
                      "Fredoka Bold", 13, PURPLE, "CenterCenter",
                      hidden=True, group="TimePicker"))
    for h in range(24):
        x = 1487 + (h % 8) * 40
        y = 148 + (h // 8) * 31
        out.append(shape(f"MeterTimeHourBg{h}", x, y,
                         "Rectangle 0,0,37,28,7 | Fill Color 255,253,250,255 | "
                         "StrokeWidth 0",
                         action=f'[!CommandMeasure Script "PickHour({h})"]',
                         tooltip=f"Jam {h:02d}", hidden=True, group="TimePicker"))
        out.append(string(f"MeterTimeHourText{h}", x + 18.5, y + 14, f"{h:02d}",
                          "Fredoka SemiBold", 9, INK, "CenterCenter",
                          hidden=True, group="TimePicker"))
    out.append(string("MeterTimeMinLabel", 1487, 246, "menit",
                      "Fredoka", 9, MUTE, hidden=True, group="TimePicker"))
    for i in range(12):
        m = i * 5
        x = 1527 + (i % 6) * 40
        y = 264 + (i // 6) * 31
        out.append(shape(f"MeterTimeMinBg{i}", x, y,
                         "Rectangle 0,0,37,28,7 | Fill Color 255,253,250,255 | "
                         "StrokeWidth 0",
                         action=f'[!CommandMeasure Script "PickMinute({m})"]',
                         tooltip=f"Menit {m:02d}", hidden=True, group="TimePicker"))
        out.append(string(f"MeterTimeMinText{i}", x + 18.5, y + 14, f"{m:02d}",
                          "Fredoka SemiBold", 9, INK, "CenterCenter",
                          hidden=True, group="TimePicker"))
    out.append(shape("MeterTimeOkBg", 1487, 333,
                     "Rectangle 0,0,150,32,9 | Fill Color 124,92,224,255 | "
                     "StrokeWidth 0",
                     action='[!CommandMeasure Script "ConfirmTime()"]',
                     hidden=True, group="TimePicker"))
    out.append(string("MeterTimeOkText", 1562, 349, "simpan",
                      "Fredoka SemiBold", 9.5, WHITE, "CenterCenter",
                      hidden=True, group="TimePicker"))
    out.append(shape("MeterTimeCancelBg", 1657, 333,
                     "Rectangle 0,0,150,32,9 | Fill Color 255,253,250,255 | "
                     "StrokeWidth 2 | Stroke Color 196,178,240,255",
                     action='[!CommandMeasure Script "CloseTimePicker()"]',
                     hidden=True, group="TimePicker"))
    out.append(string("MeterTimeCancelText", 1732, 349, "batal",
                      "Fredoka SemiBold", 9.5, PURPLE, "CenterCenter",
                      hidden=True, group="TimePicker"))
    out.append("")

    return "\n".join(out) + "\n"


def settings_ini() -> str:
    out: list[str] = []
    out.append("; BluePastel - panel pengaturan")
    out.append("")
    out.append("[Rainmeter]")
    out.append("Update=1000")
    out.append("AccurateText=1")
    out.append("MouseActionCursor=1")
    out.append("AlwaysOnTop=0")
    out.append("Draggable=0")
    out.append("DynamicWindowSize=0")
    out.append("DefaultWindowX=0")
    out.append("DefaultWindowY=0")
    out.append("OnRefreshAction=[!ZPos 0][!Draggable 0]")
    out.append("")
    out.append("[Metadata]")
    out.append("Name=BluePastel - Pengaturan")
    out.append("Author=Latief Ahmad")
    out.append("Version=1.0")
    out.append("License=CC BY-NC 4.0")
    out.append("Information=Pengaturan BluePastel.")
    out.append("")
    out.append("[Variables]")
    out.append(f"Ink={INK}")
    out.append(f"Mute={MUTE}")
    out.append(f"Purple={PURPLE}")
    out.append(f"Lavender={LAV}")
    out.append(f"Paper={WHITE}")
    out.append(f"Pale={PALE}")
    out.append("")
    out.append("[MeasureOpenData]")
    out.append("Measure=Plugin")
    out.append("Plugin=RunCommand")
    out.append("Program=explorer.exe")
    out.append('Parameter=/select,"#SETTINGSPATH#BluePastel.data.lua"')
    out.append("State=Hide")
    out.append("UpdateDivider=-1")
    out.append("")
    out.append("[MeasureIconsHide]")
    out.append("Measure=Plugin")
    out.append("Plugin=RunCommand")
    out.append("Program=powershell.exe")
    out.append('Parameter=-NoProfile -ExecutionPolicy Bypass -File "#@#Scripts\\ToggleDesktopIcons.ps1" -Hide')
    out.append("State=Hide")
    out.append("UpdateDivider=-1")
    out.append("")
    out.append("[MeasureIconsShow]")
    out.append("Measure=Plugin")
    out.append("Plugin=RunCommand")
    out.append("Program=powershell.exe")
    out.append('Parameter=-NoProfile -ExecutionPolicy Bypass -File "#@#Scripts\\ToggleDesktopIcons.ps1" -Show')
    out.append("State=Hide")
    out.append("UpdateDivider=-1")
    out.append("")
    out.append("[MeasureTaskbarStatus]")
    out.append("Measure=Plugin")
    out.append("Plugin=RunCommand")
    out.append("Program=powershell.exe")
    out.append('Parameter=-NoProfile -ExecutionPolicy Bypass -File "#@#Scripts\\AturTaskbar.ps1" -Status -StatusFile "#SETTINGSPATH#BluePastel.taskbar"')
    out.append("State=Hide")
    out.append("UpdateDivider=-1")
    out.append('FinishAction=[!CommandMeasure Script "TaskbarStatus()"]')
    out.append("")
    out.append("[MeasureTaskbarAuto]")
    out.append("Measure=Plugin")
    out.append("Plugin=RunCommand")
    out.append("Program=powershell.exe")
    out.append('Parameter=-NoProfile -ExecutionPolicy Bypass -File "#@#Scripts\\AturTaskbar.ps1" -AutoHide')
    out.append("State=Hide")
    out.append("UpdateDivider=-1")
    out.append('FinishAction=[!CommandMeasure MeasureTaskbarStatus "Run"]')
    out.append("")
    out.append("[MeasureTaskbarShow]")
    out.append("Measure=Plugin")
    out.append("Plugin=RunCommand")
    out.append("Program=powershell.exe")
    out.append('Parameter=-NoProfile -ExecutionPolicy Bypass -File "#@#Scripts\\AturTaskbar.ps1" -Show')
    out.append("State=Hide")
    out.append("UpdateDivider=-1")
    out.append('FinishAction=[!CommandMeasure MeasureTaskbarStatus "Run"]')
    out.append("")
    out.append("[MeasureHelp]")
    out.append("Measure=Plugin")
    out.append("Plugin=RunCommand")
    out.append("Program=powershell.exe")
    out.append('Parameter=-NoProfile -ExecutionPolicy Bypass -File "#@#Scripts\\BukaPanduan.ps1" -Path "#@#Panduan.txt"')
    out.append("State=Hide")
    out.append("UpdateDivider=-1")
    out.append('FinishAction=[!DeactivateConfig "BluePastel\\Pengaturan"]')
    out.append("")
    out.append("[MeasureInput]")
    out.append("Measure=Plugin")
    out.append("Plugin=InputText.dll")
    out.append("X=72")
    out.append("Y=160")
    out.append("W=476")
    out.append("H=28")
    out.append("FontFace=Fredoka")
    out.append("FontSize=10.5")
    out.append(f"FontColor={INK}")
    out.append(f"SolidColor={WHITE}")
    out.append(f"BorderColor={PURPLE}")
    out.append("AntiAlias=1")
    out.append("FocusDismiss=1")
    out.append("InputLimit=0")
    out.append("UpdateDivider=-1")
    out.append("Command1=[]$UserInput$")
    out.append('Command2=[!CommandMeasure Script "CommitField()"]')
    out.append('OnDismissAction=[!CommandMeasure Script "CancelField()"]')
    out.append("")
    out.append("[Script]")
    out.append("Measure=Script")
    out.append("ScriptFile=#@#Lua\\pengaturan.lua")
    out.append("")
    out.append("[MeterPanel]")
    out.append("Meter=Shape")
    out.append("Shape=Rectangle 0,0,620,880,26 | Fill Color 247,240,255,255 | "
               "StrokeWidth 3 | Stroke Color 196,178,240,255")
    out.append("X=0")
    out.append("Y=0")
    out.append("AntiAlias=1")
    out.append("")
    out.append(string("MeterTitle", 40, 28, "Pengaturan", "Fredoka Bold", 24, PURPLE))
    out.append(string("MeterSubtitle", 42, 62, "BluePastel", "Fredoka", 10, MUTE))
    out.append(string("MeterClose", 570, 34, "×", "Fredoka", 20, MUTE, "CenterCenter",
                      action='[!CommandMeasure Script "ClosePanel()"]',
                      tooltip="Tutup Pengaturan"))
    out.append(hit("MeterCloseHit", 552, 20, 48, 40,
                   '[!CommandMeasure Script "ClosePanel()"]', "Tutup Pengaturan"))
    out.append("")

    # kartu 1 - sapaan
    out.append(shape("MeterCard1", 40, 90,
                     "Rectangle 0,0,540,240,18 | Fill Color 255,253,250,255 | "
                     "StrokeWidth 2 | Stroke Color 220,210,240,255"))
    out.append(string("MeterCard1Title", 60, 105, "Sapaan", "Fredoka Bold", 15, INK))
    out.append(string("MeterNameLabel", 60, 134, "Nama Panggilan", "Fredoka", 9.5, MUTE))
    out.append(shape("MeterNameBg", 60, 152,
                     "Rectangle 0,0,500,36,10 | Fill Color 255,253,250,255 | "
                     "StrokeWidth 2 | Stroke Color 220,210,240,255"))
    out.append(string("MeterNameValue", 72, 160, "", "Fredoka SemiBold", 10.5, INK,
                      "LeftTop", w=476, h=22))
    out.append(hit("MeterNameHit", 60, 152, 500, 36,
                   '[!CommandMeasure Script "EditName()"]', "Ubah Nama"))
    out.append(string("MeterGreetLabel", 60, 199, "Sapaan", "Fredoka", 9.5, MUTE))
    chips = [("auto", "Auto"), ("pagi", "Pagi"), ("siang", "Siang"),
             ("sore", "Sore"), ("malam", "Malam"), ("custom", "Custom")]
    for i, (key, label) in enumerate(chips):
        x = 60 + i * 82
        out.append(shape(f"MeterGreet{key.capitalize()}Bg", x, 216,
                         "Rectangle 0,0,78,30,8 | Fill Color 255,253,250,255 | "
                         "StrokeWidth 2 | Stroke Color 196,178,240,255",
                         action=f'[!CommandMeasure Script "SetGreeting(\'{key}\')"]',
                         tooltip=label))
        out.append(string(f"MeterGreet{key.capitalize()}Text", x + 39, 231, label,
                          "Fredoka SemiBold", 8.5, INK, "CenterCenter"))
        out.append(hit(f"MeterGreet{key.capitalize()}Hit", x, 216, 78, 30,
                       f'[!CommandMeasure Script "SetGreeting(\'{key}\')"]', label))
    out.append(shape("MeterCustomBg", 60, 258,
                     "Rectangle 0,0,500,36,10 | Fill Color 255,253,250,255 | "
                     "StrokeWidth 2 | Stroke Color 220,210,240,255"))
    out.append(string("MeterCustomValue", 72, 266, "", "Fredoka", 10, INK,
                      "LeftTop", w=476, h=22))
    out.append(hit("MeterCustomHit", 60, 258, 500, 36,
                   '[!CommandMeasure Script "EditGreeting()"]',
                   "Ubah Sapaan Custom"))
    out.append(string("MeterGreetInfo", 60, 302, "", "Fredoka", 9, MUTE,
                      "LeftTop", w=500, h=18, clip=1))
    out.append("")

    # kartu 2 - tampilan
    out.append(shape("MeterCard2", 40, 345,
                     "Rectangle 0,0,540,190,18 | Fill Color 255,253,250,255 | "
                     "StrokeWidth 2 | Stroke Color 220,210,240,255"))
    out.append(string("MeterCard2Title", 60, 360, "Tampilan", "Fredoka Bold", 15, INK))
    out.append(shape("MeterMonitorBg", 60, 382,
                     "Rectangle 0,0,500,38,10 | Fill Color 232,223,255,255 | "
                     "StrokeWidth 2 | Stroke Color 196,178,240,255"))
    out.append(string("MeterMonitorValue", 72, 391, "", "Fredoka SemiBold", 10.5,
                      PURPLE, "LeftTop", w=476, h=22))
    out.append(hit("MeterMonitorHit", 60, 382, 500, 38,
                   '[!CommandMeasure Script "PindahLayar()"]',
                   "Pindah Ke Monitor Berikutnya"))
    out.append(shape("MeterTaskbarBg", 60, 432,
                     "Rectangle 0,0,240,38,10 | Fill Color 255,253,250,255 | "
                     "StrokeWidth 2 | Stroke Color 196,178,240,255"))
    out.append(string("MeterTaskbarText", 180, 451, "", "Fredoka SemiBold", 9.5,
                      INK, "CenterCenter"))
    out.append(hit("MeterTaskbarHit", 60, 432, 240, 38,
                   '[!CommandMeasure Script "ToggleTaskbar()"]', "Atur Taskbar"))
    out.append(shape("MeterIconsBg", 320, 432,
                     "Rectangle 0,0,240,38,10 | Fill Color 255,253,250,255 | "
                     "StrokeWidth 2 | Stroke Color 196,178,240,255"))
    out.append(string("MeterIconsText", 440, 451, "", "Fredoka SemiBold", 9.5,
                      INK, "CenterCenter"))
    out.append(hit("MeterIconsHit", 320, 432, 240, 38,
                   '[!CommandMeasure Script "ToggleIcons()"]', "Atur Ikon Desktop"))
    out.append(string("MeterDisplayInfo", 60, 482,
                      "Papan Selalu Di Lapisan Desktop; Taskbar Tetap Terlihat.",
                      "Fredoka", 9, MUTE, "LeftTop", w=500, h=18, clip=1))
    out.append("")

    # kartu 3 - fokus & hewan
    out.append(shape("MeterCard3", 40, 550,
                     "Rectangle 0,0,540,182,18 | Fill Color 255,253,250,255 | "
                     "StrokeWidth 2 | Stroke Color 220,210,240,255"))
    out.append(string("MeterCard3Title", 60, 565, "Fokus & Hewan",
                      "Fredoka Bold", 15, INK))
    out.append(string("MeterFocusLabel", 60, 598, "Durasi Fokus",
                      "Fredoka", 9.5, MUTE))
    out.append(shape("MeterFocusMinusBg", 180, 588,
                     "Rectangle 0,0,36,32,9 | Fill Color 255,253,250,255 | "
                     "StrokeWidth 2 | Stroke Color 196,178,240,255",
                     action='[!CommandMeasure Script "ChangeFocus(-5)"]',
                     tooltip="Kurangi 5 Menit"))
    out.append(string("MeterFocusMinus", 198, 604, "−", "Fredoka Bold", 14,
                      PURPLE, "CenterCenter"))
    out.append(string("MeterFocusValue", 280, 604, "", "Fredoka Bold", 11,
                      INK, "CenterCenter"))
    out.append(shape("MeterFocusPlusBg", 344, 588,
                     "Rectangle 0,0,36,32,9 | Fill Color 255,253,250,255 | "
                     "StrokeWidth 2 | Stroke Color 196,178,240,255",
                     action='[!CommandMeasure Script "ChangeFocus(5)"]',
                     tooltip="Tambah 5 Menit"))
    out.append(string("MeterFocusPlus", 362, 604, "+", "Fredoka Bold", 14,
                      PURPLE, "CenterCenter"))
    out.append(string("MeterPetLabel", 60, 634, "Hewan", "Fredoka", 9.5, MUTE))
    pets = [("kucing", "Calico"), ("rubah", "Kitsune"), ("bebek", "Bebek"),
            ("capybara", "Capybara"), ("ayam", "Ayam"), ("hamster", "Hamster"),
            ("domba", "Domba")]
    for i, (key, label) in enumerate(pets):
        x = 60 + (i % 4) * 127
        y = 650 + (i // 4) * 38
        out.append(shape(f"MeterPet{key.capitalize()}Bg", x, y,
                         "Rectangle 0,0,118,34,9 | Fill Color 255,253,250,255 | "
                         "StrokeWidth 2 | Stroke Color 196,178,240,255",
                         action=f'[!CommandMeasure Script "SetPet(\'{key}\')"]',
                         tooltip=label))
        out.append(string(f"MeterPet{key.capitalize()}Text", x + 59, y + 17, label,
                          "Fredoka SemiBold", 9.5, INK, "CenterCenter"))
        out.append(hit(f"MeterPet{key.capitalize()}Hit", x, y, 118, 34,
                       f'[!CommandMeasure Script "SetPet(\'{key}\')"]', label))
    out.append("")

    # data
    out.append(shape("MeterDataBg", 60, 744,
                     "Rectangle 0,0,160,38,10 | Fill Color 255,253,250,255 | "
                     "StrokeWidth 2 | Stroke Color 196,178,240,255"))
    out.append(string("MeterDataText", 140, 763, "Buka Data", "Fredoka SemiBold",
                      9.5, INK, "CenterCenter"))
    out.append(hit("MeterDataHit", 60, 744, 160, 38,
                   '[!CommandMeasure Script "OpenData()"]', "Buka Folder Data"))
    out.append(shape("MeterResetBg", 230, 744,
                     "Rectangle 0,0,160,38,10 | Fill Color 255,253,250,255 | "
                     "StrokeWidth 2 | Stroke Color 196,178,240,255"))
    out.append(string("MeterResetText", 310, 763, "Reset Data", "Fredoka SemiBold",
                      9.5, INK, "CenterCenter"))
    out.append(hit("MeterResetHit", 230, 744, 160, 38,
                   '[!CommandMeasure Script "ResetData()"]', "Reset Data Contoh"))
    out.append(shape("MeterHelpBg", 400, 744,
                     "Rectangle 0,0,160,38,10 | Fill Color 255,253,250,255 | "
                     "StrokeWidth 2 | Stroke Color 196,178,240,255"))
    out.append(string("MeterHelpText", 480, 763, "Panduan", "Fredoka SemiBold",
                      9.5, INK, "CenterCenter"))
    out.append(hit("MeterHelpHit", 400, 744, 160, 38,
                   '[!CommandMeasure Script "OpenHelp()"]', "Buka Panduan"))
    out.append(string("MeterStatus", 60, 791, "", "Fredoka", 9, MUTE,
                      "LeftTop", w=500, h=18, clip=1))
    out.append("")
    out.append(shape("MeterDoneBg", 60, 806,
                     "Rectangle 0,0,500,48,12 | Fill Color 124,92,224,255 | "
                     "StrokeWidth 0"))
    out.append(string("MeterDoneText", 310, 830, "Selesai", "Fredoka Bold", 13,
                      WHITE, "CenterCenter"))
    out.append(hit("MeterDoneHit", 60, 806, 500, 48,
                   '[!CommandMeasure Script "ClosePanel()"]', "Tutup Pengaturan"))
    out.append("")

    return "\n".join(out) + "\n"


def pet_ini() -> str:
    out: list[str] = []
    out.append("; BluePastel - hewan peliharaan")
    out.append("")
    out.append("[Rainmeter]")
    out.append("Update=167")
    out.append("AccurateText=1")
    out.append("MouseActionCursor=0")
    out.append("AlwaysOnTop=0")
    out.append("Draggable=0")
    out.append("DynamicWindowSize=0")
    out.append("DefaultWindowX=180")
    out.append("DefaultWindowY=315")
    out.append("OnRefreshAction=[!ZPos 0][!Draggable 0][!ClickThrough 1]")
    out.append("ClickThrough=1")
    out.append("")
    out.append("[Metadata]")
    out.append("Name=BluePastel - Hewan")
    out.append("Author=Latief Ahmad")
    out.append("Version=1.0")
    out.append("License=CC BY-NC 4.0")
    out.append("Information=Calico, Kitsune, Bebek, Capybara, Ayam, Hamster, atau Domba di atas rak BluePastel.")
    out.append("")
    out.append("[Variables]")
    out.append("CatX=0")
    out.append("Pet=kucing")
    out.append("Sprite=kucing-walk-1-kanan")
    out.append("")
    out.append("[Script]")
    out.append("Measure=Script")
    out.append("ScriptFile=#@#Lua\\kucing.lua")
    out.append("")
    out.append("; Kanvas transparan menentukan ukuran pita hewan.")
    out.append("[MeterStage]")
    out.append("Meter=Shape")
    out.append("Shape=Rectangle 0,0,243,50,0 | Fill Color 0,0,0,0 | StrokeWidth 0")
    out.append("X=0")
    out.append("Y=0")
    out.append("AntiAlias=1")
    out.append("")
    out.append("[MeterPet]")
    out.append("Meter=Image")
    out.append("ImageName=#@#Images\\Cat\\#Sprite#.png")
    out.append("X=#CatX#")
    out.append("Y=0")
    out.append("W=72")
    out.append("H=50")
    out.append("AntiAlias=0")
    out.append("DynamicVariables=1")
    out.append("")
    return "\n".join(out) + "\n"


def write_utf16(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-16")


def main() -> None:
    write_utf16(SKIN / "BluePastel.ini", main_ini())
    write_utf16(SKIN / "Pengaturan" / "Pengaturan.ini", settings_ini())
    write_utf16(SKIN / "Hewan" / "Hewan.ini", pet_ini())
    print("wrote", SKIN / "BluePastel.ini")
    print("wrote", SKIN / "Pengaturan" / "Pengaturan.ini")
    print("wrote", SKIN / "Hewan" / "Hewan.ini")


if __name__ == "__main__":
    main()
