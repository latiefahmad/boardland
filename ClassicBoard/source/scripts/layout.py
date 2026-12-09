"""Geometri dan palet Classic Board.

Kanvas dasar 1920x1050, sama seperti papan BoardLand lain. Semua posisi
kartu, teks, dan tombol di generator wallpaper dan INI mengacu ke berkas
ini supaya tidak ada yang melenceng atau saling menumpuk.
"""

BASE_W, BASE_H = 1920, 1050

# ------------------------------------------------------------------ grid
M = 28
GAP = 14
NAV = (28, 16, 1864, 64)

CARDS = {
    "hero": (28, 94, 708, 286),
    "weather": (750, 94, 455, 286),
    "calendar": (1219, 94, 673, 286),
    "todo": (28, 394, 560, 616),
    "pomodoro": (602, 394, 500, 300),
    "productivity": (1116, 394, 336, 300),
    "music": (1466, 394, 426, 300),
    "targets": (602, 708, 420, 302),
    "journal": (1036, 708, 330, 302),
    "quote": (1380, 708, 512, 302),
}

# ------------------------------------------------------------------ navigasi
NAV_ITEMS = [
    # id, x, lebar, ikon x, label x, kunci teks
    ("dashboard", 320, 150, 334, 362, "navDashboard"),
    ("tasks", 492, 170, 506, 534, "navTasks"),
    ("habits", 684, 166, 698, 726, "navHabits"),
    ("stats", 872, 160, 886, 914, "navStats"),
    ("settings", 1054, 136, 1068, 1096, "navSettings"),
]
NAV_ACTIVE = (320, 28, 150, 40)
BELL = (1712, 28, 40, 40)
USER_CHIP = (1764, 28, 112, 40)

# ------------------------------------------------------------------ hero
HERO_X, HERO_Y, HERO_W, HERO_H = CARDS["hero"]
HERO_PAD = 24
CLOCK_CX = 76
CLOCK_Y = 144
CLOCK_SIZE = 72
SECONDS_SIZE = 30
GREETING = (76, 112, 344)
DATE_HERO = (76, 139, 344)
SUBTITLE = (76, 250, 344)
# Dua tombol sama lebar, rata dengan kolom teks dan berjarak 12 px.
HERO_BTN_Y = 284
HERO_BTN_H = 42
BTN_FOCUS = (76, HERO_BTN_Y, 166, HERO_BTN_H)
BTN_TARGET = (254, HERO_BTN_Y, 166, HERO_BTN_H)

# Panel memakai margin 24 px di dalam kartu; isi panel 14 px dari tepi
# dan jarak antarubin 12 px supaya ritmenya sama dengan kolom kiri.
SHORTCUT_PANEL = (444, 118, 268, 238)
SHORTCUT_TITLE = (458, 130)
SHORTCUT_TILES = [
    # kunci teks, x, y
    ("shortNotes", 458, 154),
    ("shortStudy", 584, 154),
    ("shortProject", 458, 220),
    ("shortSchedule", 584, 220),
    ("shortStats", 458, 286),
    ("shortMore", 584, 286),
]
SHORTCUT_W, SHORTCUT_H = 114, 54

# ------------------------------------------------------------------ cuaca
WX_X, WX_Y, WX_W, WX_H = CARDS["weather"]
WX_ICON = (1075, 150, 112, 112)
WX_STRIP = (766, 290, 423, 68)
# Tiga kolom sama lebar; teks dan ikon diletakkan di tengah tiap kolom.
WX_COLUMNS = [837, 978, 1119]

# ------------------------------------------------------------------ kalender
CAL_X, CAL_Y, CAL_W, CAL_H = CARDS["calendar"]
CAL_PAD = 22
CAL_LEFT = CAL_X + CAL_PAD
CAL_GRID_W = 423
CAL_CW = CAL_GRID_W / 7
CAL_TOP = CAL_Y + 102
CAL_ROW_H = 27
CAL_EVENT_X = CAL_X + CAL_PAD + CAL_GRID_W + 16
CAL_EVENT_W = 190
CAL_EVENT_TOP = CAL_Y + 82
CAL_EVENT_H = 54
CAL_EVENT_COUNT = 3
CAL_ADD = (CAL_X + CAL_W - CAL_PAD - 84, CAL_Y + 14, 84, 30)
CAL_PREV = (CAL_LEFT + 79, CAL_Y + 46, 28, 28)
CAL_NEXT = (CAL_LEFT + CAL_GRID_W - 97, CAL_Y + 46, 28, 28)

# ------------------------------------------------------------------ to-do
TODO_X, TODO_Y, TODO_W, TODO_H = CARDS["todo"]
TODO_TABS = [
    ("today", 52, 452, 96, 34),
    ("tomorrow", 154, 452, 80, 34),
    ("week", 240, 452, 104, 34),
]
TODO_ROW_TOP = 508
TODO_ROW_H = 48
TODO_ROW_COUNT = 8
TODO_ROW_X = 52
TODO_ROW_W = 512
TODO_ADD = (52, 908, 512, 40)
TODO_FOOTER_Y = 966

# ------------------------------------------------------------------ pomodoro
POMO_X, POMO_Y, POMO_W, POMO_H = CARDS["pomodoro"]
POMO_CX = POMO_X + 112
POMO_CY = POMO_Y + 173
POMO_RADIUS = 72
POMO_RING = (POMO_CX - 88, POMO_CY - 88, 176, 176)
POMO_TABS = [(900, 408, 76, 32), (982, 408, 94, 32)]
POMO_PLAY = (889, 532, 24)
POMO_RESET = (951, 532, 19)
POMO_SKIP = (1013, 532, 19)
POMO_PRESETS = [
    ("25", 826, 572, 58, 42),
    ("5", 890, 572, 58, 42),
    ("15", 954, 572, 58, 42),
    ("custom", 1018, 572, 58, 42),
]

# ------------------------------------------------------------------ produktivitas
PROD_X, PROD_Y, PROD_W, PROD_H = CARDS["productivity"]
PROD_CX = PROD_X + 168
PROD_CY = PROD_Y + 118
PROD_RADIUS = 60
PROD_RING = (PROD_CX - 64, PROD_CY - 64, 128, 128)
PROD_STATS_Y = 590
PROD_STATS_STEP = 24
PROD_LABEL_W = 64
PROD_BAR_X = 1212
PROD_BAR_W = 126
PROD_VALUE_W = 82

# ------------------------------------------------------------------ musik
MUS_X, MUS_Y, MUS_W, MUS_H = CARDS["music"]
MUS_ART = (1488, 446, 92, 92)
MUS_TEXT_X = MUS_ART[0] + MUS_ART[2] + 16
MUS_TEXT_W = MUS_X + MUS_W - 24 - MUS_TEXT_X
MUS_TITLE_Y = MUS_ART[1] + 2
MUS_TITLE_H = 38
MUS_ARTIST_Y = MUS_ART[1] + 44
MUS_ALBUM_Y = MUS_ART[1] + 62
MUS_SOURCE_Y = MUS_ART[1] + 78
MUS_BAR = (1488, 552, 382, 5)
MUS_PLAY = (1670, 604, 22)
MUS_PREV = (1614, 604)
MUS_NEXT = (1726, 604)
MUS_SHUFFLE = (1560, 604)
MUS_REPEAT = (1780, 604)
MUS_VOLUME_BAR = (1572, 656, 110, 5)
MUS_PLAYLIST = (1746, 646, 124, 30)

# ------------------------------------------------------------------ target
TGT_X, TGT_Y, TGT_W, TGT_H = CARDS["targets"]
# Dua panel sama lebar, berjarak 12 px, dengan margin 24 px di kiri-kanan
# kartu. Rasio 180:232 menjaga isi tetap lapang tanpa mendekati tepi.
TGT_BOXES = [(626, 758, 180, 232), (818, 758, 180, 232)]
# Geometri bar di dalam panel: inset kiri, offset atas, lebar, tinggi.
TGT_BAR = (14, 138, 152, 8)
TGT_PANEL = [(255, 246, 222), (255, 241, 236)]
TGT_PANEL_EDGE = [(246, 220, 160), (246, 202, 196)]
TGT_PERCENT = [(150, 98, 22), (170, 76, 70)]
TGT_BAR_COLOR = [(226, 178, 82), (226, 138, 132)]

# ------------------------------------------------------------------ jurnal
JRN_X, JRN_Y, JRN_W, JRN_H = CARDS["journal"]
# Buku merah berdiri di tengah kartu; teks pendukung turun ke bawahnya.
JRN_BOOK = (1151, 740, 100, 139)
JRN_TITLE = (1058, 716)
JRN_DATE = (1344, 718)
JRN_PROMPT = (1201, 890, 286, 16)
JRN_ENTRY = (1201, 908, 286, 44)
JRN_SAVED = (1201, 968, 286, 14)
JRN_HIT = (1147, 736, 108, 147)

# ------------------------------------------------------- jurnal (overlay)
# Kanvas overlay sama dengan papan 1920x1050 supaya zoom dan posisinya
# mengikuti monitor yang sama. Panel tengah meniru buku dua halaman.
JRN_OV_W, JRN_OV_H = BASE_W, BASE_H
JRN_OV_PANEL = (376, 170, 1168, 720)
JRN_OV_PAPER = (390, 184, 1140, 692)
JRN_OV_SPINE = 960
JRN_OV_LEFT = 420
JRN_OV_RIGHT = 980
JRN_OV_COL_W = 520
JRN_OV_DATE = (420, 204)
JRN_OV_WEEK = (420, 248)
JRN_OV_CLOSE = (1508, 204, 18)
JRN_OV_MOOD_Q = (420, 310)
JRN_OV_MOOD_TOP = 338
JRN_OV_MOOD_SIZE = 54
JRN_OV_MOOD_CENTERS = (454, 564, 674, 784, 894)
JRN_OV_MOOD_LABEL_Y = 398
JRN_OV_GRAT_Q = (420, 440)
JRN_OV_GRAT_LINES = (474, 516, 558)
JRN_OV_GRAT_HITS = (470, 512, 554)
JRN_OV_GRAT_X = 452
JRN_OV_GRAT_W = 484
JRN_OV_CAL_MONTH = (420, 630)
JRN_OV_CAL_HEAD_Y = 668
JRN_OV_CAL_TOP = 686
JRN_OV_CAL_ROW_H = 26
JRN_OV_CAL_X = 432
JRN_OV_CAL_W = 496
JRN_OV_STORY_TITLE = (980, 204)
JRN_OV_STORY_TOP = 260
JRN_OV_STORY_W = 516
JRN_OV_STORY_H = 510
JRN_OV_WORD = (1238, 792)
JRN_OV_PREV = (990, 816, 94, 36)
JRN_OV_NEXT = (1406, 816, 94, 36)

# ------------------------------------------------------------------ kutipan
QTE_X, QTE_Y, QTE_W, QTE_H = CARDS["quote"]
QTE_BTN = (1802, 718, 68, 30)
QTE_MID = QTE_X + QTE_W // 2
QTE_TEXT = (QTE_MID, 790, 416, 120)

# ------------------------------------------------------------------ kaki
VERSION = (28, 1018)
UPDATE_BADGE = (1648, 1012, 244, 30)
TOAST = (650, 1012, 620, 30)

# ------------------------------------------------------------------ warna
BG_TOP = (253, 244, 236)
BG_BOTTOM = (248, 231, 216)
CARD = (255, 251, 245)
CARD_ALT = (255, 249, 241)
CARD_EDGE = (243, 225, 209)
SHADOW = (176, 136, 105)
INK = (62, 44, 36)
INK_SOFT = (118, 92, 77)
MUTED = (158, 134, 118)
ACCENT = (242, 166, 92)
ACCENT_DARK = (214, 129, 55)
ACCENT_SOFT = (252, 231, 209)
PEACH = (250, 222, 196)
YELLOW = (255, 243, 199)
YELLOW_EDGE = (244, 214, 126)
PINK = (255, 226, 224)
PINK_EDGE = (242, 184, 179)
GREEN = (150, 176, 124)
BLUE = (142, 169, 193)
PURPLE = (178, 156, 196)
RED = (224, 130, 116)
NAV_FILL = (255, 250, 245)

# Warna teks untuk INI.
INK_HEX = "62,44,36,255"
INK_SOFT_HEX = "118,92,77,255"
MUTED_HEX = "158,134,118,255"
ACCENT_HEX = "242,166,92,255"
ACCENT_DARK_HEX = "214,129,55,255"
CREAM_HEX = "255,251,245,255"


def centered(box):
    x, y, w, h = box
    return x + w / 2, y + h / 2


def cell_cx(i):
    return CAL_LEFT + CAL_CW * (((i - 1) % 7) + 0.5)


def cell_cy(i):
    return CAL_TOP + CAL_ROW_H * (((i - 1) // 7) + 0.5)
