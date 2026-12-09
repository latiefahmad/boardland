"""Membuat wallpaper dan ikon Classic Board.

Semua kartu, navigasi, ikon, kucing, buku jurnal, dan ilustrasi album
digambar ke wallpaper 1920x1050. Teks dan nilai dinamis dipasang oleh
Rainmeter lewat ClassicBoard.ini supaya tajam dan bisa diedit.

Jalankan dari akar repo:
    py ClassicBoard/source/scripts/make_assets.py
"""

from __future__ import annotations

import math
import random
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from layout import (
    ACCENT, ACCENT_DARK, ACCENT_SOFT, BASE_H, BASE_W, BELL, BG_BOTTOM,
    BG_TOP, BLUE, BTN_FOCUS, BTN_TARGET, CAL_ADD, CAL_EVENT_X,
    CAL_EVENT_W, CAL_GRID_W, CAL_LEFT, CAL_PREV, CAL_NEXT, CARD,
    CARD_ALT, CARD_EDGE, CARDS, GREEN, INK, INK_SOFT, MUS_ART, MUS_BAR,
    MUS_NEXT, MUS_PLAY, MUS_PREV, MUS_REPEAT, MUS_SHUFFLE, MUS_VOLUME_BAR,
    MUS_PLAYLIST,
    NAV, NAV_ACTIVE, NAV_FILL, NAV_ITEMS, POMO_CX,
    POMO_CY, POMO_PLAY, POMO_PRESETS, POMO_RESET, POMO_SKIP, POMO_TABS, PURPLE,
    QTE_BTN, RED, SHORTCUT_PANEL, SHORTCUT_TILES, SHORTCUT_W,
    SHORTCUT_H, SHADOW, TGT_BAR, TGT_BOXES, TGT_PANEL, TGT_PANEL_EDGE,
    USER_CHIP, WX_COLUMNS, WX_ICON,
    WX_STRIP, JRN_BOOK, JRN_OV_CAL_ROW_H, JRN_OV_CAL_TOP, JRN_OV_CAL_W,
    JRN_OV_CLOSE, JRN_OV_GRAT_LINES, JRN_OV_GRAT_W, JRN_OV_GRAT_X,
    JRN_OV_LEFT, JRN_OV_MOOD_CENTERS, JRN_OV_MOOD_SIZE,
    JRN_OV_MOOD_LABEL_Y, JRN_OV_MOOD_TOP, JRN_OV_NEXT, JRN_OV_PANEL,
    JRN_OV_PAPER, JRN_OV_PREV, JRN_OV_RIGHT, JRN_OV_SPINE,
    JRN_OV_STORY_H, JRN_OV_STORY_TOP, JRN_OV_STORY_W, TGT_X, TGT_Y,
)
from layout import (
    PROD_CX, PROD_CY, MUS_X, MUS_Y, CAL_EVENT_H, CAL_EVENT_TOP,
    CAL_Y, CAL_H, CAL_W, TODO_ADD, TODO_ROW_H, TODO_ROW_TOP, TODO_ROW_COUNT, TODO_TABS,
    QTE_TEXT, HERO_X, HERO_Y, HERO_W, HERO_H,
)

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "source" / "assets"
IMAGES = ROOT / "skin" / "@Resources" / "Images"
ICONS = IMAGES / "Ikon"
MOODS = IMAGES / "Mood"
BOOK_RAW = ASSETS / "journal-book-raw.png"
BOOK_CUT = ASSETS / "journal-book.png"
S = 2
W, H = BASE_W * S, BASE_H * S

BOOK_RED = (252, 93, 76)
BOOK_RED_DARK = (214, 60, 45)

INK_RGBA = INK + (255,)
SOFT_RGBA = INK_SOFT + (255,)
MUTED_RGBA = (158, 134, 118, 255)
ACCENT_RGBA = ACCENT + (255,)
ACCENT_DARK_RGBA = ACCENT_DARK + (255,)
EDGE_RGBA = CARD_EDGE + (255,)


def s(v: float) -> int:
    return int(round(v * S))


def sb(b):
    x, y, w, h = b
    return (s(x), s(y), s(x + w), s(y + h))


def rgba(color, alpha=255):
    if isinstance(color, str):
        h = color.lstrip("#")
        return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)
    return (color[0], color[1], color[2], alpha)


def mix(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def gradient(size, top, bottom):
    w, h = size
    im = Image.new("RGB", (1, h))
    px = im.load()
    for y in range(h):
        px[0, y] = mix(top, bottom, y / max(1, h - 1))
    return im.resize((w, h), Image.NEAREST)


def shadow(base, box, radius=18, offset=(0, 4), blur=8, alpha=34):
    x, y, w, h = box
    pad = s(blur * 3)
    layer = Image.new("RGBA", (s(w) + pad * 2, s(h) + pad * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle(
        (pad, pad, pad + s(w), pad + s(h)),
        radius=s(radius), fill=rgba(SHADOW, alpha),
    )
    layer = layer.filter(ImageFilter.GaussianBlur(s(blur)))
    base.alpha_composite(
        layer,
        (s(x) - pad + s(offset[0]), s(y) - pad + s(offset[1])),
    )


def card(base, box, radius=18, fill=CARD, edge=CARD_EDGE, shadow_on=True):
    if shadow_on:
        shadow(base, box, radius)
    d = ImageDraw.Draw(base)
    d.rounded_rectangle(
        sb(box), radius=s(radius), fill=rgba(fill), outline=rgba(edge),
        width=max(1, s(1.1)),
    )


def inner_panel(base, box, radius=14, fill=(253, 243, 233), edge=None):
    d = ImageDraw.Draw(base)
    d.rounded_rectangle(
        sb(box), radius=s(radius), fill=rgba(fill),
        outline=rgba(edge) if edge else None,
        width=max(1, s(1)) if edge else 0,
    )


def _line(d, pts, color, width, joint="curve"):
    d.line([(s(x), s(y)) for x, y in pts], fill=rgba(color),
           width=max(1, s(width)), joint=joint)
    r = max(1, s(width)) / 2
    for x, y in (pts[0], pts[-1]):
        d.ellipse((s(x) - r, s(y) - r, s(x) + r, s(y) + r), fill=rgba(color))


# ------------------------------------------------------------------ ikon
# Semua ikon digambar pada kotak 64x64 lalu diperkecil. Warna bisa diganti
# supaya cocok dengan kartu tempat ikon itu dipakai.

K = 4


def q(v):
    return int(round(v * K))


def icon_canvas(size=64):
    im = Image.new("RGBA", (q(size), q(size)), (0, 0, 0, 0))
    return im, ImageDraw.Draw(im)


def iline(d, pts, color, width=2.0):
    d.line([(q(x), q(y)) for x, y in pts], fill=rgba(color),
           width=max(1, q(width)), joint="curve")
    r = max(1, q(width)) / 2
    for x, y in (pts[0], pts[-1]):
        d.ellipse((q(x) - r, q(y) - r, q(x) + r, q(y) + r), fill=rgba(color))


def iarc(d, box, start, end, color, width=2.0):
    d.arc((q(box[0]), q(box[1]), q(box[2]), q(box[3])), start, end,
          fill=rgba(color), width=max(1, q(width)))


def ipoly(d, pts, color):
    d.polygon([(q(x), q(y)) for x, y in pts], fill=rgba(color))


def iellipse(d, box, color):
    d.ellipse((q(box[0]), q(box[1]), q(box[2]), q(box[3])), fill=rgba(color))


def irrect(d, box, radius, fill=None, outline=None, width=2.0):
    d.rounded_rectangle(
        (q(box[0]), q(box[1]), q(box[2]), q(box[3])),
        radius=q(radius), fill=rgba(fill) if fill else None,
        outline=rgba(outline) if outline else None,
        width=max(1, q(width)) if outline else 0,
    )


def icon(name, color=SOFT_RGBA, accent=None):
    im, d = icon_canvas()
    accent = accent or color
    c = color
    a = accent
    if name == "dashboard":
        irrect(d, (13, 27, 51, 53), 6, None, c, 2.2)
        iline(d, [(9, 29), (32, 10), (55, 29)], c, 2.2)
        irrect(d, (26, 38, 38, 53), 2, None, c, 1.8)
    elif name == "tasks":
        irrect(d, (11, 11, 53, 53), 8, None, c, 2.1)
        iline(d, [(20, 31), (28, 39), (45, 21)], a, 2.6)
    elif name == "habit":
        irrect(d, (10, 15, 54, 54), 7, None, c, 2.1)
        iline(d, [(10, 26), (54, 26)], c, 2.0)
        iline(d, [(21, 10), (21, 20)], c, 2.0)
        iline(d, [(43, 10), (43, 20)], c, 2.0)
        iline(d, [(21, 39), (29, 46), (44, 32)], a, 2.5)
    elif name == "stats":
        iline(d, [(11, 53), (53, 53)], c, 2.0)
        irrect(d, (16, 32, 26, 49), 2, c, None)
        irrect(d, (29, 21, 39, 49), 2, a, None)
        irrect(d, (42, 27, 52, 49), 2, c, None)
    elif name == "settings":
        for k in range(8):
            ang = k * math.pi / 4
            x1, y1 = 32 + 17 * math.cos(ang), 32 + 17 * math.sin(ang)
            x2, y2 = 32 + 22 * math.cos(ang), 32 + 22 * math.sin(ang)
            iline(d, [(x1, y1), (x2, y2)], c, 3.4)
        d.ellipse((q(18), q(18), q(46), q(46)),
                  outline=rgba(c), width=q(2.2))
        d.ellipse((q(28), q(28), q(36), q(36)), fill=rgba(a))
    elif name == "bell":
        iline(d, [(32, 10), (32, 12)], c, 2.4)
        iline(d, [(17, 42), (19, 38), (19, 28), (23, 19), (32, 15),
                  (41, 19), (45, 28), (45, 38), (47, 42), (17, 42)], c, 2.2)
        iline(d, [(26, 49), (32, 52), (38, 49)], c, 2.2)
    elif name == "notes":
        irrect(d, (10, 10, 54, 54), 9, None, c, 2.1)
        iline(d, [(20, 24), (44, 24)], c, 2.0)
        iline(d, [(20, 32), (44, 32)], c, 2.0)
        iline(d, [(20, 40), (35, 40)], a, 2.0)
    elif name == "book":
        iline(d, [(9, 17), (9, 49), (31, 52), (32, 48), (33, 52),
                  (55, 49), (55, 17), (33, 20), (32, 24), (31, 20),
                  (9, 17)], c, 2.0)
        iline(d, [(32, 24), (32, 48)], c, 1.8)
        iline(d, [(15, 24), (26, 26)], c, 1.6)
        iline(d, [(38, 26), (49, 24)], c, 1.6)
    elif name == "dumbbell":
        # Barbel ringkas dengan beban dalam dan luar yang seimbang.
        iline(d, [(19, 32), (45, 32)], c, 2.4)
        irrect(d, (14, 23, 20, 41), 2, c)
        irrect(d, (44, 23, 50, 41), 2, c)
        irrect(d, (8, 27, 14, 37), 2, a)
        irrect(d, (50, 27, 56, 37), 2, a)
    elif name == "folder":
        iline(d, [(9, 19), (26, 19), (31, 24), (55, 24), (55, 50),
                  (9, 50), (9, 19)], c, 2.2)
        iline(d, [(9, 31), (55, 31)], c, 1.8)
    elif name == "calendar":
        irrect(d, (10, 15, 54, 54), 7, None, c, 2.1)
        iline(d, [(10, 26), (54, 26)], c, 2.0)
        iline(d, [(21, 10), (21, 20)], c, 2.0)
        iline(d, [(43, 10), (43, 20)], c, 2.0)
        for x in (20, 32, 44):
            for y in (34, 44):
                iellipse(d, (x - 1.4, y - 1.4, x + 1.4, y + 1.4), c)
    elif name == "chart":
        iline(d, [(11, 53), (53, 53)], c, 2.0)
        iline(d, [(11, 53), (11, 15)], c, 2.0)
        iline(d, [(17, 45), (27, 34), (37, 39), (51, 20)], a, 2.6)
    elif name == "plus":
        iline(d, [(32, 15), (32, 49)], c, 2.8)
        iline(d, [(15, 32), (49, 32)], c, 2.8)
    elif name == "check":
        iline(d, [(13, 34), (27, 47), (51, 17)], c, 3.2)
    elif name == "clock":
        d.ellipse((q(9), q(9), q(55), q(55)), outline=rgba(c), width=q(2.2))
        iline(d, [(32, 20), (32, 33), (44, 38)], a, 2.2)
        iellipse(d, (29.5, 30.5, 34.5, 35.5), c)
    elif name == "target":
        d.ellipse((q(9), q(9), q(55), q(55)), outline=rgba(c), width=q(2.0))
        d.ellipse((q(19), q(19), q(45), q(45)), outline=rgba(c), width=q(2.0))
        iellipse(d, (28, 28, 36, 36), a)
    elif name == "music":
        iline(d, [(39, 14), (39, 43)], c, 2.6)
        iline(d, [(39, 14), (53, 18), (53, 24), (39, 20)], c, 2.4)
        iellipse(d, (25, 41, 41, 52), c)
    elif name == "sunrise":
        iline(d, [(8, 48), (56, 48)], c, 2.0)
        d.arc((q(18), q(24), q(46), q(48)), 180, 360, fill=rgba(c),
              width=q(2.2))
        for ang in (200, 225, 250, 290, 315, 340):
            x1 = 32 + 17 * math.cos(math.radians(ang))
            y1 = 48 + 17 * math.sin(math.radians(ang))
            x2 = 32 + 23 * math.cos(math.radians(ang))
            y2 = 48 + 23 * math.sin(math.radians(ang))
            iline(d, [(x1, y1), (x2, y2)], a, 2.0)
    elif name == "sunset":
        iline(d, [(8, 48), (56, 48)], c, 2.0)
        d.arc((q(18), q(24), q(46), q(48)), 180, 360, fill=rgba(c),
              width=q(2.2))
        iline(d, [(32, 16), (32, 36)], a, 2.2)
        iline(d, [(25, 29), (32, 36), (39, 29)], a, 2.2)
    elif name == "drop":
        iline(d, [(32, 10), (20, 29), (16, 39), (18, 47), (25, 53),
                  (39, 53), (46, 47), (48, 39), (44, 29), (32, 10)], c, 2.2)
    elif name == "shuffle":
        iline(d, [(13, 20), (24, 20), (40, 44), (51, 44)], c, 2.2)
        iline(d, [(13, 44), (24, 44), (40, 20), (51, 20)], c, 2.2)
        iline(d, [(45, 14), (51, 20), (45, 26)], a, 2.2)
        iline(d, [(45, 38), (51, 44), (45, 50)], a, 2.2)
    elif name == "prev":
        iline(d, [(20, 15), (20, 49)], c, 2.4)
        ipoly(d, [(48, 15), (48, 49), (23, 32)], c)
    elif name == "next":
        iline(d, [(44, 15), (44, 49)], c, 2.4)
        ipoly(d, [(16, 15), (16, 49), (41, 32)], c)
    elif name == "play":
        ipoly(d, [(23, 14), (51, 32), (23, 50)], c)
    elif name == "pause":
        irrect(d, (21, 14, 28, 50), 2, c, None)
        irrect(d, (36, 14, 43, 50), 2, c, None)
    elif name == "repeat":
        d.arc((q(13), q(16), q(51), q(48)), 200, 340, fill=rgba(c),
              width=q(2.2))
        d.arc((q(13), q(16), q(51), q(48)), 20, 160, fill=rgba(c),
              width=q(2.2))
        iline(d, [(46, 12), (52, 19), (45, 25)], a, 2.2)
        iline(d, [(18, 52), (12, 45), (19, 39)], a, 2.2)
    elif name == "speaker":
        ipoly(d, [(12, 27), (23, 27), (37, 17), (37, 47), (23, 37),
                  (12, 37)], c)
        d.arc((q(32), q(19), q(50), q(45)), -60, 60, fill=rgba(a),
              width=q(2.2))
        d.arc((q(36), q(13), q(58), q(51)), -55, 55, fill=rgba(a),
              width=q(2.2))
    elif name == "list":
        for y in (20, 32, 44):
            iellipse(d, (12, y - 2, 16, y + 2), c)
            iline(d, [(21, y), (52, y)], c, 2.0)
    elif name in ("heart", "heart-on"):
        filled = name.endswith("-on")
        iline(d, [(32, 51), (14, 33), (11, 24), (16, 15), (25, 14),
                  (32, 21), (39, 14), (48, 15), (53, 24), (50, 33),
                  (32, 51)], c, 2.2)
        if filled:
            ipoly(d, [(32, 48), (17, 32), (15, 25), (19, 18), (26, 18),
                      (32, 24), (38, 18), (45, 18), (49, 25), (47, 32),
                      (32, 48)], c)
    elif name in ("star", "star-on"):
        pts = []
        for k in range(10):
            ang = -math.pi / 2 + k * math.pi / 5
            r = 21 if k % 2 == 0 else 9
            pts.append((32 + r * math.cos(ang), 32 + r * math.sin(ang)))
        ipoly(d, pts, c)
        if name == "star":
            ipoly(d, [(32, 11), (38, 27), (55, 27), (41, 37), (46, 54),
                      (32, 44), (18, 54), (23, 37), (9, 27), (26, 27)],
                  (0, 0, 0, 0))
    elif name == "chev-left":
        iline(d, [(40, 14), (22, 32), (40, 50)], c, 3.0)
    elif name == "chev-right":
        iline(d, [(24, 14), (42, 32), (24, 50)], c, 3.0)
    elif name == "paw":
        iellipse(d, (25, 28, 39, 43), c)
        for x, y, rx, ry in ((17, 17, 6, 7), (29, 12, 6, 7),
                             (41, 15, 6, 7), (47, 26, 5, 6)):
            iellipse(d, (x - rx, y - ry, x + rx, y + ry), c)
    elif name == "cat":
        # Kepala kucing oranye dengan moncong krem, dipakai sebagai logo.
        orange = rgba((238, 158, 82, 255))
        dark = rgba((209, 124, 54, 255))
        cream = rgba((255, 244, 225, 255))
        pink = rgba((246, 186, 166, 255))
        ipoly(d, [(13, 26), (15, 6), (30, 18)], orange)
        ipoly(d, [(51, 26), (49, 6), (34, 18)], orange)
        ipoly(d, [(17, 21), (18, 11), (26, 18)], pink)
        ipoly(d, [(47, 21), (46, 11), (38, 18)], pink)
        iellipse(d, (11, 16, 53, 56), orange)
        iellipse(d, (19, 37, 45, 54), cream)
        iellipse(d, (22, 31, 29, 39), dark)
        iellipse(d, (35, 31, 42, 39), dark)
        iellipse(d, (24.5, 32.5, 26.5, 34.5), cream)
        iellipse(d, (37.5, 32.5, 39.5, 34.5), cream)
        ipoly(d, [(29, 43), (35, 43), (32, 47)], pink)
        iline(d, [(32, 47), (32, 49)], dark, 1.2)
        iarc(d, (26, 46, 32, 52), 0, 90, dark, 1.2)
        iarc(d, (32, 46, 38, 52), 90, 180, dark, 1.2)
        iline(d, [(22, 45), (11, 43)], dark, 1.0)
        iline(d, [(22, 48), (11, 50)], dark, 1.0)
        iline(d, [(42, 45), (53, 43)], dark, 1.0)
        iline(d, [(42, 48), (53, 50)], dark, 1.0)
        iellipse(d, (17, 40, 22, 44), pink)
        iellipse(d, (42, 40, 47, 44), pink)
    else:
        raise ValueError(f"Ikon tidak dikenal: {name}")
    return im


def paste_icon(base, name, x, y, w, color=SOFT_RGBA, accent=None):
    im = icon(name, color, accent)
    im = im.resize((s(w), s(w)), Image.LANCZOS)
    base.alpha_composite(im, (s(x), s(y)))


def save_icon(name, filename, color=SOFT_RGBA, accent=None, size=64):
    im = icon(name, color, accent)
    im = im.resize((size * K, size * K), Image.LANCZOS)
    im.save(ICONS / filename)


# ------------------------------------------------------------------ cuaca
def make_weather_icons():
    """Delegasi ke generator ikon cuaca flat terpisah."""
    from make_weather_icons import main as generate
    generate()


# ------------------------------------------------------------------ ilustrasi
def cut_journal_book() -> Image.Image:
    """Buang latar putih buku merah dan simpan versi transparan.

    Foto sumber tidak punya alpha. Latar di-flood-fill dari keempat sudut,
    lalu sisa bayangan abu-abu dingin dibersihkan tanpa menyentuh blok
    halaman krem yang berada di sisi kanan buku.
    """
    if not BOOK_RAW.is_file():
        raise SystemExit(f"Gambar buku tidak ditemukan: {BOOK_RAW}")

    im = Image.open(BOOK_RAW).convert("RGB")
    w, h = im.size
    flood = im.copy()
    for pt in ((0, 0), (w - 1, 0), (0, h - 1), (w - 1, h - 1)):
        ImageDraw.floodfill(flood, pt, (255, 0, 255), thresh=34)

    flood_arr = np.asarray(flood).astype(int)
    bg = (
        (flood_arr[:, :, 0] == 255)
        & (flood_arr[:, :, 1] == 0)
        & (flood_arr[:, :, 2] == 255)
    )
    arr = np.asarray(im).astype(int)
    red, green, blue = arr[:, :, 0], arr[:, :, 1], arr[:, :, 2]
    high = arr.max(axis=2)
    low = arr.min(axis=2)
    chroma = high - low

    # Blok halaman berada di sini; jangan ikut dihapus sebagai bayangan.
    protect = np.zeros((h, w), bool)
    protect[30:475, 295:365] = True
    cool_shadow = (chroma <= 22) & (blue > red + 1) & (low >= 130) & (~protect)
    warm_shadow = (chroma <= 12) & (low >= 210) & (~protect)
    clear = bg | cool_shadow | warm_shadow
    alpha = np.where(clear, 0, 255).astype(np.uint8)

    solid = (~clear) & ((low < 205) | (chroma > 22))
    ys, xs = np.where(solid)
    pad = 3
    x0 = max(0, xs.min() - pad)
    y0 = max(0, ys.min() - pad)
    x1 = min(w, xs.max() + pad + 1)
    y1 = min(h, ys.max() + pad + 1)
    cut = Image.fromarray(
        np.dstack([arr.astype(np.uint8), alpha]), "RGBA"
    ).crop((x0, y0, x1, y1))
    ASSETS.mkdir(parents=True, exist_ok=True)
    cut.save(BOOK_CUT)
    return cut


def journal_book(base: Image.Image, box) -> None:
    """Tempel buku merah berbayang lembut ke kartu jurnal."""
    x, y, w, h = box
    book = Image.open(BOOK_CUT).convert("RGBA") if BOOK_CUT.is_file() \
        else cut_journal_book()
    book = book.resize((s(w), s(h)), Image.LANCZOS)

    tint = Image.new("RGBA", book.size, rgba(SHADOW, 255))
    tint.putalpha(book.getchannel("A").point(lambda v: int(v * 0.18)))
    pad = s(7)
    layer = Image.new("RGBA", (book.width + pad * 2, book.height + pad * 2),
                      (0, 0, 0, 0))
    layer.alpha_composite(tint, (pad, pad))
    layer = layer.filter(ImageFilter.GaussianBlur(s(3)))
    base.alpha_composite(layer, (s(x) - pad, s(y) - pad + s(3)))
    base.alpha_composite(book, (s(x), s(y)))


def dashed_line(d, x1, y1, x2, y2, color, dash=6.0, gap=4.5,
                width=1.0) -> None:
    length = math.hypot(x2 - x1, y2 - y1)
    if length <= 0:
        return
    step = dash + gap
    n = int(length / step) + 1
    for i in range(n):
        a = min(length, i * step)
        b = min(length, a + dash)
        ax = x1 + (x2 - x1) * a / length
        ay = y1 + (y2 - y1) * a / length
        bx = x1 + (x2 - x1) * b / length
        by = y1 + (y2 - y1) * b / length
        d.line((s(ax), s(ay), s(bx), s(by)), fill=rgba(color),
               width=max(1, s(width)))


def make_jurnal_overlay() -> None:
    """Latar jurnal dua halaman untuk config Jurnal."""
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W - 1, H - 1), fill=(62, 44, 36, 132))

    px, py, pw, ph = JRN_OV_PANEL
    pad = s(30)
    layer = Image.new("RGBA", (s(pw) + pad * 2, s(ph) + pad * 2),
                      (0, 0, 0, 0))
    ImageDraw.Draw(layer).rounded_rectangle(
        (pad, pad, pad + s(pw), pad + s(ph)), radius=s(26),
        fill=(42, 29, 20, 100),
    )
    layer = layer.filter(ImageFilter.GaussianBlur(s(10)))
    im.alpha_composite(layer, (s(px) - pad, s(py) - pad + s(9)))
    d = ImageDraw.Draw(im)

    # Sampul merah buku dan kertas dua halaman.
    d.rounded_rectangle(sb(JRN_OV_PANEL), radius=s(26), fill=rgba(BOOK_RED),
                        outline=INK_RGBA, width=s(3))
    d.rounded_rectangle(sb(JRN_OV_PAPER), radius=s(18), fill=rgba(CARD),
                        outline=rgba(CARD_EDGE), width=s(1.5))
    ix, iy, iw, ih = JRN_OV_PAPER
    d.rounded_rectangle(
        (s(ix + 8), s(iy + 8), s(ix + iw - 8), s(iy + ih - 8)),
        radius=s(12), outline=(242, 220, 201, 165), width=s(1.2),
    )

    # Punggung buku: pita gradasi tipis di tengah dua halaman.
    band_w = s(38)
    band_h = s(ih)
    band = Image.new("RGBA", (band_w, band_h), (0, 0, 0, 0))
    bp = band.load()
    for yy in range(band_h):
        for xx in range(band_w):
            t = 1.0 - abs(xx - (band_w - 1) / 2) / (band_w / 2)
            bp[xx, yy] = (176, 136, 105, int(48 * t * t))
    im.alpha_composite(band, (s(JRN_OV_SPINE) - band_w // 2, s(iy)))
    d.line(
        (s(JRN_OV_SPINE), s(iy + 8), s(JRN_OV_SPINE), s(iy + ih - 8)),
        fill=(243, 225, 209, 190), width=s(1),
    )

    # Garis tulis halaman kanan.
    for yy in range(JRN_OV_STORY_TOP + 30,
                    JRN_OV_STORY_TOP + JRN_OV_STORY_H - 8, 30):
        d.line((s(JRN_OV_RIGHT), s(yy), s(JRN_OV_RIGHT + JRN_OV_STORY_W),
                s(yy)), fill=(243, 225, 209, 195), width=s(1))

    # Tiga garis syukur di halaman kiri.
    for yy in JRN_OV_GRAT_LINES:
        dashed_line(d, JRN_OV_GRAT_X, yy + 28,
                    JRN_OV_GRAT_X + JRN_OV_GRAT_W, yy + 28,
                    (226, 200, 178, 190), dash=5, gap=4, width=1)

    # Tombol tutup.
    cx, cy, radius = JRN_OV_CLOSE
    d.ellipse((s(cx - radius), s(cy - radius), s(cx + radius),
               s(cy + radius)), fill=rgba(CARD), outline=INK_RGBA,
              width=s(2.4))
    d.line((s(cx - 7), s(cy - 7), s(cx + 7), s(cy + 7)), fill=INK_RGBA,
           width=s(2.4))
    d.line((s(cx + 7), s(cy - 7), s(cx - 7), s(cy + 7)), fill=INK_RGBA,
           width=s(2.4))

    # Tombol hari sebelumnya / berikutnya.
    for box in (JRN_OV_PREV, JRN_OV_NEXT):
        d.rounded_rectangle(sb(box), radius=s(9), fill=(255, 249, 241, 255),
                            outline=rgba(CARD_EDGE), width=s(1.2))

    out = im.resize((BASE_W, BASE_H), Image.LANCZOS)
    IMAGES.mkdir(parents=True, exist_ok=True)
    out.save(IMAGES / "jurnal.png", optimize=True)
    print(f"jurnal.png {(IMAGES / 'jurnal.png').stat().st_size} byte")


def mood_face(name: str, fill, kind: str) -> None:
    size = 400
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((10, 10, size - 10, size - 10), fill=fill + (255,),
              outline=INK_RGBA, width=18)
    d.ellipse((58, 46, 190, 112), fill=(255, 255, 255, 48))

    if kind == "tertekan":
        d.line((128, 112, 184, 134), fill=INK_RGBA, width=14)
        d.line((272, 112, 216, 134), fill=INK_RGBA, width=14)
    d.ellipse((135, 155, 170, 190), fill=INK_RGBA)
    d.ellipse((230, 155, 265, 190), fill=INK_RGBA)

    if kind in ("gembira", "baik"):
        d.ellipse((86, 214, 140, 246), fill=(255, 150, 140, 78))
        d.ellipse((260, 214, 314, 246), fill=(255, 150, 140, 78))

    if kind == "gembira":
        d.arc((112, 180, 288, 318), 20, 160, fill=INK_RGBA, width=17)
    elif kind == "baik":
        d.arc((132, 202, 268, 298), 24, 156, fill=INK_RGBA, width=16)
    elif kind == "biasa":
        d.line((150, 245, 250, 245), fill=INK_RGBA, width=15)
    elif kind == "sedih":
        d.arc((126, 228, 274, 332), 200, 340, fill=INK_RGBA, width=16)
    else:
        d.arc((152, 250, 248, 326), 200, 340, fill=INK_RGBA, width=15)
        d.line((292, 250, 292, 292), fill=(142, 169, 193, 220), width=10)
        d.ellipse((282, 300, 302, 320), fill=(142, 169, 193, 220))

    im.resize((100, 100), Image.LANCZOS).save(MOODS / f"{name}.png")


def mood_faces() -> None:
    MOODS.mkdir(parents=True, exist_ok=True)
    mood_face("gembira", (255, 217, 138), "gembira")
    mood_face("baik", (255, 231, 180), "baik")
    mood_face("biasa", (255, 243, 213), "biasa")
    mood_face("sedih", (200, 217, 228), "sedih")
    mood_face("tertekan", (214, 205, 220), "tertekan")
    print("mood:", len(list(MOODS.glob('*.png'))), "berkas")


def album_mask():
    """Mask bulat untuk sampul NowPlaying di kartu musik.

    Mask dibuat dari kotak 4x lalu diperkecil supaya sudutnya halus saat
    sampul asli berukuran berapa pun dipasang ke meter 92x92.
    """
    w, h = MUS_ART[2], MUS_ART[3]
    scale = 4
    mask = Image.new("L", (w * scale, h * scale), 0)
    md = ImageDraw.Draw(mask)
    md.rounded_rectangle(
        (0, 0, w * scale - 1, h * scale - 1),
        radius=(MUS_ART[2] // 8) * scale,
        fill=255,
    )
    mask = mask.resize((w, h), Image.LANCZOS)
    out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    white = Image.new("RGBA", (w, h), (255, 255, 255, 255))
    out.paste(white, (0, 0), mask)
    out.save(IMAGES / "mask-album.png", optimize=True)
    print(f"mask-album.png {(IMAGES / 'mask-album.png').stat().st_size} byte")


def music_placeholder():
    """Sampul pengganti saat NowPlaying tidak menyertakan gambar.

    Latar krem hangat dengan not balok besar, senada dengan ikon judul
    kartu. Mask sampul tetap dipakai oleh meter sehingga sudutnya sama.
    """
    w, h = MUS_ART[2], MUS_ART[3]
    scale = 4
    gw, gh = w * scale, h * scale
    im = gradient((gw, gh), (255, 249, 240), (245, 224, 201)).convert("RGBA")
    d = ImageDraw.Draw(im)
    d.ellipse((gw * 0.14, gh * 0.10, gw * 0.86, gh * 0.82),
              fill=(255, 253, 248, 96))
    note = icon("music", (198, 133, 83, 255), (214, 129, 55, 255))
    note = note.resize((int(gw * 0.46), int(gw * 0.46)), Image.LANCZOS)
    im.alpha_composite(note, ((gw - note.width) // 2,
                              (gh - note.height) // 2))
    im = im.resize((w, h), Image.LANCZOS)
    im.save(IMAGES / "music-placeholder.png", optimize=True)
    print(f"music-placeholder.png "
          f"{(IMAGES / 'music-placeholder.png').stat().st_size} byte")


def album_art(base, box):
    x, y, w, h = box
    shadow(base, box, radius=12, offset=(0, 4), blur=6, alpha=40)
    grad = gradient((s(w), s(h)), (115, 96, 150), (246, 172, 112))
    mask = Image.new("L", (s(w), s(h)), 0)
    md = ImageDraw.Draw(mask)
    md.rounded_rectangle((0, 0, s(w) - 1, s(h) - 1), radius=s(11), fill=255)
    art = Image.new("RGBA", (s(w), s(h)), (0, 0, 0, 0))
    art.paste(grad, (0, 0), mask)
    d = ImageDraw.Draw(art)
    d.ellipse((s(w * 0.56), s(h * 0.14), s(w * 0.84), s(h * 0.42)),
              fill=(255, 219, 166, 255))
    d.polygon([(0, s(h * 0.78)), (s(w * 0.38), s(h * 0.46)),
               (s(w * 0.62), s(h * 0.66)), (s(w * 0.82), s(h * 0.52)),
               (s(w), s(h * 0.72)), (s(w), s(h)), (0, s(h))],
              fill=(86, 64, 104, 220))
    d.polygon([(0, s(h * 0.9)), (s(w * 0.28), s(h * 0.68)),
               (s(w * 0.55), s(h * 0.86)), (s(w * 0.76), s(h * 0.72)),
               (s(w), s(h * 0.88)), (s(w), s(h)), (0, s(h))],
              fill=(62, 46, 72, 235))
    base.alpha_composite(art, (s(x), s(y)))


# ------------------------------------------------------------------ latar
def make_background():
    base = Image.new("RGB", (W, H), BG_TOP)
    base.paste(gradient((W, H), BG_TOP, BG_BOTTOM), (0, 0))
    base = base.convert("RGBA")

    # Cahaya lembut di dua sudut.
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((-s(260), -s(220), s(620), s(480)),
               fill=(255, 226, 194, 30))
    gd.ellipse((s(1350), s(700), s(2150), s(1350)),
               fill=(255, 213, 172, 22))
    glow = glow.filter(ImageFilter.GaussianBlur(s(70)))
    base.alpha_composite(glow)

    # Pola paw kecil di margin.
    rnd = random.Random(41)
    paw = icon("paw", (196, 158, 129, 255))
    paw = paw.resize((s(26), s(26)), Image.LANCZOS)
    for row in range(9):
        for col in range(11):
            x = 24 + col * 178 + rnd.randint(-22, 22)
            y = 96 + row * 108 + rnd.randint(-18, 18)
            # Hindari area kartu.
            if 20 < x < 1900 and 86 < y < 1022:
                continue
            alpha = paw.copy()
            a = alpha.getchannel("A").point(lambda v: int(v * 0.10))
            alpha.putalpha(a)
            base.alpha_composite(alpha, (s(x), s(y)))

    return base


def make_nav(base):
    d = ImageDraw.Draw(base)
    shadow(base, NAV, radius=20, offset=(0, 4), blur=8, alpha=30)
    d.rounded_rectangle(sb(NAV), radius=s(20), fill=rgba(NAV_FILL, 244),
                        outline=rgba(CARD_EDGE), width=s(1.1))
    # Logo.
    d.rounded_rectangle((s(44), s(28), s(84), s(68)), radius=s(12),
                        fill=(252, 226, 203, 255),
                        outline=(243, 205, 174, 255), width=s(1.1))
    paste_icon(base, "cat", 50, 34, 28)
    # Item aktif.
    x, y, w, h = NAV_ACTIVE
    d.rounded_rectangle(sb(NAV_ACTIVE), radius=s(12),
                        fill=(252, 231, 209, 255))
    # Ikon navigasi, digambar berdasarkan id item.
    for item_id, _, _, ix, _, _ in NAV_ITEMS:
        paste_icon(base, {"dashboard": "dashboard", "tasks": "tasks",
                          "habits": "habit", "stats": "stats",
                          "settings": "settings"}[item_id],
                    ix, 39, 19, SOFT_RGBA)
    # Lonceng dan chip pengguna.
    bx, by, bw, bh = BELL
    d.ellipse(sb(BELL), fill=(252, 231, 209, 255))
    paste_icon(base, "bell", bx + 10, by + 9, 20, INK_SOFT)
    ux, uy, uw, uh = USER_CHIP
    d.rounded_rectangle(sb(USER_CHIP), radius=s(20), fill=(255, 247, 238, 255),
                        outline=(243, 219, 199, 255), width=s(1.1))
    d.ellipse((s(ux + 6), s(uy + 7), s(ux + 32), s(uy + 33)),
              fill=(252, 226, 203, 255))
    paste_icon(base, "cat", ux + 9, uy + 10, 20)


def make_hero(base):
    card(base, CARDS["hero"])
    d = ImageDraw.Draw(base)
    paste_icon(base, "paw", 54, 112, 17, ACCENT_DARK_RGBA)
    # Panel pintasan.
    inner_panel(base, SHORTCUT_PANEL, radius=15, fill=(253, 243, 233),
                edge=(242, 224, 209))
    for key, tx, ty in SHORTCUT_TILES:
        d.rounded_rectangle(
            (s(tx), s(ty), s(tx + SHORTCUT_W), s(ty + SHORTCUT_H)),
            radius=s(11), fill=(255, 250, 244, 255),
            outline=(243, 226, 211, 255), width=s(1),
        )
        icon_name = {
            "shortNotes": "notes", "shortStudy": "book",
            "shortProject": "folder", "shortSchedule": "calendar",
            "shortStats": "chart", "shortMore": "plus",
        }[key]
        paste_icon(base, icon_name, tx + 11, ty + 16, 22,
                   ACCENT_DARK_RGBA)
    # Tombol.
    d.rounded_rectangle(sb(BTN_FOCUS), radius=s(12),
                        fill=rgba(ACCENT, 255))
    d.rounded_rectangle(sb(BTN_TARGET), radius=s(12),
                        fill=(255, 250, 244, 255),
                        outline=(243, 215, 189, 255), width=s(1.2))


def make_weather(base):
    card(base, CARDS["weather"])
    d = ImageDraw.Draw(base)
    # Strip bawah.
    inner_panel(base, WX_STRIP, radius=13, fill=(253, 243, 233))
    for x in (WX_STRIP[0] + WX_STRIP[2] / 3,
              WX_STRIP[0] + WX_STRIP[2] * 2 / 3):
        d.line(((s(x), s(WX_STRIP[1] + 10)),
                (s(x), s(WX_STRIP[1] + 58))),
               fill=(238, 219, 201, 255), width=s(1))
    for i, cx in enumerate(WX_COLUMNS):
        name = ("sunrise", "sunset", "drop")[i]
        paste_icon(base, name, cx - 11, WX_STRIP[1] + 8, 22,
                   ACCENT_DARK_RGBA)


def make_calendar(base):
    card(base, CARDS["calendar"])
    d = ImageDraw.Draw(base)
    # Tombol tambah acara.
    d.rounded_rectangle(sb(CAL_ADD), radius=s(10),
                        fill=(253, 238, 222, 255),
                        outline=(242, 215, 188, 255), width=s(1))
    # Panah bulan.
    paste_icon(base, "chev-left", CAL_PREV[0] + 6, CAL_PREV[1] + 5, 16,
               INK_SOFT)
    paste_icon(base, "chev-right", CAL_NEXT[0] + 6, CAL_NEXT[1] + 5, 16,
               INK_SOFT)
    # Garis pemisah agenda.
    d.line(((s(CAL_EVENT_X - 16), s(CAL_Y + 52)),
            (s(CAL_EVENT_X - 16), s(CAL_Y + CAL_H - 20))),
           fill=(240, 224, 209, 255), width=s(1))


def make_todo(base):
    card(base, CARDS["todo"])
    d = ImageDraw.Draw(base)
    paste_icon(base, "tasks", 52, 406, 21, SOFT_RGBA, ACCENT_DARK_RGBA)
    for _, x, y, w, h in TODO_TABS:
        d.rounded_rectangle((s(x), s(y), s(x + w), s(y + h)),
                            radius=s(10), fill=(255, 250, 244, 255),
                            outline=(243, 226, 211, 255), width=s(1))
    # Baris tambah tugas.
    tx, ty, tw, th = TODO_ADD
    d.rounded_rectangle(sb(TODO_ADD), radius=s(11),
                        fill=(253, 243, 233, 255),
                        outline=(241, 220, 201, 255), width=s(1))
    paste_icon(base, "plus", tx + 16, ty + 11, 18, ACCENT_DARK_RGBA)


def make_pomodoro(base):
    card(base, CARDS["pomodoro"])
    d = ImageDraw.Draw(base)
    paste_icon(base, "clock", 626, 406, 21, SOFT_RGBA, ACCENT_DARK_RGBA)
    for _, x, y, w, h in [(0, *POMO_TABS[0]), (0, *POMO_TABS[1])]:
        d.rounded_rectangle((s(x), s(y), s(x + w), s(y + h)),
                            radius=s(10), fill=(253, 243, 233, 255),
                            outline=(242, 224, 208, 255), width=s(1))
    # Tombol utama.
    cx, cy, r = POMO_PLAY
    d.ellipse((s(cx - r), s(cy - r), s(cx + r), s(cy + r)),
              fill=rgba(ACCENT, 255))
    # Ikon reset dan lewati.
    for cx, cy, r in (POMO_RESET, POMO_SKIP):
        d.ellipse((s(cx - r), s(cy - r), s(cx + r), s(cy + r)),
                  fill=(253, 243, 233, 255),
                  outline=(242, 224, 208, 255), width=s(1))
    paste_icon(base, "repeat", POMO_RESET[0] - 10, POMO_RESET[1] - 10, 20,
               INK_SOFT, ACCENT_DARK_RGBA)
    paste_icon(base, "next", POMO_SKIP[0] - 10, POMO_SKIP[1] - 10, 20,
               INK_SOFT, ACCENT_DARK_RGBA)
    for _, x, y, w, h in POMO_PRESETS:
        d.rounded_rectangle((s(x), s(y), s(x + w), s(y + h)),
                            radius=s(10), fill=(253, 243, 233, 255),
                            outline=(242, 224, 208, 255), width=s(1))


def make_productivity(base):
    card(base, CARDS["productivity"])
    paste_icon(base, "target", 1138, 406, 21, SOFT_RGBA, ACCENT_DARK_RGBA)


def make_music(base):
    card(base, CARDS["music"])
    d = ImageDraw.Draw(base)
    paste_icon(base, "music", 1488, 406, 22, SOFT_RGBA, ACCENT_DARK_RGBA)
    album_art(base, MUS_ART)
    # Bar progres.
    bx, by, bw, bh = MUS_BAR
    d.rounded_rectangle((s(bx), s(by), s(bx + bw), s(by + bh)),
                        radius=s(bh / 2), fill=(242, 226, 212, 255))
    # Ikon kontrol sebelumnya dan berikutnya.
    for name, (cx, cy) in (("prev", MUS_PREV), ("next", MUS_NEXT)):
        paste_icon(base, name, cx - 10, cy - 10, 20, INK_SOFT,
                   ACCENT_DARK_RGBA)
    cx, cy, r = MUS_PLAY
    d.ellipse((s(cx - r - 2), s(cy - r - 2), s(cx + r + 2), s(cy + r + 2)),
              fill=(252, 231, 209, 255))
    d.ellipse((s(cx - r), s(cy - r), s(cx + r), s(cy + r)),
              fill=rgba(ACCENT, 255))
    # Bar volume dan tombol daftar putar.
    vx, vy, vw, vh = MUS_VOLUME_BAR
    d.rounded_rectangle((s(vx), s(vy), s(vx + vw), s(vy + vh)),
                        radius=s(vh / 2), fill=(242, 226, 212, 255))
    px, py, pw, ph = MUS_PLAYLIST
    d.rounded_rectangle((s(px), s(py), s(px + pw), s(py + ph)),
                        radius=s(10), fill=(253, 243, 233, 255),
                        outline=(242, 224, 208, 255), width=s(1))
    paste_icon(base, "speaker", 1488, 648, 18, INK_SOFT, ACCENT_DARK_RGBA)
    paste_icon(base, "list", px + 10, py + 8, 15, INK_SOFT)


def make_targets(base):
    card(base, CARDS["targets"])
    d = ImageDraw.Draw(base)
    paste_icon(base, "target", TGT_X + 22, TGT_Y + 12, 21,
               SOFT_RGBA, ACCENT_DARK_RGBA)
    icons = ("book", "dumbbell")
    for i, (x, y, w, h) in enumerate(TGT_BOXES):
        fill = TGT_PANEL[i] + (255,)
        edge = TGT_PANEL_EDGE[i] + (255,)
        d.rounded_rectangle((s(x), s(y), s(x + w), s(y + h)),
                            radius=s(16), fill=fill,
                            outline=edge, width=s(1.1))
        # Ikon panel: ukuran dan posisi sama supaya kedua kotak seimbang.
        paste_icon(base, icons[i], x + w - 36, y + 13, 22,
                   ACCENT_DARK_RGBA)
        # Jalur bar progres; isiannya digambar oleh Lua.
        bx, by, bw, bh = TGT_BAR
        d.rounded_rectangle((s(x + bx), s(y + by), s(x + bx + bw),
                             s(y + by + bh)), radius=s(bh / 2),
                            fill=(255, 252, 246, 190))


def make_journal(base):
    card(base, CARDS["journal"])
    journal_book(base, JRN_BOOK)


def make_quote(base):
    qx, _, qw, _ = CARDS["quote"]
    card(base, CARDS["quote"])
    d = ImageDraw.Draw(base)
    # Tanda kutip dekoratif, sepasang di tengah kartu.
    mark_x = qx + qw // 2 - 22
    for dx in (0, 27):
        d.rounded_rectangle((s(mark_x + dx), s(752), s(mark_x + 16 + dx), s(776)),
                            radius=s(8), fill=(250, 226, 201, 255))
        d.ellipse((s(mark_x + dx), s(768), s(mark_x + 12 + dx), s(782)),
                  fill=(250, 226, 201, 255))
    bx, by, bw, bh = QTE_BTN
    d.rounded_rectangle(sb(QTE_BTN), radius=s(10),
                        fill=(255, 250, 244, 255),
                        outline=(242, 220, 201, 255), width=s(1))
    paste_icon(base, "chev-right", bx + 48, by + 8, 14, INK_SOFT)


def main():
    IMAGES.mkdir(parents=True, exist_ok=True)
    ICONS.mkdir(parents=True, exist_ok=True)

    base = make_background()
    make_nav(base)
    make_hero(base)
    make_weather(base)
    make_calendar(base)
    make_todo(base)
    make_pomodoro(base)
    make_productivity(base)
    make_music(base)
    make_targets(base)
    make_journal(base)
    make_quote(base)

    out = base.convert("RGB").resize((BASE_W, BASE_H), Image.LANCZOS)
    out.save(IMAGES / "wallpaper.png", optimize=True)
    print(f"wallpaper.png {(IMAGES / 'wallpaper.png').stat().st_size} byte")

    make_jurnal_overlay()
    mood_faces()
    album_mask()
    music_placeholder()
    make_weather_icons()
    save_icon("star", "bintang-off.png", (203, 177, 157, 255), size=64)
    save_icon("star-on", "bintang-on.png", ACCENT_DARK_RGBA, size=64)
    save_icon("heart", "hati-off.png", (170, 143, 127, 255), size=64)
    save_icon("heart-on", "hati-on.png", (224, 130, 116, 255), size=64)
    save_icon("play", "putar.png", (255, 251, 245, 255), size=64)
    save_icon("pause", "jeda.png", (255, 251, 245, 255), size=64)
    save_icon("shuffle", "acak.png", INK_SOFT, ACCENT_DARK_RGBA, size=64)
    save_icon("shuffle", "acak-on.png", ACCENT_DARK_RGBA, ACCENT_DARK_RGBA,
              size=64)
    save_icon("repeat", "ulang.png", INK_SOFT, ACCENT_DARK_RGBA, size=64)
    save_icon("repeat", "ulang-on.png", ACCENT_DARK_RGBA, ACCENT_DARK_RGBA,
              size=64)
    print("ikon:", len(list(ICONS.glob('*.png'))), "berkas")


if __name__ == "__main__":
    main()
