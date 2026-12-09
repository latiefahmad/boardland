"""Membuat config overlay Jurnal untuk Classic Board.

Overlay memakai kanvas 1920x1050 yang sama dengan papan supaya zoom dan
posisinya mengikuti monitor yang sama. Latar dua halaman digambar oleh
make_assets.py; skrip ini menambahkan teks, tombol, dan area klik.

Jalankan dari akar repo:
    py ClassicBoard/source/scripts/make_jurnal.py
"""

from __future__ import annotations

from pathlib import Path

from layout import (
    BASE_H, BASE_W, JRN_OV_CAL_HEAD_Y, JRN_OV_CAL_ROW_H, JRN_OV_CAL_TOP,
    JRN_OV_CAL_W, JRN_OV_CAL_X, JRN_OV_CLOSE, JRN_OV_DATE, JRN_OV_GRAT_HITS,
    JRN_OV_GRAT_LINES, JRN_OV_GRAT_Q, JRN_OV_GRAT_W, JRN_OV_GRAT_X,
    JRN_OV_LEFT, JRN_OV_MOOD_CENTERS, JRN_OV_MOOD_LABEL_Y,
    JRN_OV_MOOD_Q, JRN_OV_MOOD_SIZE, JRN_OV_MOOD_TOP, JRN_OV_NEXT,
    JRN_OV_PANEL, JRN_OV_PREV, JRN_OV_RIGHT, JRN_OV_STORY_H,
    JRN_OV_STORY_TITLE, JRN_OV_STORY_TOP, JRN_OV_STORY_W, JRN_OV_WEEK,
    JRN_OV_WORD,
)

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "skin" / "Jurnal" / "Jurnal.ini"

FREDOKA = "Fredoka"
FREDOKA_SB = "Fredoka SemiBold"
FREDOKA_B = "Fredoka Bold"
CHEWY = "Chewy"

INK = "62,44,36,255"
INK_SOFT = "118,92,77,255"
MUTED = "158,134,118,255"
OUTLINE = "196,184,172,255"
RED = "224,91,75,255"
CREAM = "255,251,245,255"
EDGE = "243,225,209,255"

MOODS = (
    ("gembira", "Gembira"),
    ("baik", "Baik"),
    ("biasa", "Biasa"),
    ("sedih", "Sedih"),
    ("tertekan", "Tertekan"),
)
CAL_HEADS = ("Sen", "Sel", "Rab", "Kam", "Jum", "Sab", "Min")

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
    action: str | None = None,
    tooltip: str | None = None,
    hidden: bool = False,
) -> None:
    section(name)
    a("Meter=String")
    opt("X", f"{x:g}")
    opt("Y", f"{y:g}")
    opt("StringAlign", align)
    opt("FontFace", font)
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
    if tooltip:
        opt("ToolTipText", tooltip)
    if action:
        opt("LeftMouseUpAction", action)
    opt("UpdateDivider", -1)


def shape(
    name: str,
    spec: str,
    x: float,
    y: float,
    *,
    action: str | None = None,
    tooltip: str | None = None,
    hidden: bool = False,
) -> None:
    section(name)
    a("Meter=Shape")
    opt("Shape", spec)
    opt("X", f"{x:g}")
    opt("Y", f"{y:g}")
    a("AntiAlias=1")
    if hidden:
        opt("Hidden", 1)
    if tooltip:
        opt("ToolTipText", tooltip)
    if action:
        opt("LeftMouseUpAction", action)
    opt("UpdateDivider", -1)


def image(
    name: str,
    path: str,
    x: float,
    y: float,
    w: float,
    h: float,
    *,
    action: str | None = None,
    tooltip: str | None = None,
) -> None:
    section(name)
    a("Meter=Image")
    opt("ImageName", path)
    opt("X", f"{x:g}")
    opt("Y", f"{y:g}")
    opt("W", f"{w:g}")
    opt("H", f"{h:g}")
    a("AntiAlias=1")
    if tooltip:
        opt("ToolTipText", tooltip)
    if action:
        opt("LeftMouseUpAction", action)
    opt("UpdateDivider", -1)


def main() -> None:
    section("Rainmeter")
    opt("Update", 1000)
    opt("AccurateText", 1)
    opt("AlwaysOnTop", 1)
    opt("Draggable", 0)
    opt("DynamicWindowSize", 0)
    opt("MouseActionCursor", 1)
    opt("DefaultWindowX", 0)
    opt("DefaultWindowY", 0)
    opt("OnRefreshAction", "[!ZPos 1][!Draggable 0]")

    section("Metadata")
    opt("Name", "Jurnal")
    opt("Author", "Latief Ahmad")
    opt("Version", "1.0.0")
    opt(
        "Information",
        "Jurnal harian Classic Board dengan suasana hati, rasa syukur, "
        "cerita, dan kalender.",
    )

    section("Variables")
    opt("Ink", INK)
    opt("InkSoft", INK_SOFT)
    opt("Mute", MUTED)
    opt("Paper", CREAM)
    opt("Red", RED)

    section("MeasureInput")
    a("Measure=Plugin")
    a("Plugin=InputText.dll")
    opt("X", JRN_OV_RIGHT)
    opt("Y", JRN_OV_STORY_TOP)
    opt("W", JRN_OV_STORY_W)
    opt("H", 42)
    opt("FontFace", FREDOKA_SB)
    opt("FontSize", 14)
    opt("FontColor", INK)
    opt("SolidColor", CREAM)
    opt("BorderColor", RED)
    a("AntiAlias=1")
    a("FocusDismiss=1")
    a("InputLimit=0")
    a("UpdateDivider=-1")
    a("Command1=[]$UserInput$")
    a('Command2=[!CommandMeasure Script "CommitInput()"]')
    a('OnDismissAction=[!CommandMeasure Script "CancelInput()"]')

    section("Script")
    a("Measure=Script")
    a(r"ScriptFile=#@#Lua\jurnal.lua")
    a("UpdateDivider=1")

    section("MeterJBackdrop")
    a("Meter=Image")
    a(r"ImageName=#@#Images\jurnal.png")
    opt("X", 0)
    opt("Y", 0)
    opt("W", BASE_W)
    opt("H", BASE_H)
    a("AntiAlias=1")

    # Klik di luar panel menutup jurnal. Empat persegi mengelilingi panel.
    px, py, pw, ph = JRN_OV_PANEL
    section("MeterJBackdropHit")
    a("Meter=Shape")
    a(
        "Shape=Rectangle 0,0,1920,"
        f"{py:g},0 | Fill Color 0,0,0,1 | StrokeWidth 0"
    )
    a(
        "Shape2=Rectangle 0,"
        f"{py + ph:g},1920,{BASE_H - py - ph:g},0 | "
        "Fill Color 0,0,0,1 | StrokeWidth 0"
    )
    a(
        "Shape3=Rectangle 0,"
        f"{py:g},{px:g},{ph:g},0 | Fill Color 0,0,0,1 | StrokeWidth 0"
    )
    a(
        "Shape4=Rectangle "
        f"{px + pw:g},{py:g},{BASE_W - px - pw:g},{ph:g},0 | "
        "Fill Color 0,0,0,1 | StrokeWidth 0"
    )
    opt("X", 0)
    opt("Y", 0)
    a("AntiAlias=1")
    a('LeftMouseUpAction=[!CommandMeasure Script "CloseJournal()"]')
    opt("UpdateDivider", -1)

    string("MeterJDate", JRN_OV_DATE[0], JRN_OV_DATE[1], "",
           font=CHEWY, size=30, color=RED)
    string("MeterJWeek", JRN_OV_WEEK[0], JRN_OV_WEEK[1], "",
           font=FREDOKA_B, size=11, color=MUTED)

    string("MeterJMoodQ", JRN_OV_MOOD_Q[0], JRN_OV_MOOD_Q[1],
           "Bagaimana perasaanmu hari ini?", font=FREDOKA_B, size=12,
           color=INK)
    for i, (key, label) in enumerate(MOODS, 1):
        cx = JRN_OV_MOOD_CENTERS[i - 1]
        image(
            f"MeterJMood{i}",
            rf"#@#Images\Mood\{key}.png",
            cx - JRN_OV_MOOD_SIZE / 2,
            JRN_OV_MOOD_TOP,
            JRN_OV_MOOD_SIZE,
            JRN_OV_MOOD_SIZE,
            action=f'[!CommandMeasure Script "SetMood({i - 1})"]',
            tooltip=f"Suasana {label}",
        )
        string(
            f"MeterJMoodLabel{i}", cx, JRN_OV_MOOD_LABEL_Y, label,
            font=FREDOKA_B, size=9.9, color=MUTED,
            align="CenterTop", width=90,
            action=f'[!CommandMeasure Script "SetMood({i - 1})"]',
        )
    shape(
        "MeterJMoodRing",
        "Ellipse 31,31,31 | Fill Color 0,0,0,0 | StrokeWidth 2.6 | "
        "Stroke Color 62,44,36,255",
        0, 0, hidden=True,
    )

    string("MeterJGratQ", JRN_OV_GRAT_Q[0], JRN_OV_GRAT_Q[1],
           "Aku bersyukur untuk...", font=FREDOKA_B, size=12, color=INK)
    for i in range(3):
        line_y = JRN_OV_GRAT_LINES[i]
        string(
            f"MeterJGrat{i + 1}", JRN_OV_GRAT_X, line_y, "",
            font=FREDOKA_SB, size=13.5, color=INK,
            width=JRN_OV_GRAT_W, height=26, clip=1,
        )
        string(
            f"MeterJGratNum{i + 1}", 420, line_y, f"{i + 1}.",
            font=FREDOKA_B, size=12, color=RED,
        )
        hit_y = JRN_OV_GRAT_HITS[i]
        shape(
            f"MeterJGratHit{i + 1}",
            f"Rectangle 0,0,{JRN_OV_GRAT_W + 8:g},32,0 | "
            "Fill Color 0,0,0,1 | StrokeWidth 0",
            448, hit_y,
            action=f'[!CommandMeasure Script "OpenGrat({i + 1})"]',
            tooltip="Tulis hal yang kamu syukuri (Enter untuk simpan)",
        )

    string("MeterJMH", 420, 630, "", font=FREDOKA_B, size=13, color=INK)

    cell_w = JRN_OV_CAL_W / 7
    for i, head in enumerate(CAL_HEADS):
        string(
            f"MeterJCalHead{i + 1}",
            JRN_OV_CAL_X + cell_w * (i + 0.5),
            JRN_OV_CAL_HEAD_Y,
            head,
            font=FREDOKA_B, size=9, color=MUTED,
            align="CenterCenter",
        )
    for i in range(1, 43):
        row = (i - 1) // 7
        col = (i - 1) % 7
        cx = JRN_OV_CAL_X + cell_w * (col + 0.5)
        top = JRN_OV_CAL_TOP + JRN_OV_CAL_ROW_H * row
        cy = top + JRN_OV_CAL_ROW_H / 2
        shape(
            f"MeterJCalBg{i}",
            "Ellipse 12.5,12.5,12.5 | Fill Color 224,91,75,255 | "
            "StrokeWidth 2.4 | Stroke Color 62,44,36,255",
            cx - 12.5, cy - 12.5, hidden=True,
        )
        string(
            f"MeterJCalDay{i}", cx, cy, "",
            font=FREDOKA_B, size=11.7, color=INK,
            align="CenterCenter",
        )
        shape(
            f"MeterJCalDot{i}",
            "Ellipse 2,2,2 | Fill Color 224,91,75,255 | StrokeWidth 0",
            cx - 2, top + 22, hidden=True,
        )
        shape(
            f"MeterJCalHit{i}",
            f"Rectangle 0,0,{cell_w:g},{JRN_OV_CAL_ROW_H:g},0 | "
            "Fill Color 0,0,0,1 | StrokeWidth 0",
            JRN_OV_CAL_X + cell_w * col, top,
            action=f'[!CommandMeasure Script "SelectJCal({i})"]',
            tooltip="Pilih tanggal",
        )

    string("MeterJStoryTitle", JRN_OV_STORY_TITLE[0],
           JRN_OV_STORY_TITLE[1], "Cerita hari ini",
           font=CHEWY, size=26, color=RED)
    string("MeterJStory", JRN_OV_RIGHT, JRN_OV_STORY_TOP, "",
           font=FREDOKA_SB, size=14, color=INK,
           width=JRN_OV_STORY_W, height=JRN_OV_STORY_H, clip=2)
    string("MeterJStoryHint", JRN_OV_RIGHT, JRN_OV_STORY_TOP + 6,
           "Tulis apa saja yang terjadi hari ini.",
           font=FREDOKA_SB, size=13, color=OUTLINE)
    shape(
        "MeterJStoryHit",
        f"Rectangle 0,0,{JRN_OV_STORY_W:g},{JRN_OV_STORY_H:g},0 | "
        "Fill Color 0,0,0,1 | StrokeWidth 0",
        JRN_OV_RIGHT, JRN_OV_STORY_TOP,
        action='[!CommandMeasure Script "OpenStory()"]',
        tooltip="Tulis cerita hari ini (Enter untuk simpan)",
    )
    string("MeterJWordCount", JRN_OV_WORD[0], JRN_OV_WORD[1], "",
           font=FREDOKA_SB, size=10.5, color=MUTED,
           align="CenterCenter")

    for name, box, action, tooltip in (
        ("Prev", JRN_OV_PREV, "PrevDay()", "Hari sebelumnya"),
        ("Next", JRN_OV_NEXT, "NextDay()", "Hari berikutnya"),
    ):
        x, y, w, h = box
        label = "‹ Kemarin" if name == "Prev" else "Besok ›"
        string(f"MeterJ{name}Label", x + w / 2, y + h / 2, label,
               font=FREDOKA_B, size=11.5, color=INK,
               align="CenterCenter")
        shape(
            f"MeterJ{name}Hit",
            f"Rectangle 0,0,{w:g},{h:g},0 | Fill Color 0,0,0,1 | "
            "StrokeWidth 0",
            x, y,
            action=f'[!CommandMeasure Script "{action}"]',
            tooltip=tooltip,
        )

    cx, cy, radius = JRN_OV_CLOSE
    size = radius * 2 + 8
    shape(
        "MeterJCloseHit",
        f"Rectangle 0,0,{size:g},{size:g},0 | Fill Color 0,0,0,1 | "
        "StrokeWidth 0",
        cx - size / 2, cy - size / 2,
        action='[!CommandMeasure Script "CloseJournal()"]',
        tooltip="Tutup jurnal",
    )

    text = "\n".join(PARTS).rstrip() + "\n"
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_bytes(b"\xff\xfe" + text.encode("utf-16-le"))
    print(f"Jurnal.ini: {OUT} ({OUT.stat().st_size} byte, {len(PARTS)} baris)")


if __name__ == "__main__":
    main()
