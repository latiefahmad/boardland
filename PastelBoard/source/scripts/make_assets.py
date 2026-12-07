"""Membuat wallpaper, ikon dock, dan banner untuk Pastel Board.

Semua kartu, pill, tombol, dan ornamen digambar ke wallpaper 1920x1050.
Teks dan nilai dinamis tetap dipasang oleh Rainmeter lewat PastelBoard.ini
supaya tajam dan bisa berubah.

Jalankan dari akar repo:
    py PastelBoard/source/scripts/make_assets.py
"""

from __future__ import annotations

import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from layout import (
    BASE_H, BASE_W, CARD_STYLE, CARDS, DOCK_CENTERS, DOCK_ICON, DOCK_Y,
)

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "source" / "assets"
FONTS = ASSETS / "fonts"
IMAGES = ROOT / "skin" / "@Resources" / "Images"
S = 2
W, H = BASE_W * S, BASE_H * S


def p(v):
    return int(round(v * S))


def rect(box):
    x, y, w, h = box
    return (p(x), p(y), p(x + w), p(y + h))


def rgba(hex_color, alpha=255):
    h = hex_color.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)


def mix(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def lighten(color, t):
    return mix(color, (255, 255, 255), t)


def darken(color, t):
    return mix(color, (46, 28, 24), t)


def gradient_row(stops):
    """Gradient horizontal 1 px sebagai dasar wallpaper."""
    row = Image.new("RGBA", (BASE_W, 1))
    d = ImageDraw.Draw(row)
    for x in range(BASE_W):
        t = x / (BASE_W - 1)
        if t <= 0.52:
            local = t / 0.52
            c = mix(stops[0], stops[1], local)
        else:
            local = (t - 0.52) / 0.48
            c = mix(stops[1], stops[2], local)
        d.point((x, 0), fill=c + (255,))
    return row.resize((W, H), Image.BILINEAR)


def vertical_fade(size, top_alpha, bottom_alpha, color):
    w, h = size
    strip = Image.new("RGBA", (1, h))
    d = ImageDraw.Draw(strip)
    for y in range(h):
        t = y / max(1, h - 1)
        a = round(top_alpha + (bottom_alpha - top_alpha) * t)
        d.point((0, y), fill=color + (a,))
    return strip.resize((w, h), Image.BILINEAR)


def radial_glow(size, center, radius, color, alpha):
    w, h = size
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    cx, cy = center
    for i in range(24, 0, -1):
        t = i / 24
        rr = radius * t
        a = round(alpha * (1 - t) ** 1.7)
        d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=color + (a,))
    return layer.filter(ImageFilter.GaussianBlur(radius * 0.22))


def rounded_mask(size, radius):
    mask = Image.new("L", size, 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        (0, 0, size[0] - 1, size[1] - 1), radius=radius, fill=255
    )
    return mask


def c4(color, alpha=255):
    return color if len(color) == 4 else color + (alpha,)


def fill_round_gradient(im, box, radius, top, bottom, outline=None, width=2):
    x0, y0, x1, y1 = rect(box)
    w, h = max(1, x1 - x0), max(1, y1 - y0)
    grad = Image.new("RGBA", (w, h))
    gd = ImageDraw.Draw(grad)
    for y in range(h):
        c = mix(top, bottom, y / max(1, h - 1))
        gd.line((0, y, w, y), fill=c + (255,))
    mask = rounded_mask((w, h), p(radius))
    im.paste(grad, (x0, y0), mask)
    if outline:
        d = ImageDraw.Draw(im)
        d.rounded_rectangle(
            (x0, y0, x1 - 1, y1 - 1), radius=p(radius),
            outline=c4(outline), width=max(1, p(width)),
        )


def fill_round(im, box, radius, color, outline=None, width=2):
    x0, y0, x1, y1 = rect(box)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle(
        (x0, y0, x1 - 1, y1 - 1), radius=p(radius), fill=c4(color)
    )
    if outline:
        d.rounded_rectangle(
            (x0, y0, x1 - 1, y1 - 1), radius=p(radius),
            outline=c4(outline), width=max(1, p(width)),
        )


def dashed_line(d, start, end, fill, width=2, dash=10, gap=7):
    x1, y1 = start
    x2, y2 = end
    length = math.hypot(x2 - x1, y2 - y1)
    if length <= 0:
        return
    ux, uy = (x2 - x1) / length, (y2 - y1) / length
    pos = 0
    while pos < length:
        a = pos
        b = min(length, pos + dash)
        d.line(
            (x1 + ux * a, y1 + uy * a, x1 + ux * b, y1 + uy * b),
            fill=fill, width=width,
        )
        pos += dash + gap


def dot(d, cx, cy, r, fill):
    d.ellipse((p(cx - r), p(cy - r), p(cx + r), p(cy + r)), fill=fill)


def leaf(im, cx, cy, length, width, angle, fill, vein=None):
    d = ImageDraw.Draw(im)
    ca, sa = math.cos(angle), math.sin(angle)
    pts = []
    steps = 16
    for i in range(steps + 1):
        t = i / steps
        half = math.sin(math.pi * t) ** 0.8 * width / 2
        x = -length / 2 + length * t
        pts.append((x, -half))
    for i in range(steps, -1, -1):
        t = i / steps
        half = math.sin(math.pi * t) ** 0.8 * width / 2
        x = -length / 2 + length * t
        pts.append((x, half))
    poly = []
    for x, y in pts:
        poly.append((p(cx + x * ca - y * sa), p(cy + x * sa + y * ca)))
    d.polygon(poly, fill=fill + (255,))
    if vein:
        d.line(
            (p(cx - length * 0.28 * ca), p(cy - length * 0.28 * sa),
             p(cx + length * 0.28 * ca), p(cy + length * 0.28 * sa)),
            fill=vein + (190,), width=max(1, p(0.7)),
        )


def flower(base, cx, cy, radius, petal, center, rot=0.0):
    size = p(radius * 2 + 4)
    layer = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    cxx = cyy = size / 2
    for i in range(5):
        a = rot + i * math.tau / 5
        px = cxx + math.cos(a) * radius * 0.56
        py = cyy + math.sin(a) * radius * 0.56
        pr = radius * 0.52
        d.ellipse((px - pr, py - pr, px + pr, py + pr), fill=petal + (235,))
    d.ellipse(
        (cxx - radius * 0.28, cyy - radius * 0.28,
         cxx + radius * 0.28, cyy + radius * 0.28),
        fill=center + (255,),
    )
    layer = layer.rotate(0)
    base.alpha_composite(layer, (p(cx) - size // 2, p(cy) - size // 2))


def sparkle(d, cx, cy, size, color, alpha=210):
    pts = [
        (cx, cy - size), (cx + size * 0.24, cy - size * 0.24),
        (cx + size, cy), (cx + size * 0.24, cy + size * 0.24),
        (cx, cy + size), (cx - size * 0.24, cy + size * 0.24),
        (cx - size, cy), (cx - size * 0.24, cy - size * 0.24),
    ]
    d.polygon([(p(x), p(y)) for x, y in pts], fill=color + (alpha,))


def tiny_star(d, cx, cy, r, color):
    pts = []
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((p(cx + math.cos(a) * rr), p(cy + math.sin(a) * rr)))
    d.polygon(pts, fill=color + (255,))


def draw_garland(im, mirrored=False):
    width = BASE_W
    x_sign = -1 if mirrored else 1
    origin = width if mirrored else 0
    d = ImageDraw.Draw(im)
    # Batang melengkung dari tepi atas ke arah tengah.
    pts = []
    for i in range(61):
        t = i / 60
        x = origin + x_sign * (60 + t * 500)
        y = 18 + math.sin(t * math.pi * 1.05) * 24 + t * 8
        pts.append((p(x), p(y)))
    d.line(pts, fill=(122, 154, 96, 255), width=p(2.1), joint="curve")
    for i in range(7):
        t = i / 6
        x = origin + x_sign * (90 + t * 430)
        y = 20 + math.sin(t * math.pi * 1.05) * 24 + t * 8
        side = 1 if i % 2 == 0 else -1
        leaf(im, x + x_sign * 10, y + side * 12, 30, 13,
             x_sign * (0.8 + side * 0.35) + (0 if not mirrored else math.pi),
             (116, 158, 98))
        if i % 2 == 0:
            flower(im, x - x_sign * 8, y - 16, 11,
                   (247, 190, 206) if i % 3 else (255, 234, 182),
                   (241, 178, 77), rot=i)
    for i, (fx, fy, pr, col) in enumerate((
        (120, 38, 15, (250, 198, 212)),
        (250, 62, 12, (255, 240, 201)),
        (370, 48, 16, (240, 184, 201)),
        (490, 78, 11, (210, 230, 245)),
    )):
        x = origin + x_sign * fx
        flower(im, x, fy, pr, col, (243, 183, 79), rot=i * 0.4)
    for i in range(4):
        sparkle(d, origin + x_sign * (160 + i * 92), 26 + (i % 2) * 17,
                3.5, (255, 255, 255))


def draw_cactus(im, cx, base_y, size, flip=False):
    d = ImageDraw.Draw(im)
    x_sign = -1 if flip else 1
    # pot
    pw = size * 0.58
    ph = size * 0.34
    top = base_y - ph
    d.rounded_rectangle(
        (p(cx - pw / 2), p(top), p(cx + pw / 2), p(base_y)),
        radius=p(6), fill=(242, 190, 140, 255),
        outline=(180, 114, 77, 255), width=p(1.5),
    )
    d.rectangle(
        (p(cx - pw / 2 - 3), p(top - 5), p(cx + pw / 2 + 3), p(top + 3)),
        fill=(247, 205, 158, 255),
    )
    # body
    body_w = size * 0.26
    body_h = size * 0.58
    by = top - body_h + 4
    d.rounded_rectangle(
        (p(cx - body_w / 2), p(by), p(cx + body_w / 2), p(top + 4)),
        radius=p(body_w / 2), fill=(142, 189, 132, 255),
        outline=(91, 139, 91, 255), width=p(1.4),
    )
    # arms
    aw = size * 0.16
    ax0 = cx + x_sign * body_w * 0.3
    ax1 = cx + x_sign * (body_w * 0.3 + aw)
    d.rounded_rectangle(
        (p(min(ax0, ax1)), p(by + 18), p(max(ax0, ax1)), p(by + 40)),
        radius=p(aw / 2), fill=(142, 189, 132, 255),
        outline=(91, 139, 91, 255), width=p(1.2),
    )
    bx0 = cx + x_sign * (body_w * 0.3 + aw) - 3
    bx1 = cx + x_sign * (body_w * 0.3 + aw) + 5
    d.rounded_rectangle(
        (p(min(bx0, bx1)), p(by + 9), p(max(bx0, bx1)), p(by + 42)),
        radius=p(5), fill=(142, 189, 132, 255),
        outline=(91, 139, 91, 255), width=p(1.2),
    )
    for i in range(5):
        yy = by + 10 + i * (body_h - 20) / 4
        dot(d, cx - body_w * 0.16, yy, 0.9, (91, 139, 91, 180))
        dot(d, cx + body_w * 0.16, yy + 3, 0.9, (91, 139, 91, 180))
    flower(im, cx + 2, by + 4, size * 0.09, (249, 172, 190), (246, 196, 84))


def draw_confetti(im):
    rnd = random.Random(20261206)
    d = ImageDraw.Draw(im)
    palette = [
        (248, 190, 205), (250, 222, 156), (200, 227, 212),
        (201, 220, 244), (226, 212, 244), (243, 205, 172),
    ]
    for _ in range(90):
        x = rnd.uniform(10, BASE_W - 10)
        y = rnd.uniform(100, BASE_H - 20)
        # Jangan menutupi area teks kartu; kartu akan digambar di atasnya.
        r = rnd.uniform(1.4, 3.2)
        col = rnd.choice(palette)
        kind = rnd.random()
        if kind < 0.55:
            leaf(im, x, y, r * 5, r * 2.1, rnd.uniform(0, math.tau), col)
        elif kind < 0.8:
            dot(d, x, y, r, col + (190,))
        else:
            sparkle(d, x, y, r * 1.5, col, 190)


def draw_card(im, name):
    x, y, w, h = CARDS[name]
    fill_hex, border_hex, _ = CARD_STYLE[name]
    fill = rgba(fill_hex)
    border = rgba(border_hex)
    # Bayangan lembut.
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.rounded_rectangle(
        (p(x + 1), p(y + 7), p(x + w - 1), p(y + h + 7)),
        radius=p(18), fill=(112, 78, 68, 38),
    )
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(p(7))))
    # Isi kartu dengan gradasi vertikal tipis.
    fill_round_gradient(
        im, (x, y, w, h), 18,
        lighten(fill[:3], 0.06), darken(fill[:3], 0.015),
        outline=border[:3], width=1.8,
    )
    # Kilau atas.
    d = ImageDraw.Draw(im)
    d.arc(
        (p(x + 18), p(y + 2), p(x + w - 18), p(y + 24)),
        200, 340, fill=(255, 255, 255, 80), width=p(1.1),
    )


def card_icon(im, name, kind, cx, cy):
    d = ImageDraw.Draw(im)
    col = {
        "quick": (216, 164, 53), "top3": (91, 139, 91),
        "clock": (198, 101, 122), "focus": (198, 101, 122),
        "today": (201, 138, 75), "agenda": (58, 105, 153),
        "purchasing": (49, 128, 126), "weekly": (201, 138, 75),
        "notes": (112, 86, 157),
    }[name]
    if kind == "star":
        tiny_star(d, cx, cy, 6.5, col)
    elif kind == "sprout":
        leaf(im, cx - 3, cy + 2, 10, 5, -0.7, col)
        leaf(im, cx + 4, cy - 2, 10, 5, -2.2, (116, 158, 98))
    elif kind == "flower":
        flower(im, cx, cy, 6.5, lighten(col, 0.55), (241, 178, 77))
    elif kind == "sun":
        d.ellipse((p(cx - 4), p(cy - 4), p(cx + 4), p(cy + 4)), fill=col + (255,))
        for i in range(8):
            a = i * math.tau / 8
            d.line(
                (p(cx + math.cos(a) * 6), p(cy + math.sin(a) * 6),
                 p(cx + math.cos(a) * 9), p(cy + math.sin(a) * 9)),
                fill=col + (220,), width=p(1.4),
            )
    elif kind == "spark":
        sparkle(d, cx, cy, 7, col)


def baked_controls(im):
    # ---- Quick links: empat baris pastel ----
    x, y, w, h = CARDS["quick"]
    rows = [
        ((249, 210, 202), (246, 194, 193)),
        ((251, 222, 190), (248, 211, 166)),
        ((205, 221, 243), (199, 211, 239)),
        ((207, 233, 215), (193, 225, 205)),
    ]
    for i, (top, bottom) in enumerate(rows):
        box = (x + 24, y + 58 + i * 48, w - 48, 40)
        fill_round_gradient(im, box, 10, top, bottom,
                            outline=darken(top, 0.06), width=1.1)
        dv = ImageDraw.Draw(im)
        dv.line(
            (p(x + w - 42), p(y + 71 + i * 48),
             p(x + w - 36), p(y + 78 + i * 48),
             p(x + w - 42), p(y + 85 + i * 48)),
            fill=(255, 255, 255, 175), width=p(1.6), joint="curve",
        )

    # ---- Top 3: nomor dan garis putus-putus ----
    x, y, w, h = CARDS["top3"]
    for i in range(3):
        cy = y + 96 + i * 82
        fill_round(im, (x + 26, cy - 13, 26, 26), 13,
                   (255, 253, 247), outline=(175, 214, 188), width=1.5)
        if i < 2:
            d = ImageDraw.Draw(im)
            dashed_line(d, (p(x + 66), p(y + 127 + i * 82)),
                        (p(x + w - 26), p(y + 127 + i * 82)),
                        (146, 190, 158, 110), width=p(1), dash=p(4), gap=p(4))
    # Ornamen kecil di bawah.
    leaf(im, x + 38, y + h - 40, 24, 10, -0.6, (163, 201, 158))
    leaf(im, x + 48, y + h - 48, 20, 9, -1.9, (188, 218, 174))

    # ---- Clock: pill sumber dan ornamen ----
    x, y, w, h = CARDS["clock"]
    fill_round(im, (w * 0 + 110 + x, y + 238, 242, 24), 12,
               (255, 253, 247, 190), outline=(239, 201, 212), width=1)
    card_icon(im, "clock", "flower", x + 28, y + 30)
    sparkle(ImageDraw.Draw(im), x + w - 34, y + 34, 6, (255, 255, 255), 170)
    leaf(im, x + w - 42, y + 98, 28, 12, 2.4, (165, 202, 157))
    leaf(im, x + w - 58, y + 108, 20, 10, 1.8, (191, 220, 179))

    # ---- Focus: tiga mode, intention, tombol ----
    x, y, w, h = CARDS["focus"]
    fill_round(im, (x + 20, y + 66, 222, 98), 16,
               (255, 253, 248, 90), outline=(247, 219, 226, 180), width=1)
    fill_round(im, (x + 26, y + 174, 214, 8), 4,
               (255, 246, 248, 240), outline=(238, 204, 211), width=0.8)
    modes = [
        ((187, 71, 72), (169, 56, 58), (255, 240, 238)),
        ((255, 249, 244), (248, 229, 231), (120, 94, 88)),
        ((228, 214, 244), (217, 199, 238), (93, 70, 128)),
    ]
    for i, (top, bottom, _) in enumerate(modes):
        fill_round_gradient(im, (x + 262, y + 54 + i * 40, 174, 32), 8,
                            top, bottom, outline=darken(top, 0.08), width=1)
    fill_round(im, (x + 262, y + 188, 174, 32), 8,
               (255, 251, 246), outline=(239, 205, 211), width=1.1)
    # chevron
    d = ImageDraw.Draw(im)
    d.line((p(x + 412), p(y + 200), p(x + 420), p(y + 206), p(x + 412), p(y + 212)),
           fill=(166, 128, 126, 220), width=p(1.6))
    # tombol mulai / reset
    fill_round_gradient(im, (x + 26, y + 248, 92, 36), 10,
                        (190, 72, 72), (166, 54, 56),
                        outline=(145, 45, 47), width=1.2)
    fill_round(im, (x + 126, y + 248, 92, 36), 10,
               (255, 250, 244), outline=(232, 177, 185), width=1.4)
    # ornamen
    leaf(im, x + w - 44, y + h - 28, 26, 10, 2.3, (163, 197, 160))
    sparkle(d, x + 28, y + 294, 4, (255, 255, 255), 180)

    # ---- Today: chips, input ----
    x, y, w, h = CARDS["today"]
    card_icon(im, "today", "sun", x + 30, y + 30)
    chips = [
        ((255, 250, 238), (239, 214, 194)),
        ((255, 250, 238), (239, 214, 194)),
        ((255, 250, 238), (239, 214, 194)),
    ]
    for i, (top, border) in enumerate(chips):
        fill_round(im, (x + 24 + i * 136, y + 56, 128, 30), 15,
                   top, outline=border, width=1)
    for i in range(5):
        ry = y + 128 + i * 80
        fill_round(im, (x + 24, ry, 400, 64), 12,
                   (255, 253, 248, 150), outline=(238, 216, 192), width=1)
        dv = ImageDraw.Draw(im)
        dv.ellipse(
            (p(x + 38), p(ry + 20), p(x + 62), p(ry + 44)),
            outline=(198, 152, 108, 220), width=p(1.6),
        )
        dv.line((p(x + w - 56), p(ry + 26), p(x + w - 44), p(ry + 38)),
                fill=(196, 164, 140, 180), width=p(1.4))
        dv.line((p(x + w - 44), p(ry + 26), p(x + w - 56), p(ry + 38)),
                fill=(196, 164, 140, 180), width=p(1.4))
    fill_round(im, (x + 24, y + 604, 340, 38), 12,
               (255, 253, 248), outline=(232, 208, 183), width=1.2)
    d = ImageDraw.Draw(im)
    d.ellipse((p(x + 344), p(y + 604), p(x + 382), p(y + 642)),
              fill=(187, 106, 65, 255))
    d.line((p(x + 356), p(y + 623), p(x + 370), p(y + 623)),
           fill=(255, 248, 238, 255), width=p(2))
    d.line((p(x + 363), p(y + 616), p(x + 363), p(y + 630)),
           fill=(255, 248, 238, 255), width=p(2))
    # hiasan kecil di ruang kosong
    draw_cactus(im, x + w - 48, y + 566, 46)

    # ---- Calendar: label hari dan garis ----
    x, y, w, h = CARDS["calendar"]
    d = ImageDraw.Draw(im)
    dashed_line(d, (p(x + 24), p(y + 70)), (p(x + w - 24), p(y + 70)),
                (169, 198, 222, 150), width=p(1), dash=p(4), gap=p(4))
    dashed_line(d, (p(x + 24), p(y + 362)), (p(x + w - 24), p(y + 362)),
                (169, 198, 222, 120), width=p(1), dash=p(4), gap=p(4))
    # panah bulan: kiri menuju bulan sebelumnya, kanan menuju bulan berikutnya
    for cx, direction in ((x + 32, 1), (x + w - 32, -1)):
        d.line(
            (p(cx + direction * 3), p(y + 27),
             p(cx - direction * 3), p(y + 33),
             p(cx + direction * 3), p(y + 39)),
            fill=(80, 117, 149, 235), width=p(1.8), joint="curve",
        )
    # ornamen sudut
    leaf(im, x + w - 34, y + 52, 18, 8, 2.4, (196, 220, 237))

    # ---- Agenda: input, tombol, link ----
    x, y, w, h = CARDS["agenda"]
    card_icon(im, "agenda", "flower", x + 30, y + 30)
    fill_round(im, (x + 22, y + 44, 344, 32), 10,
               (255, 253, 248), outline=(203, 225, 243), width=1.1)
    d = ImageDraw.Draw(im)
    d.ellipse((p(x + 36), p(y + 54), p(x + 50), p(y + 68)),
              outline=(115, 157, 194, 255), width=p(1.3))
    d.line((p(x + 43), p(y + 56), p(x + 43), p(y + 61)),
           fill=(115, 157, 194, 255), width=p(1.2))
    d.line((p(x + 43), p(y + 61), p(x + 47), p(y + 63)),
           fill=(115, 157, 194, 255), width=p(1.2))
    d.ellipse((p(x + 372), p(y + 43), p(x + 404), p(y + 75)),
              fill=(52, 108, 163, 255))
    d.line((p(x + 382), p(y + 59), p(x + 394), p(y + 59)),
           fill=(255, 255, 255, 255), width=p(1.8))
    d.line((p(x + 388), p(y + 53), p(x + 388), p(y + 65)),
           fill=(255, 255, 255, 255), width=p(1.8))
    for i in range(2):
        ry = y + 86 + i * 48
        fill_round(im, (x + 22, ry, w - 44, 42), 9,
                   (255, 253, 248, 165), outline=(207, 228, 243), width=1)

    # ---- Purchasing: tombol tambah, baris, footer ----
    x, y, w, h = CARDS["purchasing"]
    card_icon(im, "purchasing", "star", x + 30, y + 30)
    fill_round_gradient(im, (x + w - 104, y + 12, 80, 24), 12,
                        (60, 143, 140), (45, 120, 118),
                        outline=(35, 102, 100), width=1)
    for i in range(3):
        yy = y + 68 + i * 38
        fill_round(im, (x + 22, yy, w - 44, 32), 7,
                   (255, 253, 248, 180), outline=(181, 220, 221), width=1)
    d = ImageDraw.Draw(im)
    dashed_line(d, (p(x + 22), p(y + 200)), (p(x + w - 22), p(y + 200)),
                (177, 218, 219, 130), width=p(1), dash=p(4), gap=p(4))

    # ---- Weekly: kolom, chip, plus ----
    x, y, w, h = CARDS["weekly"]
    card_icon(im, "weekly", "sun", x + 30, y + 30)
    d = ImageDraw.Draw(im)
    col_w = 889 / 7
    for i in range(7):
        cx = x + 20 + i * col_w
        if i % 2 == 0:
            fill_round(im, (cx + 2, y + 44, col_w - 4, 154), 10,
                       (255, 252, 242, 170))
        if i:
            d.line((p(cx), p(y + 50), p(cx), p(y + 196)),
                   fill=(226, 211, 181, 130), width=p(1))
        # plus putus-putus
        bx = cx + col_w / 2
        by = y + 208
        d.ellipse((p(bx - 9), p(by - 9), p(bx + 9), p(by + 9)),
                  outline=(193, 176, 146, 150), width=p(1))
        d.line((p(bx - 4), p(by), p(bx + 4), p(by)),
               fill=(176, 156, 128, 170), width=p(1))
        d.line((p(bx), p(by - 4), p(bx), p(by + 4)),
               fill=(176, 156, 128, 170), width=p(1))
    chips = [
        ((244, 236, 249), (92, 69, 130)),
        ((255, 241, 219), (187, 123, 48)),
        ((255, 236, 228), (187, 91, 62)),
        ((225, 245, 239), (45, 124, 111)),
    ]
    for i, (fill, border) in enumerate(chips):
        fill_round(im, (x + 478 + i * 78, y + 14, 72, 22), 11,
                   fill, outline=border, width=0.9)
    # panah minggu: kiri ke minggu sebelumnya, kanan ke minggu berikutnya
    for cx, direction in ((x + w - 48, 1), (x + w - 24, -1)):
        d.line((p(cx + direction * 2), p(y + 21),
                p(cx - direction * 3), p(y + 27),
                p(cx + direction * 2), p(y + 33)),
               fill=(171, 140, 92, 235), width=p(1.7), joint="curve")

    # ---- Notes: tab, input ----
    x, y, w, h = CARDS["notes"]
    card_icon(im, "notes", "flower", x + 30, y + 30)
    fill_round(im, (x + 244, y + 12, 78, 28), 14,
               (112, 86, 157), outline=(95, 71, 137), width=1)
    fill_round(im, (x + 328, y + 12, 92, 28), 14,
               (255, 252, 247), outline=(214, 199, 238), width=1)
    fill_round(im, (x + 22, y + 50, 340, 32), 10,
               (255, 253, 248), outline=(214, 199, 238), width=1.1)
    for i in range(2):
        ry = y + 90 + i * 58
        fill_round(im, (x + 22, ry, w - 44, 54), 9,
                   (255, 253, 248, 160), outline=(221, 207, 243), width=1)
    d = ImageDraw.Draw(im)
    d.ellipse((p(x + 344), p(y + 50), p(x + 382), p(y + 82)),
              fill=(112, 86, 157, 255))
    d.line((p(x + 356), p(y + 66), p(x + 370), p(y + 66)),
           fill=(255, 255, 255, 255), width=p(1.8))
    d.line((p(x + 363), p(y + 59), p(x + 363), p(y + 73)),
           fill=(255, 255, 255, 255), width=p(1.8))


def folder_icon(name: str, accent, symbol, size=104):
    n = 4
    SS = size * n
    im = Image.new("RGBA", (SS, SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    ink = (88, 62, 54, 255)
    scale = SS / 104

    def s(v):
        return int(round(v * scale))

    # bayangan
    d.rounded_rectangle((s(15), s(66), s(91), s(92)), radius=s(10),
                        fill=(102, 76, 66, 38))
    # tab belakang
    d.rounded_rectangle((s(13), s(27), s(57), s(54)), radius=s(7),
                        fill=darken(accent, 0.12) + (255,),
                        outline=ink, width=s(1.7))
    # badan folder
    d.rounded_rectangle((s(11), s(38), s(93), s(88)), radius=s(8),
                        fill=accent + (255,), outline=ink, width=s(1.7))
    # tutup depan
    d.rounded_rectangle((s(12), s(49), s(92), s(87)), radius=s(7),
                        fill=lighten(accent, 0.16) + (255,),
                        outline=ink, width=s(1.6))
    # kertas
    d.rounded_rectangle((s(33), s(34), s(73), s(78)), radius=s(3),
                        fill=(255, 252, 243, 255), outline=ink, width=s(1.3))
    # emblem
    if symbol == "arrow":
        d.line((s(53), s(45), s(53), s(62)), fill=accent + (255,), width=s(3))
        d.line((s(46), s(56), s(53), s(63), s(60), s(56)),
               fill=accent + (255,), width=s(3), joint="curve")
    elif symbol == "lines":
        for i in range(3):
            d.line((s(41), s(48 + i * 8), s(65), s(48 + i * 8)),
                   fill=accent + (255,), width=s(2))
    elif symbol == "clip":
        d.rounded_rectangle((s(40), s(43), s(65), s(70)), radius=s(2),
                            outline=accent + (255,), width=s(2))
        d.rectangle((s(46), s(39), s(59), s(47)), fill=(250, 236, 204, 255),
                    outline=ink, width=s(1.2))
        for i in range(2):
            d.line((s(45), s(53 + i * 7), s(60), s(53 + i * 7)),
                   fill=accent + (255,), width=s(1.4))
    elif symbol == "person":
        d.ellipse((s(46), s(47), s(59), s(60)), fill=accent + (255,),
                  outline=ink, width=s(1.2))
        d.pieslice((s(39), s(58), s(66), s(80)), 180, 360,
                   fill=accent + (255,), outline=ink, width=s(1.2))
    elif symbol == "quote":
        for ox in (0, 10):
            d.arc((s(39 + ox), s(46), s(54 + ox), s(63)), 200, 340,
                  fill=accent + (255,), width=s(2))
            d.line((s(45 + ox), s(54), s(45 + ox), s(62)),
                   fill=accent + (255,), width=s(2))
    elif symbol == "gear":
        d.ellipse((s(46), s(48), s(61), s(63)), outline=accent + (255,),
                  width=s(2.3))
        d.ellipse((s(51), s(53), s(56), s(58)), fill=accent + (255,))
        for i in range(6):
            a = i * math.tau / 6
            d.line((s(53.5 + math.cos(a) * 8), s(55.5 + math.sin(a) * 8),
                    s(53.5 + math.cos(a) * 11), s(55.5 + math.sin(a) * 11)),
                   fill=accent + (255,), width=s(1.8))
    # highlight
    d.line((s(20), s(58), s(20), s(78)), fill=(255, 255, 255, 110), width=s(2))
    return im.resize((size, size), Image.LANCZOS)


def pc_icon(size=104):
    SS = size * 4
    im = Image.new("RGBA", (SS, SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    ink = (88, 62, 54, 255)
    s = lambda v: int(round(v * SS / 104))
    d.rounded_rectangle((s(10), s(20), s(94), s(74)), radius=s(8),
                        fill=(207, 228, 245, 255), outline=ink, width=s(2))
    d.rounded_rectangle((s(16), s(26), s(88), s(66)), radius=s(4),
                        fill=(255, 253, 247, 255), outline=(152, 182, 210, 255),
                        width=s(1.2))
    # jendela pastel
    d.rounded_rectangle((s(22), s(32), s(52), s(48)), radius=s(2),
                        fill=(250, 205, 216, 255))
    d.rounded_rectangle((s(56), s(32), s(82), s(48)), radius=s(2),
                        fill=(211, 236, 221, 255))
    d.rounded_rectangle((s(22), s(52), s(82), s(60)), radius=s(2),
                        fill=(245, 231, 194, 255))
    # stand
    d.polygon([(s(42), s(74)), (s(62), s(74)), (s(68), s(86)), (s(36), s(86))],
              fill=(238, 220, 201, 255), outline=ink)
    d.rounded_rectangle((s(30), s(86), s(74), s(92)), radius=s(3),
                        fill=(226, 203, 183, 255), outline=ink, width=s(1.2))
    d.ellipse((s(85), s(70), s(92), s(77)), fill=(246, 195, 100, 255))
    return im.resize((size, size), Image.LANCZOS)


def recycle_icon(size=104):
    SS = size * 4
    im = Image.new("RGBA", (SS, SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    ink = (78, 64, 70, 255)
    s = lambda v: int(round(v * SS / 104))
    # kantong
    d.rounded_rectangle((s(24), s(34), s(80), s(88)), radius=s(8),
                        fill=(206, 224, 244, 210), outline=ink, width=s(2))
    d.line((s(38), s(44), s(33), s(80)), fill=(255, 255, 255, 160), width=s(2))
    # tutup
    d.rounded_rectangle((s(21), s(27), s(83), s(37)), radius=s(4),
                        fill=(176, 203, 231, 255), outline=ink, width=s(1.8))
    d.rounded_rectangle((s(41), s(21), s(63), s(29)), radius=s(3),
                        fill=(222, 235, 248, 255), outline=ink, width=s(1.5))
    # simbol daur ulang
    d.arc((s(35), s(44), s(69), s(78)), 210, 330,
          fill=(55, 122, 112, 255), width=s(3))
    d.arc((s(35), s(44), s(69), s(78)), 330, 90,
          fill=(55, 122, 112, 255), width=s(3))
    d.arc((s(35), s(44), s(69), s(78)), 90, 210,
          fill=(55, 122, 112, 255), width=s(3))
    for a in (210, 330, 90):
        x = 52 + math.cos(math.radians(a)) * 17
        y = 61 + math.sin(math.radians(a)) * 17
        d.polygon([(s(x), s(y - 4)), (s(x + 4), s(y + 3)), (s(x - 4), s(y + 3))],
                  fill=(55, 122, 112, 255))
    return im.resize((size, size), Image.LANCZOS)


def file_icon(size=104):
    n = 4
    SS = size * n
    im = Image.new("RGBA", (SS, SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    ink = (88, 62, 54, 255)
    scale = SS / 104

    def s(v):
        return int(round(v * scale))

    d.rounded_rectangle((s(18), s(16), s(88), s(94)), radius=s(10),
                        fill=(102, 76, 66, 38))
    d.rounded_rectangle((s(16), s(12), s(86), s(90)), radius=s(8),
                        fill=(255, 252, 243, 255), outline=ink,
                        width=s(1.7))
    d.polygon([(s(62), s(12)), (s(86), s(36)), (s(62), s(36))],
              fill=(236, 226, 210, 255))
    d.line((s(62), s(12), s(62), s(36), s(86), s(36)),
           fill=ink, width=s(1.5), joint="curve")
    for i in range(4):
        y = 48 + i * 9
        d.line((s(28), s(y), s(74 - (i % 2) * 10), s(y)),
               fill=(178, 198, 214, 255), width=s(2.2))
    d.rounded_rectangle((s(28), s(76), s(54), s(84)), radius=s(4),
                        fill=(243, 208, 141, 255))
    return im.resize((size, size), Image.LANCZOS)


def make_icons():
    icons = {
        "icon_file.png": file_icon(),
        "icon_folder.png": folder_icon("folder", (174, 206, 238), "arrow"),
        "icon_arsip.png": folder_icon("arsip", (243, 208, 141), "lines"),
        "icon_unduhan.png": folder_icon("unduhan", (174, 206, 238), "arrow"),
        "icon_invoice.png": folder_icon("invoice", (247, 211, 143), "lines"),
        "icon_po.png": folder_icon("po", (240, 177, 146), "clip"),
        "icon_admin.png": folder_icon("admin", (184, 220, 197), "person"),
        "icon_penawaran.png": folder_icon("penawaran", (211, 190, 238), "quote"),
        "icon_spesifikasi.png": folder_icon("spesifikasi", (172, 216, 214), "gear"),
        "icon_thispc.png": pc_icon(),
        "icon_recycle.png": recycle_icon(),
    }
    for name, image in icons.items():
        image.save(IMAGES / name, optimize=True)


def make_banner():
    bg = Image.open(IMAGES / "wallpaper.png").convert("RGB")
    bg = bg.resize((600, 260), Image.LANCZOS)
    overlay = Image.new("RGBA", (600, 260), (255, 250, 240, 42))
    bg = Image.alpha_composite(bg.convert("RGBA"), overlay).convert("RGB")
    d = ImageDraw.Draw(bg)
    f_big = ImageFont.truetype(str(FONTS / "Fredoka-Bold.ttf"), 42)
    f_small = ImageFont.truetype(str(FONTS / "Fredoka-SemiBold.ttf"), 15)
    f_script = ImageFont.truetype(str(FONTS / "Parisienne-Regular.ttf"), 26)
    d.rounded_rectangle((28, 42, 572, 218), radius=18,
                        fill=(255, 250, 240, 218),
                        outline=(228, 199, 177, 255), width=2)
    d.text((54, 62), "Pastel Board", font=f_big, fill=(61, 44, 43, 255))
    d.text((56, 118), "Papan pastel untuk hari yang lembut.", font=f_small,
           fill=(104, 84, 78, 255))
    d.text((56, 145), "Quick links, tugas, kalender, timer, dan catatan.",
           font=f_small, fill=(128, 105, 98, 255))
    d.text((390, 168), "grow gently", font=f_script, fill=(184, 74, 74, 255))
    bg.save(ASSETS / "rmskin.bmp")


def main():
    IMAGES.mkdir(parents=True, exist_ok=True)
    base = gradient_row([(255, 248, 231), (252, 230, 237), (234, 244, 252)])
    im = base.convert("RGBA")
    im.alpha_composite(vertical_fade((W, H), 0, 64, (238, 246, 225)))
    im.alpha_composite(radial_glow((W, H), (p(520), p(60)), p(520),
                                   (255, 255, 245), 80))
    im.alpha_composite(radial_glow((W, H), (p(1500), p(80)), p(540),
                                   (255, 244, 248), 50))

    draw_garland(im, mirrored=False)
    draw_garland(im, mirrored=True)
    draw_cactus(im, 632, 88, 86)
    draw_cactus(im, 1310, 84, 74, flip=True)
    draw_cactus(im, 1382, 742, 54)
    draw_confetti(im)

    for name in CARDS:
        draw_card(im, name)

    # Ikon kecil di judul.
    card_icon(im, "quick", "star", 32 + 30, 52 + 30)
    card_icon(im, "top3", "sprout", 32 + 30, 360 + 30)
    card_icon(im, "focus", "flower", 472 + 30, 360 + 30)
    card_icon(im, "purchasing", "star", 32 + 30, 740 + 30)
    card_icon(im, "weekly", "sun", 472 + 30, 740 + 30)
    card_icon(im, "notes", "flower", 1422 + 30, 740 + 30)
    card_icon(im, "agenda", "flower", 1422 + 30, 520 + 30)

    baked_controls(im)

    # Strip dock bawah.
    fill_round(im, (500, 988, 900, 60), 22,
               (255, 252, 246, 190), outline=(240, 225, 204), width=1.2)
    leaf(im, 512, 1008, 20, 8, -0.9, (172, 205, 167))
    leaf(im, 524, 1018, 16, 7, -2.2, (196, 220, 180))
    flower(im, 1388, 1008, 7, (249, 194, 209), (244, 184, 84))
    sparkle(ImageDraw.Draw(im), p(1396), p(994), 3.0,
            (255, 255, 255), 220)

    # Bunga dan daun di sela-sela kartu.
    flower(im, 442, 330, 11, (249, 194, 209), (244, 184, 84))
    flower(im, 918, 724, 9, (209, 228, 246), (244, 184, 84))
    flower(im, 1400, 720, 10, (248, 198, 212), (244, 184, 84))
    leaf(im, 448, 300, 22, 9, -0.8, (167, 200, 160))
    leaf(im, 930, 700, 20, 8, 2.1, (167, 200, 160))
    sparkle(ImageDraw.Draw(im), p(440), p(290), 3.5, (255, 255, 255), 220)

    out = im.convert("RGB").resize((BASE_W, BASE_H), Image.LANCZOS)
    out.save(IMAGES / "wallpaper.png", optimize=True)

    make_icons()
    make_banner()

    print(f"wallpaper : {(IMAGES / 'wallpaper.png').stat().st_size} byte")
    print("ikon      : 9 berkas")
    print(f"banner    : {(ASSETS / 'rmskin.bmp').stat().st_size} byte")


if __name__ == "__main__":
    main()
