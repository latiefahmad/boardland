"""Geometri dan palet Cat Board.

Nilai di sini dipakai bersama oleh generator wallpaper dan generator INI
supaya posisi kartu, tombol, dan teks tidak pernah melenceng. Kanvas dasar
1920x1050, sama seperti papan BoardLand lain, lalu diskalakan ke area kerja
monitor oleh layar.lua.
"""

BASE_W, BASE_H = 1920, 1050
M = 80
R = 24

# ------------------------------------------------------------------ papan
SHELF_Y = 196
SHELF_H = 34
DESK_Y = 968

CARDS = {
    "calendar": (80, 252, 480, 360),
    "todo": (80, 642, 480, 318),
    "quote": (590, 252, 660, 160),
    "target": (590, 442, 660, 518),
    "pomodoro": (1280, 252, 560, 390),
    "cat": (1280, 672, 560, 288),
}

CLOCK = (104, 22, 430, 170)
SIGN = (566, 46, 236, 152)
BADGE = (1782, 18, 96, 30)

# ------------------------------------------------------------------ kalender
CAL_PAD = 22
CAL_TITLE_X = 52
CAL_WEEK_Y = 64
CAL_TOP = 82
CAL_ROW_H = 32
CAL_EVENT_TOP = 282
CAL_EVENT_H = 22
CAL_EVENT_GAP = 1

CAL_LEFT = CARDS["calendar"][0] + CAL_PAD
CAL_CW = (CARDS["calendar"][2] - CAL_PAD * 2) / 7

# ------------------------------------------------------------------ to-do
TODO_TOP = 58
TODO_ROW_H = 40
TODO_ADD_Y = 266
TODO_FOOT_Y = 303

# ------------------------------------------------------------------ target
TARGET_NAME_Y = 56
TARGET_CHIP_Y = 102
TARGET_STEP_TOP = 160
TARGET_STEP_H = 38
TARGET_STEP_COUNT = 6
TARGET_ADD_Y = 396
TARGET_PROGRESS_Y = 442
TARGET_BAR_Y = 460
TARGET_HINT_Y = 478

# ------------------------------------------------------------------ pomodoro
POMO_TAB_Y = 52
POMO_TAB_H = 38
POMO_PANEL_Y = 104
POMO_PANEL_H = 128
POMO_BUTTON_Y = 248
POMO_BUTTON_H = 46
POMO_SESSION_Y = 306
POMO_BAR_Y = 326
POMO_HINT_Y = 344

# ------------------------------------------------------------------ warna
INK = (75, 51, 40)
INK_SOFT = (112, 84, 66)
MUTED = (154, 126, 104)
BROWN = (107, 74, 54)
BROWN_DARK = (84, 56, 41)
ORANGE = (232, 163, 61)
ORANGE_DARK = (201, 128, 39)
CREAM = (255, 249, 238)
CREAM_DEEP = (250, 236, 216)
PAPER = (255, 250, 241)
PAPER_EDGE = (216, 182, 139)
PINK = (232, 154, 139)
PINK_SOFT = (246, 205, 194)
GREEN = (126, 158, 106)
GREEN_SOFT = (205, 224, 190)
BLUE = (126, 157, 184)
BLUE_SOFT = (211, 228, 240)
PURPLE = (167, 139, 192)
PURPLE_SOFT = (231, 220, 242)
RED = (217, 119, 107)
RED_SOFT = (247, 212, 205)
WALL_TOP = (250, 235, 216)
WALL_BOTTOM = (243, 222, 195)
WOOD = (200, 156, 113)
WOOD_LIGHT = (223, 185, 143)
WOOD_DARK = (166, 120, 81)

# Warna kategori chip: isi, garis, teks.
CATEGORY_STYLE = [
    ("F6D98C", "D9AE4D", "8C6423"),
    ("F3C9B9", "D89A84", "9A5540"),
    ("CFE4C4", "9FBE8D", "587442"),
    ("DCCFEE", "B39DCE", "6C5488"),
]


def inner(card, pad=24):
    x, y, w, h = CARDS[card]
    return x + pad, y + pad, w - pad * 2, h - pad * 2


def center(card):
    x, y, w, h = CARDS[card]
    return x + w / 2, y + h / 2


def cal_cx(i):
    """Pusat kolom kalender untuk indeks 1..42."""
    col = (i - 1) % 7
    return CAL_LEFT + CAL_CW * (col + 0.5)


def cal_cy(i):
    """Pusat baris kalender untuk indeks 1..42."""
    row = (i - 1) // 7
    return CARDS["calendar"][1] + CAL_TOP + CAL_ROW_H * (row + 0.5)


def rgba(color, alpha=255):
    if isinstance(color, str):
        h = color.lstrip("#")
        return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)
    return tuple(color[:3]) + (alpha,)
