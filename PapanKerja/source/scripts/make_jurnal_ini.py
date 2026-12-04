"""Generate the Jurnal overlay skin for Papan Kerja (1920x1080)."""
from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / "skin" / "Jurnal" / "Jurnal.ini"
OUT.parent.mkdir(parents=True, exist_ok=True)

# Geometry measured from @Resources\Images\jurnal.png (1920x1080).
PAGE_L_X = 424.0
DATE_Y = 228.0
WEEK_Y = 272.0
FACE_TOP = 372.0
FACE_SIZE = 50.4
FACE_PITCH = 64.8
FACE_CX0 = 451.4
FACE_LABEL_Y = 426.0
GRAT_X = 456.0
GRAT_W = 460.0
GRAT_LINES = [526.5, 567.5, 608.5]
MONTH_Y = 638.0
CAL_X = 424.0
CAL_Y = 664.0
CAL_W = 496.0
CAL_H = 186.0
CAL_HEAD_H = 18.0
CAL_ROWS = 6
CAL_CELL_W = CAL_W / 7.0
CAL_ROW_H = (CAL_H - CAL_HEAD_H) / CAL_ROWS
STORY_X = 991.0
STORY_Y = 292.0
STORY_W = 505.0
STORY_H = 440.0
FOOT_Y = 798.0
PREV_X = 990.0
PREV_W = 94.0
NEXT_X = 1415.0
NEXT_W = 80.0
FOOT_H = 37.0
WC_X = 1242.0
WC_Y = 817.0
CLOSE_CX = 1534.0
CLOSE_CY = 202.0
CLOSE_SIZE = 45.0

INK = "42,29,20,255"
MUTE = "122,106,92,255"
PAPER = "255,250,240,255"
RED = "224,67,58,255"
PINK = "251,184,204,255"
OUT_MONTH = "196,184,172,255"

HEADER = ["; Jurnal - Papan Kerja", "; Overlay 1920x1080, digambar di atas papan.", "",
          "[Rainmeter]", "Update=1000", "AccurateText=1", "AlwaysOnTop=1",
          "Draggable=0", "DynamicWindowSize=0", "MouseActionCursor=1",
          "OnRefreshAction=[!ZPos 1]", "",
          "[Metadata]", "Name=Jurnal", "Author=Latief Ahmad", "Version=1.0",
          "Information=Jurnal harian dengan suasana hati, rasa syukur, dan cerita.",
          "", "[Variables]", "Ink=" + INK, "Mute=" + MUTE, "Paper=" + PAPER,
          "Red=" + RED, "Pink=" + PINK, "",
          "[MeasureInput]", "Measure=Plugin", "Plugin=InputText.dll",
          "X=991", "Y=292", "W=505", "H=40", "FontFace=Fredoka SemiBold",
          "FontSize=16.3", "FontColor=42,29,20,255", "SolidColor=255,250,240,255",
          "BorderColor=42,29,20,255", "AntiAlias=1", "FocusDismiss=1",
          "InputLimit=0", "UpdateDivider=-1", "Command1=[]$UserInput$",
          'Command2=[!CommandMeasure Script "CommitInput()"]',
          'OnDismissAction=[!CommandMeasure Script "CancelInput()"]', "",
          "[Script]", "Measure=Script", "ScriptFile=#@#Lua\\jurnal.lua",
          "UpdateDivider=1", "",
          "[MeterBackdrop]", "Meter=Image", "ImageName=#@#Images\\jurnal.png",
          "X=0", "Y=0", "W=1920", "H=1080", "AntiAlias=1", "",
          "[MeterBackdropHit]", "Meter=Shape",
          "Shape=Rectangle 0,0,1920,196,0 | Fill Color 0,0,0,1 | StrokeWidth 0",
          "Shape2=Rectangle 0,883,1920,197,0 | Fill Color 0,0,0,1 | StrokeWidth 0",
          "Shape3=Rectangle 0,196,376,687,0 | Fill Color 0,0,0,1 | StrokeWidth 0",
          "Shape4=Rectangle 1545,196,375,687,0 | Fill Color 0,0,0,1 | StrokeWidth 0",
          "X=0", "Y=0", "AntiAlias=1",
          'LeftMouseUpAction=[!CommandMeasure Script "CloseJournal()"]',
          "",
          "[MeterJDate]", "Meter=String", f"X={PAGE_L_X}", f"Y={DATE_Y}",
          "StringAlign=LeftTop", "FontFace=Chewy", "FontSize=27",
          "FontColor=" + RED, "AntiAlias=1", "Text=", "",
          "[MeterJWeek]", "Meter=String", f"X={PAGE_L_X}", f"Y={WEEK_Y}",
          "StringAlign=LeftTop", "FontFace=Fredoka Bold", "FontSize=11.7",
          "FontColor=" + MUTE, "AntiAlias=1", "Text=", "",
          "[MeterJMH]", "Meter=String", f"X={PAGE_L_X}", f"Y={MONTH_Y}",
          "StringAlign=LeftTop", "FontFace=Fredoka Bold", "FontSize=12.6",
          "FontColor=" + INK, "AntiAlias=1", "Text=", "",
          "[MeterJWordCount]", "Meter=String", f"X={WC_X}", f"Y={WC_Y}",
          "StringAlign=CenterCenter", "FontFace=Fredoka SemiBold", "FontSize=10.8",
          "FontColor=" + MUTE, "AntiAlias=1", "Text=", "",
          "[MeterJStory]", "Meter=String", f"X={STORY_X}", f"Y={STORY_Y}",
          f"W={STORY_W}", f"H={STORY_H}", "StringAlign=LeftTop",
          "FontFace=Fredoka SemiBold", "FontSize=16.3", "FontColor=" + INK,
          "AntiAlias=1", "ClipString=2", "Text=", "",
          "[MeterJStoryHint]", "Meter=String", f"X={STORY_X}", f"Y={STORY_Y + 8}",
          "StringAlign=LeftTop", "FontFace=Fredoka SemiBold", "FontSize=14.4",
          "FontColor=" + OUT_MONTH, "AntiAlias=1",
          "Text=Tulis apa saja yang terjadi hari ini.", "",
          "[MeterJStoryHit]", "Meter=Shape",
          f"Shape=Rectangle 0,0,{STORY_W},{STORY_H},0 | Fill Color 0,0,0,1 | StrokeWidth 0",
          f"X={STORY_X}", f"Y={STORY_Y}", "AntiAlias=1",
          'LeftMouseUpAction=[!CommandMeasure Script "OpenStory()"]',
          "ToolTipText=Tulis cerita hari ini (Enter untuk simpan)", ""]

# Mood faces and labels.
faces = [("gembira", "Gembira"), ("baik", "Baik"), ("biasa", "Biasa"),
         ("sedih", "Sedih"), ("tertekan", "Tertekan")]
for i, (file, label) in enumerate(faces):
    cx = FACE_CX0 + i * FACE_PITCH
    img_x = cx - FACE_SIZE / 2
    HEADER += [
        f"[MeterJMood{i + 1}]", "Meter=Image",
        f"ImageName=#@#Images\\Mood\\{file}.png",
        f"X={img_x:.2f}", f"Y={FACE_TOP}", f"W={FACE_SIZE}", f"H={FACE_SIZE}",
        "AntiAlias=1", "ImageAlpha=140",
        f'LeftMouseUpAction=[!CommandMeasure Script "SetMood({i})"]',
        f"ToolTipText=Suasana {label}", "",
        f"[MeterJMoodLabel{i + 1}]", "Meter=String", f"X={cx:.2f}",
        f"Y={FACE_LABEL_Y}", "StringAlign=CenterTop", "FontFace=Fredoka Bold",
        "FontSize=9.9", "FontColor=" + MUTE, "AntiAlias=1", f"Text={label}",
        f'LeftMouseUpAction=[!CommandMeasure Script "SetMood({i})"]', "",
    ]

HEADER += ["[MeterJMoodRing]", "Meter=Shape",
           "Shape=Ellipse 29.5,29.5,29.5 | Fill Color 0,0,0,0 | StrokeWidth 2.4 | Stroke Color " + INK,
           "X=0", "Y=0", "AntiAlias=1", "Hidden=1", ""]

# Gratitude lines.
for i, line_y in enumerate(GRAT_LINES):
    top = line_y - 27.0
    HEADER += [
        f"[MeterJGrat{i + 1}]", "Meter=String", f"X={GRAT_X}",
        f"Y={line_y - 3:.2f}", "StringAlign=LeftBottom", "FontFace=Fredoka SemiBold",
        "FontSize=13.5", "FontColor=" + INK, "AntiAlias=1",
        f"W={GRAT_W}", "ClipString=1", "Text=", "",
        f"[MeterJGratHit{i + 1}]", "Meter=Shape",
        f"Shape=Rectangle 0,0,{GRAT_W},30,0 | Fill Color 0,0,0,1 | StrokeWidth 0",
        f"X={GRAT_X}", f"Y={top:.2f}", "AntiAlias=1",
        f'LeftMouseUpAction=[!CommandMeasure Script "OpenGrat({i})"]',
        "ToolTipText=Tulis hal yang kamu syukuri (Enter untuk simpan)", "",
    ]

# Mini calendar header and cells.
headers = ["SL", "RB", "KM", "JM", "SB", "MG", "SN"]
for i, h in enumerate(headers):
    cx = CAL_X + i * CAL_CELL_W + CAL_CELL_W / 2
    HEADER += [f"[MeterJCalHead{i + 1}]", "Meter=String",
               f"X={cx:.2f}", f"Y={CAL_Y + CAL_HEAD_H / 2:.2f}",
               "StringAlign=CenterCenter", "FontFace=Fredoka Bold",
               "FontSize=9", "FontColor=" + MUTE, "AntiAlias=1",
               f"Text={h}", ""]

for i in range(42):
    col = i % 7
    row = i // 7
    cx = CAL_X + col * CAL_CELL_W + CAL_CELL_W / 2
    cy = CAL_Y + CAL_HEAD_H + row * CAL_ROW_H + CAL_ROW_H / 2
    HEADER += [
        f"[MeterJCalBg{i + 1}]", "Meter=Shape",
        "Shape=Ellipse 12.5,12.5,12.5 | Fill Color " + RED +
        " | StrokeWidth 2.4 | Stroke Color " + INK,
        f"X={cx - 12.5:.2f}", f"Y={cy - 12.5:.2f}", "AntiAlias=1", "Hidden=1", "",
        f"[MeterJCalDay{i + 1}]", "Meter=String",
        f"X={cx:.2f}", f"Y={cy:.2f}", "StringAlign=CenterCenter",
        "FontFace=Fredoka Bold", "FontSize=11.7", "FontColor=" + INK,
        "AntiAlias=1", "Text=", "",
        f"[MeterJCalDot{i + 1}]", "Meter=Shape",
        "Shape=Ellipse 2,2,2 | Fill Color " + RED + " | StrokeWidth 0",
        f"X={cx - 2:.2f}", f"Y={cy + 8:.2f}", "AntiAlias=1", "Hidden=1", "",
        f"[MeterJCalHit{i + 1}]", "Meter=Shape",
        f"Shape=Rectangle 0,0,{CAL_CELL_W:.2f},{CAL_ROW_H:.2f},0 | Fill Color 0,0,0,1 | StrokeWidth 0",
        f"X={cx - CAL_CELL_W / 2:.2f}", f"Y={cy - CAL_ROW_H / 2:.2f}",
        "AntiAlias=1",
        f'LeftMouseUpAction=[!CommandMeasure Script "SelectJCal({i + 1})"]',
        "ToolTipText=Pilih tanggal", "",
    ]

# Footer buttons, close button.
HEADER += [
    "[MeterJPrevHit]", "Meter=Shape",
    f"Shape=Rectangle 0,0,{PREV_W},{FOOT_H},0 | Fill Color 0,0,0,1 | StrokeWidth 0",
    f"X={PREV_X}", f"Y={FOOT_Y}", "AntiAlias=1",
    'LeftMouseUpAction=[!CommandMeasure Script "PrevDay()"]',
    "ToolTipText=Hari sebelumnya", "",
    "[MeterJNextOff]", "Meter=Shape",
    f"Shape=Rectangle 0,0,{NEXT_W},{FOOT_H},8 | Fill Color 255,250,240,178 | StrokeWidth 0",
    f"X={NEXT_X}", f"Y={FOOT_Y}", "AntiAlias=1", "Hidden=1", "",
    "[MeterJNextHit]", "Meter=Shape",
    f"Shape=Rectangle 0,0,{NEXT_W},{FOOT_H},0 | Fill Color 0,0,0,1 | StrokeWidth 0",
    f"X={NEXT_X}", f"Y={FOOT_Y}", "AntiAlias=1",
    'LeftMouseUpAction=[!CommandMeasure Script "NextDay()"]',
    "ToolTipText=Hari berikutnya", "",
    "[MeterJCloseHit]", "Meter=Shape",
    f"Shape=Rectangle 0,0,{CLOSE_SIZE},{CLOSE_SIZE},0 | Fill Color 0,0,0,1 | StrokeWidth 0",
    f"X={CLOSE_CX - CLOSE_SIZE / 2:.2f}", f"Y={CLOSE_CY - CLOSE_SIZE / 2:.2f}",
    "AntiAlias=1",
    'LeftMouseUpAction=[!CommandMeasure Script "CloseJournal()"]',
    "",
]

OUT.write_text("\n".join(HEADER), encoding="utf-16")
print("wrote", OUT, "lines", len(HEADER))
