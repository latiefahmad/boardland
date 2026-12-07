"""Membuat wallpaper Cat Board.

Semua kartu, pita, rak kayu, kucing, tanaman, buku, dan tombol digambar ke
wallpaper 1920x1050. Teks dan nilai dinamis tetap dipasang oleh Rainmeter
lewat CatBoard.ini supaya tajam, bisa diedit, dan bisa berubah.

Jalankan dari akar repo:
    py CatBoard/source/scripts/make_assets.py
"""

from __future__ import annotations

import math
import random
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

from layout import (
    BADGE, BASE_H, BASE_W, CARDS, CATEGORY_STYLE, CLOCK, DESK_Y,
    POMO_BUTTON_H, POMO_BUTTON_Y, POMO_PANEL_H, POMO_PANEL_Y,
    POMO_TAB_H, POMO_TAB_Y, SHELF_H, SHELF_Y, SIGN, TARGET_ADD_Y,
    TARGET_BAR_Y, TARGET_CHIP_Y, TARGET_NAME_Y, TARGET_STEP_H,
    TARGET_STEP_TOP, TARGET_STEP_COUNT, TODO_ADD_Y, TODO_ROW_H, TODO_TOP,
)

ROOT = Path(__file__).resolve().parents[2]
IMAGES = ROOT / "skin" / "@Resources" / "Images"
CAT_IMAGES = ROOT / "source" / "assets" / "cats"
S = 2
W, H = BASE_W * S, BASE_H * S

INK = (75, 51, 40, 255)
INK_SOFT = (112, 84, 66, 255)
MUTED = (154, 126, 104, 255)
BROWN = (107, 74, 54, 255)
BROWN_DARK = (84, 56, 41, 255)
ORANGE = (232, 163, 61, 255)
ORANGE_DARK = (201, 128, 39, 255)
CREAM = (255, 249, 238, 255)
PAPER = (255, 250, 241, 255)
PAPER_EDGE = (216, 182, 139, 255)
PINK = (232, 154, 139, 255)
PINK_SOFT = (246, 205, 194, 255)
GREEN = (126, 158, 106, 255)
GREEN_SOFT = (205, 224, 190, 255)
BLUE = (126, 157, 184, 255)
PURPLE = (167, 139, 192, 255)
RED = (217, 119, 107, 255)
WOOD = (200, 156, 113, 255)
WOOD_LIGHT = (223, 185, 143, 255)
WOOD_DARK = (166, 120, 81, 255)
WALL_TOP = (250, 235, 216, 255)
WALL_BOTTOM = (243, 222, 195, 255)

ORANGE_PATCH = (224, 146, 74, 255)
CREAM_FUR = (252, 239, 218, 255)


def p(v):
    return int(round(v * S))


def box(b):
    x, y, w, h = b
    return (p(x), p(y), p(x + w), p(y + h))


def rgba(color, alpha=255):
    if isinstance(color, str):
        h = color.lstrip("#")
        return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)
    return (color[0], color[1], color[2], alpha)


def mix(a, b, t):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def lighten(color, t):
    return mix(color[:3], (255, 255, 255), t)


def darken(color, t):
    return mix(color[:3], (0, 0, 0), t)


def gradient_img(size, top, bottom):
    w, h = size
    im = Image.new("RGBA", (1, max(1, h)))
    d = ImageDraw.Draw(im)
    for y in range(h):
        t = y / max(1, h - 1)
        d.point((0, y), fill=rgba(mix(top, bottom, t)))
    return im.resize((w, h), Image.Resampling.NEAREST)


def fill_round(im, b, radius, fill, outline=None, width=2):
    d = ImageDraw.Draw(im)
    d.rounded_rectangle(box(b), radius=p(radius), fill=rgba(fill),
                        outline=rgba(outline) if outline else None,
                        width=p(width) if outline else 0)


def fill_round_gradient(im, b, radius, top, bottom, outline=None, width=2):
    x, y, w, h = b
    if w <= 0 or h <= 0:
        return
    g = gradient_img((p(w), p(h)), top[:3], bottom[:3])
    mask = Image.new("L", (p(w), p(h)), 0)
    md = ImageDraw.Draw(mask)
    md.rounded_rectangle((0, 0, p(w) - 1, p(h) - 1), radius=p(radius), fill=255)
    im.paste(g, (p(x), p(y)), mask)
    if outline:
        d = ImageDraw.Draw(im)
        d.rounded_rectangle(box(b), radius=p(radius), outline=rgba(outline),
                            width=p(width))


def soft_shadow(im, b, radius, offset=(0, 8), blur=10, alpha=46):
    x, y, w, h = b
    layer = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle(
        (p(x + offset[0]), p(y + offset[1]),
         p(x + w + offset[0]), p(y + h + offset[1])),
        radius=p(radius), fill=(90, 58, 38, alpha),
    )
    im.alpha_composite(layer.filter(ImageFilter.GaussianBlur(p(blur))))


def line(d, pts, fill, width=2, joint="curve"):
    d.line([(p(x), p(y)) for x, y in pts], fill=fill, width=p(width),
           joint=joint)


def dashed(d, start, end, fill, width=1.2, dash=5, gap=4):
    x1, y1 = start
    x2, y2 = end
    length = math.hypot(x2 - x1, y2 - y1)
    if length <= 0:
        return
    ux, uy = (x2 - x1) / length, (y2 - y1) / length
    t = 0.0
    while t < length:
        a = t
        b = min(length, t + dash)
        d.line((p(x1 + ux * a), p(y1 + uy * a),
                p(x1 + ux * b), p(y1 + uy * b)),
               fill=fill, width=p(width))
        t += dash + gap


def dot(d, cx, cy, r, fill):
    d.ellipse((p(cx - r), p(cy - r), p(cx + r), p(cy + r)), fill=fill)


def paw(im, cx, cy, size, color, alpha=255, rot=0.0):
    d = ImageDraw.Draw(im)
    layer = Image.new("RGBA", (p(size * 2.4), p(size * 2.4)), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    c = p(size * 1.2)
    main = rgba(color, alpha)
    ld.ellipse((c - p(size * 0.55), c - p(size * 0.1),
                c + p(size * 0.55), c + p(size * 0.72)), fill=main)
    for dx, dy, r in ((-0.52, -0.52, 0.26), (-0.18, -0.72, 0.24),
                      (0.20, -0.72, 0.24), (0.54, -0.48, 0.26)):
        ld.ellipse((c + p(size * (dx - r)), c + p(size * (dy - r)),
                    c + p(size * (dx + r)), c + p(size * (dy + r))),
                   fill=main)
    if rot:
        layer = layer.rotate(rot, resample=Image.Resampling.BICUBIC,
                             expand=False)
    im.alpha_composite(layer, (p(cx - size * 1.2), p(cy - size * 1.2)))


def sparkle(d, cx, cy, size, color, alpha=220):
    c = rgba(color, alpha)
    d.line((p(cx - size), p(cy), p(cx + size), p(cy)), fill=c, width=p(1.2))
    d.line((p(cx), p(cy - size), p(cx), p(cy + size)), fill=c, width=p(1.2))
    d.line((p(cx - size * 0.55), p(cy - size * 0.55),
            p(cx + size * 0.55), p(cy + size * 0.55)), fill=c, width=p(0.9))
    d.line((p(cx - size * 0.55), p(cy + size * 0.55),
            p(cx + size * 0.55), p(cy - size * 0.55)), fill=c, width=p(0.9))


def heart(d, cx, cy, size, color):
    c = rgba(color)
    r = size * 0.42
    d.ellipse((p(cx - size), p(cy - size * 0.65),
               p(cx), p(cy + size * 0.15)), fill=c)
    d.ellipse((p(cx), p(cy - size * 0.65),
               p(cx + size), p(cy + size * 0.15)), fill=c)
    d.polygon([(p(cx - size * 0.95), p(cy - size * 0.18)),
               (p(cx + size * 0.95), p(cy - size * 0.18)),
               (p(cx), p(cy + size * 0.95))], fill=c)


def leaf(im, cx, cy, length, width, angle, fill, outline=None):
    d = ImageDraw.Draw(im)
    pts = []
    steps = 18
    for i in range(steps + 1):
        t = i / steps
        x = (t - 0.5) * length
        y = math.sin(t * math.pi) * width * 0.5
        pts.append((x, y))
    for i in range(steps, -1, -1):
        t = i / steps
        x = (t - 0.5) * length
        y = -math.sin(t * math.pi) * width * 0.5
        pts.append((x, y))
    ca, sa = math.cos(angle), math.sin(angle)
    poly = [(p(cx + x * ca - y * sa), p(cy + x * sa + y * ca)) for x, y in pts]
    d.polygon(poly, fill=rgba(fill),
              outline=rgba(outline) if outline else None)
    if outline:
        d.line(poly + [poly[0]], fill=rgba(outline), width=p(1.1), joint="curve")


def plant(im, cx, base_y, size, pot_color=(203, 139, 100), flip=False):
    d = ImageDraw.Draw(im)
    s = size
    # pot
    pot_w = s * 0.62
    pot_h = s * 0.38
    top = base_y - pot_h
    poly = [(cx - pot_w * 0.46, top), (cx + pot_w * 0.46, top),
            (cx + pot_w * 0.34, base_y), (cx - pot_w * 0.34, base_y)]
    d.polygon([(p(x), p(y)) for x, y in poly], fill=rgba(pot_color),
              outline=BROWN, width=p(2.2))
    fill_round(im, (cx - pot_w * 0.53, top - s * 0.07, pot_w * 1.06, s * 0.11),
               5, lighten(pot_color, 0.12), BROWN, 2.2)
    # stems and leaves
    rnd = random.Random(int(cx * 10 + base_y))
    for i in range(7):
        a = -math.pi / 2 + rnd.uniform(-0.85, 0.85)
        ln = s * rnd.uniform(0.32, 0.6)
        ex = cx + math.cos(a) * ln * 0.55
        ey = top - s * 0.1 + math.sin(a) * ln * 0.65
        line(d, [(cx, top - s * 0.06), (ex, ey)],
             rgba((103, 135, 87)), 2.1)
        leaf(im, ex, ey, s * rnd.uniform(0.3, 0.44),
             s * rnd.uniform(0.14, 0.2), a + rnd.uniform(-0.4, 0.4),
             (127, 160, 105), (92, 122, 75))
    # small highlights
    dot(d, cx - pot_w * 0.12, top + pot_h * 0.55, s * 0.025,
        (255, 232, 210, 180))


def book(im, x, y, w, h, color, lean=0.0):
    if lean:
        layer = Image.new("RGBA", (p(w * 2), p(h * 2)), (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        ld.rounded_rectangle((p(w * 0.5), p(h * 0.5), p(w * 1.5), p(h * 1.5)),
                             radius=p(3), fill=rgba(color), outline=BROWN,
                             width=p(2))
        ld.line((p(w * 0.58), p(h * 0.58), p(w * 0.58), p(h * 1.42)),
                fill=rgba(lighten(color, 0.35)), width=p(2))
        layer = layer.rotate(lean, resample=Image.Resampling.BICUBIC,
                             expand=False)
        im.alpha_composite(layer, (p(x - w * 0.5), p(y - h * 0.5)))
        return
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((p(x), p(y), p(x + w), p(y + h)), radius=p(3),
                        fill=rgba(color), outline=BROWN, width=p(2))
    d.line((p(x + 5), p(y + 4), p(x + 5), p(y + h - 4)),
           fill=rgba(lighten(color, 0.35)), width=p(1.6))
    d.line((p(x + 9), p(y + 5), p(x + 9), p(y + h - 5)),
           fill=rgba(darken(color, 0.12)), width=p(1))


def book_stack(im, cx, base_y, size=1.0):
    cols = [(190, 126, 100), (226, 177, 104), (140, 166, 135),
            (173, 143, 183)]
    w = 96 * size
    h = 16 * size
    for i, c in enumerate(cols):
        yy = base_y - (i + 1) * h
        off = (i % 2) * 4 * size
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((p(cx - w / 2 + off), p(yy),
                             p(cx + w / 2 + off), p(yy + h * 0.86)),
                            radius=p(3), fill=rgba(c), outline=BROWN, width=p(2))
        d.line((p(cx - w / 2 + 8 + off), p(yy + 5),
                p(cx + w / 2 - 8 + off), p(yy + 5)),
               fill=rgba(lighten(c, 0.35)), width=p(1.2))
    # small leaf on top
    leaf(im, cx + 10, base_y - 4 * h - 2, 18 * size, 8 * size,
         -1.9, (127, 160, 105), (92, 122, 75))


def cat_head(im, cx, cy, size, fur, patch=None, happy=True,
             collar=False, outline=INK):
    d = ImageDraw.Draw(im)
    s = size
    # ears
    for sign in (-1, 1):
        ex = cx + sign * s * 0.46
        ey = cy - s * 0.34
        ear = [(ex - s * 0.22, ey + s * 0.12),
               (ex + sign * s * 0.06, ey - s * 0.42),
               (ex + s * 0.2, ey + s * 0.08)]
        d.polygon([(p(x), p(y)) for x, y in ear], fill=rgba(fur),
                  outline=rgba(outline))
        inner = [(ex - s * 0.1, ey + s * 0.06),
                 (ex + sign * s * 0.02, ey - s * 0.22),
                 (ex + s * 0.1, ey + s * 0.04)]
        d.polygon([(p(x), p(y)) for x, y in inner], fill=rgba(PINK_SOFT))
    # head
    d.ellipse((p(cx - s * 0.56), p(cy - s * 0.42),
               p(cx + s * 0.56), p(cy + s * 0.52)),
              fill=rgba(fur), outline=rgba(outline), width=p(2.6))
    # patch on the forehead, above the eyes
    if patch:
        d.ellipse((p(cx - s * 0.04), p(cy - s * 0.44),
                   p(cx + s * 0.5), p(cy - s * 0.08)),
                  fill=rgba(patch))
        d.arc((p(cx - s * 0.56), p(cy - s * 0.42),
               p(cx + s * 0.56), p(cy + s * 0.52)),
              200, 340, fill=rgba(outline), width=p(2.6))
    # cheeks
    d.ellipse((p(cx - s * 0.46), p(cy + s * 0.08),
               p(cx - s * 0.16), p(cy + s * 0.3)),
              fill=rgba((247, 177, 164, 100)))
    d.ellipse((p(cx + s * 0.16), p(cy + s * 0.08),
               p(cx + s * 0.46), p(cy + s * 0.3)),
              fill=rgba((247, 177, 164, 100)))
    # eyes
    if happy:
        for sign in (-1, 1):
            ex = cx + sign * s * 0.21
            d.arc((p(ex - s * 0.13), p(cy - s * 0.05),
                   p(ex + s * 0.13), p(cy + s * 0.12)),
                  200, 340, fill=rgba(outline), width=p(2.4))
    else:
        for sign in (-1, 1):
            dot(d, cx + sign * s * 0.21, cy + s * 0.02, s * 0.045, rgba(outline))
    # nose and mouth
    d.polygon([(p(cx - s * 0.045), p(cy + s * 0.14)),
               (p(cx + s * 0.045), p(cy + s * 0.14)),
               (p(cx), p(cy + s * 0.2))], fill=rgba((190, 112, 94)))
    d.arc((p(cx - s * 0.13), p(cy + s * 0.16),
           p(cx), p(cy + s * 0.3)), 0, 90, fill=rgba(outline), width=p(1.6))
    d.arc((p(cx), p(cy + s * 0.16),
           p(cx + s * 0.13), p(cy + s * 0.3)), 90, 180, fill=rgba(outline),
          width=p(1.6))
    # whiskers
    for sign in (-1, 1):
        for dy in (-0.02, 0.07):
            d.line((p(cx + sign * s * 0.28), p(cy + s * (0.19 + dy)),
                    p(cx + sign * s * 0.56), p(cy + s * (0.13 + dy))),
                   fill=rgba(outline, 180), width=p(1.1))
    if collar:
        # collar band and bell
        b = (cx - s * 0.4, cy + s * 0.47, cx + s * 0.4, cy + s * 0.64)
        d.rounded_rectangle((p(b[0]), p(b[1]), p(b[2]), p(b[3])),
                            radius=p(s * 0.06), fill=rgba((190, 96, 84)),
                            outline=rgba(outline), width=p(1.8))
        dot(d, cx, cy + s * 0.63, s * 0.09, rgba((235, 180, 79)))
        dot(d, cx - s * 0.025, cy + s * 0.61, s * 0.02,
            rgba((255, 244, 196)))


def sticker_cat(im, name, cx, base_y, height, rotate=0, dy=0):
    """Tempel kucing stiker dari source/assets/cats di atas permukaan."""
    src = CAT_IMAGES / name
    if not src.is_file():
        raise SystemExit(f"Gambar kucing tidak ditemukan: {src}")
    art = Image.open(src).convert("RGBA")
    h = p(height)
    w = round(art.width * h / art.height)
    art = art.resize((w, h), Image.Resampling.LANCZOS)
    if rotate:
        art = art.rotate(rotate, resample=Image.Resampling.BICUBIC,
                         expand=True)
    base_y = p(base_y + dy)

    # Bayangan hangat supaya kucing terlihat duduk di permukaan.
    sw, sh = round(w * 0.66), max(p(5), round(h * 0.1))
    shadow = Image.new("RGBA", (sw * 2, sh * 2), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    sd.ellipse((sw * 0.5, sh * 0.5, sw * 1.5, sh * 1.5), fill=(96, 62, 42, 85))
    shadow = shadow.filter(ImageFilter.GaussianBlur(p(4)))
    im.alpha_composite(shadow, (p(cx) - sw, base_y - sh))
    im.alpha_composite(art, (p(cx) - w // 2, base_y - h))


def sticker_icon(im, name, cx, bottom_y, height):
    """Tempel ikon stiker tanpa bayangan, rata bawah di bottom_y."""
    src = CAT_IMAGES / name
    if not src.is_file():
        raise SystemExit(f"Gambar kucing tidak ditemukan: {src}")
    art = Image.open(src).convert("RGBA")
    h = p(height)
    w = round(art.width * h / art.height)
    art = art.resize((w, h), Image.Resampling.LANCZOS)
    bottom_y = p(bottom_y)
    im.alpha_composite(art, (p(cx) - w // 2, bottom_y - h))


def wall(im):
    d = ImageDraw.Draw(im)
    g = gradient_img((W, H), WALL_TOP[:3], WALL_BOTTOM[:3])
    im.alpha_composite(g)
    # soft glow behind the shelf
    glow = Image.new("RGBA", im.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((p(200), p(-180), p(1720), p(420)), fill=(255, 249, 238, 120))
    im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(p(80))))
    # speckles and fibers
    rnd = random.Random(20261207)
    for _ in range(900):
        x = rnd.uniform(0, BASE_W)
        y = rnd.uniform(0, BASE_H)
        a = rnd.randint(12, 34)
        d.ellipse((p(x - 0.7), p(y - 0.7), p(x + 0.7), p(y + 0.7)),
                  fill=(151, 112, 76, a))
    # paw prints and tiny stars, kept away from card interiors
    for cx, cy, sz, rot, a in (
        (542, 84, 13, -18, 95), (900, 40, 10, 12, 80),
        (1550, 92, 14, 20, 80), (1750, 110, 9, -14, 70),
        (750, 222, 8, 8, 70), (1215, 80, 8, -8, 70),
        (1858, 250, 10, 22, 60), (62, 232, 9, -22, 60),
    ):
        paw(im, cx, cy, sz, (186, 143, 98), a, rot)
    for cx, cy, sz in ((860, 96, 7), (1470, 52, 5), (1720, 74, 6),
                       (720, 110, 4), (50, 160, 5)):
        sparkle(d, cx, cy, sz, (214, 168, 113), 150)
    # tiny hearts
    heart(d, 1190, 100, 5, (222, 162, 142, 100))
    heart(d, 1560, 42, 4, (222, 162, 142, 90))


def shelf(im):
    y = SHELF_Y
    # shadow under the plank
    soft_shadow(im, (0, y, BASE_W, SHELF_H), 8, offset=(0, 8), blur=12,
                alpha=60)
    fill_round_gradient(im, (0, y, BASE_W, SHELF_H), 8,
                        lighten(WOOD, 0.14), darken(WOOD, 0.05),
                        outline=BROWN_DARK, width=2.2)
    d = ImageDraw.Draw(im)
    d.line((p(10), p(y + 4), p(BASE_W - 10), p(y + 4)),
           fill=(255, 235, 205, 150), width=p(1.6))
    d.line((p(10), p(y + SHELF_H - 5), p(BASE_W - 10), p(y + SHELF_H - 5)),
           fill=(117, 79, 51, 160), width=p(2))
    rnd = random.Random(411)
    for _ in range(60):
        yy = y + rnd.uniform(7, SHELF_H - 8)
        x1 = rnd.uniform(0, BASE_W - 120)
        x2 = x1 + rnd.uniform(40, 220)
        d.line((p(x1), p(yy), p(x2), p(yy + rnd.uniform(-1, 1))),
               fill=(150, 105, 68, rnd.randint(28, 70)), width=p(1))
    # brackets
    for bx in (300, 1610):
        d.polygon([(p(bx), p(y + SHELF_H - 2)),
                   (p(bx + 58), p(y + SHELF_H - 2)),
                   (p(bx + 30), p(y + SHELF_H + 30))],
                  fill=rgba(darken(WOOD, 0.1)), outline=BROWN_DARK)
        d.line((p(bx + 10), p(y + SHELF_H + 2), p(bx + 30), p(y + SHELF_H + 24)),
               fill=(120, 82, 54, 130), width=p(1.4))


def desk(im):
    y = DESK_Y
    soft_shadow(im, (0, y, BASE_W, BASE_H - y), 4, offset=(0, 4), blur=8,
                alpha=70)
    fill_round_gradient(im, (0, y, BASE_W, BASE_H - y), 0,
                        lighten(WOOD, 0.05), darken(WOOD, 0.12),
                        outline=BROWN_DARK, width=2.4)
    d = ImageDraw.Draw(im)
    d.line((p(0), p(y + 4), p(BASE_W), p(y + 4)),
           fill=(255, 232, 195, 170), width=p(2))
    rnd = random.Random(908)
    for _ in range(80):
        yy = y + rnd.uniform(12, BASE_H - y - 8)
        x1 = rnd.uniform(0, BASE_W - 180)
        x2 = x1 + rnd.uniform(60, 300)
        d.line((p(x1), p(yy), p(x2), p(yy + rnd.uniform(-1.5, 1.5))),
               fill=(150, 105, 68, rnd.randint(25, 65)), width=p(1.1))
    # knots
    for kx, ky in ((420, 1005), (1180, 1030), (1680, 995)):
        d.ellipse((p(kx - 14), p(ky - 5), p(kx + 14), p(ky + 5)),
                  outline=(142, 96, 60, 90), width=p(1.3))
        d.ellipse((p(kx - 6), p(ky - 2), p(kx + 6), p(ky + 2)),
                  outline=(142, 96, 60, 80), width=p(1))


def card(im, name, tape="none", radius=22):
    x, y, w, h = CARDS[name]
    soft_shadow(im, (x, y, w, h), radius, offset=(0, 9), blur=13, alpha=52)
    fill_round_gradient(im, (x, y, w, h), radius,
                        lighten(PAPER, 0.02), (252, 241, 223),
                        outline=PAPER_EDGE, width=2.2)
    d = ImageDraw.Draw(im)
    # inner highlight
    d.arc((p(x + 18), p(y + 3), p(x + w - 18), p(y + 26)),
          200, 340, fill=(255, 255, 255, 120), width=p(1.2))
    # faint paper fibers
    rnd = random.Random(int(x * 7 + y))
    for _ in range(26):
        px = x + rnd.uniform(18, w - 18)
        py = y + rnd.uniform(18, h - 18)
        d.ellipse((p(px), p(py), p(px + 1.1), p(py + 1.1)),
                  fill=(177, 139, 98, 18))
    if tape == "clip":
        clip(im, x + 54, y - 14)
        clip(im, x + w - 54, y - 14)
    elif tape == "top":
        tape_strip(im, x + w / 2, y - 2, 104, -2)
    elif tape == "left":
        tape_strip(im, x + 60, y - 2, 92, -8)
    elif tape == "right":
        tape_strip(im, x + w - 54, y - 2, 92, 7)


def clip(im, cx, cy):
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((p(cx - 10), p(cy - 8), p(cx + 10), p(cy + 28)),
                        radius=p(5), fill=(178, 130, 87, 255),
                        outline=BROWN_DARK, width=p(2))
    d.rounded_rectangle((p(cx - 6), p(cy - 4), p(cx + 6), p(cy + 10)),
                        radius=p(3), fill=(231, 198, 157, 255),
                        outline=BROWN_DARK, width=p(1.2))
    d.line((p(cx), p(cy + 8), p(cx), p(cy + 22)),
           fill=(107, 74, 54, 180), width=p(1.4))
    d.ellipse((p(cx - 3), p(cy - 16), p(cx + 3), p(cy - 10)),
              fill=(107, 74, 54, 255))


def tape_strip(im, cx, cy, width, angle):
    layer = Image.new("RGBA", (p(width + 18), p(32)), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.rounded_rectangle((p(4), p(4), p(width + 14), p(28)),
                        radius=p(4), fill=(238, 207, 161, 205),
                        outline=(205, 165, 114, 210), width=p(1))
    for i in range(8):
        xx = 10 + i * (width / 8)
        d.line((p(xx), p(6), p(xx + 8), p(26)),
               fill=(255, 245, 224, 80), width=p(2))
    layer = layer.rotate(angle, resample=Image.Resampling.BICUBIC,
                         expand=False)
    im.alpha_composite(layer, (p(cx - width / 2 - 9), p(cy - 16)))


def clock_plaque(im):
    x, y, w, h = CLOCK
    soft_shadow(im, (x, y, w, h), 28, offset=(0, 10), blur=16, alpha=66)
    fill_round_gradient(im, (x, y, w, h), 28,
                        (113, 79, 58), (94, 64, 47),
                        outline=(70, 46, 33), width=2.6)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((p(x + 9), p(y + 9), p(x + w - 9), p(y + h - 9)),
                        radius=p(21), outline=(155, 113, 82, 120),
                        width=p(1.4))
    d.arc((p(x + 18), p(y + 8), p(x + w - 18), p(y + 54)),
          200, 340, fill=(255, 239, 213, 50), width=p(1.4))
    for sx in (x + 24, x + w - 24):
        dot(d, sx, y + 22, 3.2, (65, 43, 31, 255))
        dot(d, sx - 0.8, y + 21, 1.1, (177, 140, 103, 180))
    # small cat paws at the bottom corners
    paw(im, x + 30, y + h - 22, 7, (195, 156, 116), 90, -20)
    paw(im, x + w - 30, y + h - 22, 7, (195, 156, 116), 90, 20)


def target_sign(im):
    x, y, w, h = SIGN
    d = ImageDraw.Draw(im)
    # nail and strings
    dot(d, x + w / 2, y - 24, 5, (93, 64, 46, 255))
    dot(d, x + w / 2 - 1, y - 25, 1.6, (193, 155, 114, 180))
    line(d, [(x + w / 2, y - 20), (x + 20, y + 4)], (120, 86, 62, 230), 1.8)
    line(d, [(x + w / 2, y - 20), (x + w - 20, y + 4)], (120, 86, 62, 230), 1.8)
    soft_shadow(im, (x, y, w, h), 16, offset=(0, 7), blur=10, alpha=58)
    fill_round_gradient(im, (x, y, w, h), 16,
                        lighten(WOOD, 0.08), darken(WOOD, 0.08),
                        outline=BROWN_DARK, width=2.2)
    d.rounded_rectangle((p(x + 7), p(y + 7), p(x + w - 7), p(y + h - 7)),
                        radius=p(11), outline=(122, 84, 57, 160), width=p(1.2))
    # cat face on a soft cream circle
    fill_round(im, (x + 26, y + 50, 76, 62), 20,
               (255, 244, 226), (205, 161, 111), 1.8)
    sticker_icon(im, "cat-face.png", x + 64, y + 108, 54)
    # progress track
    fill_round(im, (x + 24, y + 114, w - 48, 8), 4,
               (242, 224, 200), (183, 141, 95), 1)
    # tiny decoration
    for i in range(3):
        dot(d, x + w - 28 - i * 7, y + 32, 1.5, (255, 226, 188, 130))


def quote_cat(im):
    x, y, w, h = CARDS["quote"]
    # cat peeking over the left side of the quote card
    sticker_icon(im, "cat-face.png", x + 88, y + 148, 78)
    d = ImageDraw.Draw(im)
    heart(d, x + 142, y + 38, 7, (226, 154, 139, 210))
    heart(d, x + 424, y + 30, 5, (226, 154, 139, 160))
    # little sparkles
    sparkle(d, x + 246, y + 34, 5, (224, 174, 116), 180)
    sparkle(d, x + w - 40, y + 116, 5, (224, 174, 116), 160)
    paw(im, x + w - 34, y + 66, 10, (205, 165, 120), 90, 20)
    # underline
    d.line((p(x + 300), p(y + 126), p(x + 438), p(y + 126)),
           fill=(215, 177, 132, 190), width=p(1.8))


def bubble(im):
    x, y, w, h = CARDS["cat"]
    bx, by = x + 18, y + 26
    bw, bh = 360, 142
    soft_shadow(im, (bx, by, bw, bh), 30, offset=(0, 7), blur=12, alpha=46)
    fill_round_gradient(im, (bx, by, bw, bh), 30,
                        (255, 251, 243), (252, 237, 216),
                        outline=(213, 176, 131), width=2.4)
    d = ImageDraw.Draw(im)
    # jahitan tipis di dalam kartu
    d.rounded_rectangle((p(bx + 9), p(by + 9),
                         p(bx + bw - 9), p(by + bh - 9)),
                        radius=p(22), outline=(205, 165, 120, 85),
                        width=p(1))
    # kilau tipis di bibir atas, sama seperti kartu lain
    d.arc((p(bx + 18), p(by + 3), p(bx + bw - 18), p(by + 26)),
          200, 340, fill=(255, 255, 255, 120), width=p(1.2))
    # tail
    tail = (252, 239, 221)
    tail_pts = [(p(bx + bw - 108), p(by + bh - 3)),
                (p(bx + bw - 48), p(by + bh - 3)),
                (p(bx + bw - 8), p(by + bh + 32))]
    d.polygon(tail_pts, fill=rgba(tail))
    d.line([(p(bx + bw - 108), p(by + bh)), tail_pts[2]],
           fill=(213, 176, 131, 255), width=p(2))
    d.line([(p(bx + bw - 48), p(by + bh)), tail_pts[2]],
           fill=(213, 176, 131, 255), width=p(2))
    # washi tape di bagian atas
    tape_strip(im, bx + bw / 2, by - 2, 88, -3)
    # book stack with the sticker cat sitting to its right
    book_stack(im, x + 420, y + 282, 0.82)
    sticker_cat(im, "cat-bottom.png", x + 512, y + 282, 95)
    sparkle(d, x + 392, y + 100, 5, (224, 174, 116), 180)


def calendar_ui(im):
    x, y, w, h = CARDS["calendar"]
    # header icon: little calendar with cat ears
    d = ImageDraw.Draw(im)
    ix, iy = x + 24, y + 16
    d.rounded_rectangle((p(ix + 2), p(iy + 3), p(ix + 24), p(iy + 24)),
                        radius=p(5), fill=(247, 213, 153),
                        outline=BROWN, width=p(1.8))
    d.line((p(ix + 2), p(iy + 9), p(ix + 24), p(iy + 9)),
           fill=BROWN, width=p(1.4))
    for dx in (8, 18):
        d.line((p(ix + dx), p(iy - 1), p(ix + dx), p(iy + 5)),
               fill=BROWN, width=p(2))
    # cat ears on top
    d.polygon([(p(ix + 6), p(iy + 3)), (p(ix + 9), p(iy - 3)),
               (p(ix + 12), p(iy + 3))], fill=(247, 213, 153, 255),
              outline=BROWN)
    d.polygon([(p(ix + 14), p(iy + 3)), (p(ix + 17), p(iy - 3)),
               (p(ix + 20), p(iy + 3))], fill=(247, 213, 153, 255),
              outline=BROWN)
    # nav arrows
    for cx, direction in ((x + 246, 1), (x + 428, -1)):
        line(d, [(cx + direction * 4, y + 23), (cx - direction * 4, y + 30),
                 (cx + direction * 4, y + 37)],
             (154, 108, 74, 245), 2.2)
    # gear
    gx, gy = x + 458, y + 30
    dot(d, gx, gy, 9, (255, 246, 229, 255))
    d.ellipse((p(gx - 9), p(gy - 9), p(gx + 9), p(gy + 9)),
              outline=(180, 139, 96, 255), width=p(1.3))
    for i in range(8):
        a = i * math.tau / 8
        d.line((p(gx + math.cos(a) * 6), p(gy + math.sin(a) * 6),
                p(gx + math.cos(a) * 10), p(gy + math.sin(a) * 10)),
               fill=(154, 108, 74, 230), width=p(1.6))
    dot(d, gx, gy, 2.6, (154, 108, 74, 255))
    # header underline
    dashed(d, (x + 22, y + 55), (x + w - 22, y + 55),
           (213, 177, 132, 130), 1, 5, 5)
    # event area divider
    dashed(d, (x + 22, y + 276), (x + w - 22, y + 276),
           (213, 177, 132, 120), 1, 5, 5)
    # plus button for adding event
    px, py = x + w - 30, y + 288
    dot(d, px, py, 11, (232, 163, 61, 255))
    d.line((p(px - 4), p(py), p(px + 4), p(py)), fill=(255, 250, 240, 255),
           width=p(1.8))
    d.line((p(px), p(py - 4), p(px), p(py + 4)), fill=(255, 250, 240, 255),
           width=p(1.8))
    # little paw watermark
    paw(im, x + w - 36, y + 338, 6, (210, 170, 125), 80, 18)


def todo_ui(im):
    x, y, w, h = CARDS["todo"]
    d = ImageDraw.Draw(im)
    # icon: check in a rounded square
    d.rounded_rectangle((p(x + 24), p(y + 16), p(x + 46), p(y + 38)),
                        radius=p(6), fill=(232, 163, 61),
                        outline=BROWN, width=p(1.8))
    d.line((p(x + 30), p(y + 27), p(x + 34), p(y + 32), p(x + 41), p(y + 22)),
           fill=(255, 250, 240, 255), width=p(2), joint="curve")
    # add button plus
    px, py = x + w - 28, y + 28
    dot(d, px, py, 13, (232, 163, 61, 255))
    d.line((p(px - 5), p(py), p(px + 5), p(py)), fill=(255, 250, 240, 255),
           width=p(2))
    d.line((p(px), p(py - 5), p(px), p(py + 5)), fill=(255, 250, 240, 255),
           width=p(2))
    # add field pill
    fill_round(im, (x + 20, y + TODO_ADD_Y, w - 40, 32), 16,
               (255, 251, 243), (217, 182, 139), 1.6)
    d.ellipse((p(x + w - 46), p(y + TODO_ADD_Y + 6),
               p(x + w - 26), p(y + TODO_ADD_Y + 26)),
              fill=(232, 163, 61, 255))
    d.line((p(x + w - 41), p(y + TODO_ADD_Y + 16),
            p(x + w - 31), p(y + TODO_ADD_Y + 16)),
           fill=(255, 250, 240, 255), width=p(1.8))
    d.line((p(x + w - 36), p(y + TODO_ADD_Y + 11),
            p(x + w - 36), p(y + TODO_ADD_Y + 21)),
           fill=(255, 250, 240, 255), width=p(1.8))
    # footer line
    dashed(d, (x + 22, y + 300), (x + w - 22, y + 300),
           (213, 177, 132, 120), 1, 5, 5)
    paw(im, x + w - 32, y + 300, 6, (210, 170, 125), 80, 18)


def target_ui(im):
    x, y, w, h = CARDS["target"]
    d = ImageDraw.Draw(im)
    # previous button
    bx = x + 26
    dot(d, bx, y + 30, 12, (255, 246, 229, 255))
    d.ellipse((p(bx - 12), p(y + 18), p(bx + 12), p(y + 42)),
              outline=(206, 166, 122, 255), width=p(1.2))
    d.line((p(bx + 4), p(y + 24), p(bx - 3), p(y + 30),
            p(bx + 4), p(y + 36)), fill=(140, 96, 62, 255),
           width=p(1.8), joint="curve")
    # name and date fields
    fill_round(im, (x + 22, y + TARGET_NAME_Y, 380, 36), 11,
               (255, 251, 243), (217, 182, 139), 1.5)
    fill_round(im, (x + 412, y + TARGET_NAME_Y, 226, 36), 11,
               (255, 251, 243), (217, 182, 139), 1.5)
    # tiny calendar icon in date field
    dx, dy = x + 602, y + TARGET_NAME_Y + 18
    d.rounded_rectangle((p(dx - 9), p(dy - 8), p(dx + 9), p(dy + 9)),
                        radius=p(3), outline=(154, 108, 74, 240), width=p(1.3))
    d.line((p(dx - 9), p(dy - 3), p(dx + 9), p(dy - 3)),
           fill=(154, 108, 74, 240), width=p(1.2))
    d.line((p(dx - 4), p(dy - 11), p(dx - 4), p(dy - 5)),
           fill=(154, 108, 74, 240), width=p(1.4))
    d.line((p(dx + 4), p(dy - 11), p(dx + 4), p(dy - 5)),
           fill=(154, 108, 74, 240), width=p(1.4))
    # category chips
    for i, (fill, border, _) in enumerate(CATEGORY_STYLE):
        fill_round(im, (x + 22 + i * 118, y + TARGET_CHIP_Y, 110, 30), 15,
                   rgba(fill), rgba(border), 1.4)
        dot(d, x + 40 + i * 118, y + TARGET_CHIP_Y + 15, 4,
            rgba(border))
    # Baris langkah digambar oleh meter di INI supaya baris kosong ikut
    # tersembunyi saat jumlah langkah sedikit.
    # add milestone field
    fill_round(im, (x + 22, y + TARGET_ADD_Y, w - 44, 32), 10,
               (255, 251, 243), (217, 182, 139), 1.4)
    d.line((p(x + 38), p(y + TARGET_ADD_Y + 16),
            p(x + 48), p(y + TARGET_ADD_Y + 16)),
           fill=(180, 137, 94, 220), width=p(1.8))
    d.line((p(x + 43), p(y + TARGET_ADD_Y + 11),
            p(x + 43), p(y + TARGET_ADD_Y + 21)),
           fill=(180, 137, 94, 220), width=p(1.8))
    # progress track, selebar kartu
    fill_round(im, (x + 22, y + TARGET_BAR_Y, w - 44, 10), 5,
               (240, 221, 196), (206, 171, 128), 1)
    # hint line
    dashed(d, (x + 22, y + 496), (x + w - 22, y + 496),
           (213, 177, 132, 100), 1, 5, 5)
    paw(im, x + w - 30, y + 486, 6, (210, 170, 125), 80, 18)


def pomodoro_ui(im):
    x, y, w, h = CARDS["pomodoro"]
    d = ImageDraw.Draw(im)
    # strawberry icon
    sx, sy = x + 34, y + 30
    d.polygon([(p(sx - 12), p(sy - 6)), (p(sx + 12), p(sy - 6)),
               (p(sx), p(sy + 15))], fill=(217, 119, 107, 255),
              outline=BROWN)
    for i in range(3):
        d.line((p(sx - 5 + i * 5), p(sy - 5), p(sx - 3 + i * 5), p(sy - 1)),
               fill=(255, 226, 214, 220), width=p(1.2))
    d.polygon([(p(sx - 8), p(sy - 9)), (p(sx), p(sy - 18)),
               (p(sx + 8), p(sy - 9))], fill=(126, 158, 106, 255),
              outline=(92, 122, 75))
    # tabs
    fill_round(im, (x + 24, y + POMO_TAB_Y, 240, POMO_TAB_H), 14,
               (255, 251, 243), (217, 182, 139), 1.5)
    fill_round(im, (x + 274, y + POMO_TAB_Y, 262, POMO_TAB_H), 14,
               (255, 251, 243), (217, 182, 139), 1.5)
    # active tab will be drawn by Rainmeter; add static soft track behind
    # timer panel
    soft_shadow(im, (x + 24, y + POMO_PANEL_Y, w - 48, POMO_PANEL_H), 18,
                offset=(0, 5), blur=8, alpha=48)
    fill_round_gradient(im, (x + 24, y + POMO_PANEL_Y, w - 48, POMO_PANEL_H),
                        18, (112, 78, 57), (93, 64, 47),
                        outline=(70, 46, 33), width=2.2)
    d.rounded_rectangle((p(x + 34), p(y + POMO_PANEL_Y + 10),
                         p(x + w - 34), p(y + POMO_PANEL_Y + POMO_PANEL_H - 10)),
                        radius=p(12), outline=(155, 113, 82, 90),
                        width=p(1.2))
    d.arc((p(x + 40), p(y + POMO_PANEL_Y + 4),
           p(x + w - 40), p(y + POMO_PANEL_Y + 44)),
          200, 340, fill=(255, 239, 213, 40), width=p(1.2))
    # start button
    soft_shadow(im, (x + 24, y + POMO_BUTTON_Y, w - 48, POMO_BUTTON_H), 16,
                offset=(0, 5), blur=8, alpha=50)
    fill_round_gradient(im, (x + 24, y + POMO_BUTTON_Y, w - 48, POMO_BUTTON_H),
                        16, (242, 177, 70), (224, 144, 42),
                        outline=(181, 112, 29), width=2)
    d.line((p(x + 42), p(y + POMO_BUTTON_Y + 7),
            p(x + w - 42), p(y + POMO_BUTTON_Y + 7)),
           fill=(255, 226, 163, 120), width=p(1.4))
    # timer progress track
    fill_round(im, (x + 24, y + 326, w - 48, 8), 4,
               (239, 220, 194), (209, 173, 130), 1)
    # reset icon di kanan bawah, di bawah baris petunjuk
    rx, ry = x + w - 34, y + 370
    d.arc((p(rx - 8), p(ry - 8), p(rx + 8), p(ry + 8)),
          30, 300, fill=(154, 108, 74, 220), width=p(1.8))
    d.polygon([(p(rx + 5), p(ry - 10)), (p(rx + 11), p(ry - 6)),
               (p(rx + 4), p(ry - 3))], fill=(154, 108, 74, 220))
    paw(im, x + 28, y + h - 26, 6, (210, 170, 125), 80, -18)


def desk_art(im):
    # books and a small plant on the desk, leaving the center for labels
    book_stack(im, 118, DESK_Y + 76, 0.9)
    plant(im, BASE_W - 74, DESK_Y + 82, 92, (190, 126, 94))
    paw(im, 300, DESK_Y + 48, 8, (176, 128, 84), 70, -16)
    paw(im, 1420, DESK_Y + 58, 7, (176, 128, 84), 60, 18)


def main():
    IMAGES.mkdir(parents=True, exist_ok=True)
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    wall(im)
    shelf(im)
    desk(im)
    # cards
    card(im, "calendar", tape="clip")
    card(im, "todo", tape="left")
    card(im, "quote", tape="top")
    card(im, "target", tape="top")
    card(im, "pomodoro", tape="right")
    # card controls
    calendar_ui(im)
    todo_ui(im)
    quote_cat(im)
    target_ui(im)
    pomodoro_ui(im)
    # top shelf objects
    clock_plaque(im)
    target_sign(im)
    plant(im, 48, SHELF_Y + 4, 88, (201, 137, 100))
    plant(im, BASE_W - 48, SHELF_Y + 4, 92, (195, 130, 96))
    # books leaning between sign and cats
    book(im, 846, 138, 28, 62, (173, 143, 183))
    book(im, 878, 128, 24, 72, (226, 177, 104))
    book(im, 908, 142, 26, 58, (140, 166, 135))
    book(im, 936, 132, 22, 68, (190, 126, 100), lean=-9)
    # sticker cats on the shelf. Pizza dan kucing merah dimiringkan sedikit
    # supaya telapak kakinya menempel di papan, bukan melayang di atasnya.
    sticker_cat(im, "cat-pink.png", 1038, SHELF_Y + 2, 112)
    sticker_cat(im, "cat-pizza.png", 1243, SHELF_Y + 2, 118,
                rotate=5, dy=3)
    sticker_cat(im, "cat-red.png", 1452, SHELF_Y + 2, 104,
                rotate=-8, dy=2)
    sticker_cat(im, "cat-white.png", 1660, SHELF_Y + 2, 114)
    # badge
    bx, by, bw, bh = BADGE
    soft_shadow(im, (bx, by, bw, bh), 15, offset=(0, 3), blur=5, alpha=36)
    fill_round(im, (bx, by, bw, bh), 15, (255, 249, 238),
               (217, 182, 139), 1.8)
    paw(im, bx + 18, by + 15, 5, (196, 148, 100), 140, -12)
    # bubble and sitting cat
    bubble(im)
    # desk art
    desk_art(im)
    # output
    out = im.convert("RGB").resize((BASE_W, BASE_H), Image.Resampling.LANCZOS)
    out.save(IMAGES / "wallpaper.png", optimize=True)
    print(f"wallpaper.png: {IMAGES / 'wallpaper.png'} "
          f"({(IMAGES / 'wallpaper.png').stat().st_size} byte)")


if __name__ == "__main__":
    main()
