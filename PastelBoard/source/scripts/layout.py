"""Geometri dan palet Pastel Board.

Nilai di sini dipakai bersama oleh generator wallpaper dan generator INI
supaya posisi kartu, tombol, dan teks tidak pernah melenceng.
"""

BASE_W, BASE_H = 1920, 1050
M = 32
R = 18

CARDS = {
    "quick": (32, 52, 420, 288),
    "clock": (472, 52, 462, 288),
    "today": (954, 52, 448, 668),
    "calendar": (1422, 52, 466, 456),
    "top3": (32, 360, 420, 360),
    "focus": (472, 360, 462, 360),
    "agenda": (1422, 520, 466, 200),
    "purchasing": (32, 740, 420, 238),
    "weekly": (472, 740, 930, 238),
    "notes": (1422, 740, 466, 238),
}

DOCK_Y = 990
DOCK_ICON = 44
DOCK_LABEL_Y = 1036
DOCK_CENTERS = [560 + i * 96 for i in range(9)]

# Warna kartu: isi, garis, dan aksen judul.
CARD_STYLE = {
    "quick": ("FFF6D9", "F0E1B2", "D8A736"),
    "clock": ("FBDDE6", "F1C8D6", "C6657A"),
    "today": ("FBECDA", "F0D9BC", "C98A4B"),
    "calendar": ("EEF6FD", "D6E9F7", "3A6999"),
    "top3": ("DDF3E4", "BFE5CD", "4A7A54"),
    "focus": ("F8D7DE", "F0C6D1", "B84A4A"),
    "agenda": ("EAF4FD", "CFE4F5", "3A6999"),
    "purchasing": ("E1F4F5", "C3E7E8", "31807E"),
    "weekly": ("FDF7E8", "F0E4C9", "C98A4B"),
    "notes": ("EEE7FB", "DCCFF3", "70569D"),
}

# Palet teks dan aksen.
INK = (61, 44, 43)
INK_SOFT = (104, 84, 78)
MUTED = (145, 124, 118)
CORAL = (184, 74, 74)
ROSE = (198, 101, 122)
YELLOW = (216, 164, 53)
TEAL = (49, 128, 126)
BLUE = (58, 105, 153)
PURPLE = (112, 86, 157)
GREEN = (74, 122, 84)
WHITE = (255, 253, 248)

BG_LEFT = (255, 248, 231)
BG_MID = (252, 230, 237)
BG_RIGHT = (234, 244, 252)
BG_BOTTOM = (247, 247, 232)


def inner(card, pad=24):
    x, y, w, h = CARDS[card]
    return x + pad, y + pad, w - pad * 2, h - pad * 2


def center(card):
    x, y, w, h = CARDS[card]
    return x + w / 2, y + h / 2


def rgba(hex_color, alpha=255):
    h = hex_color.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)
