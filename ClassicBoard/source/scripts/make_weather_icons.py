"""Membuat ikon cuaca flat untuk Classic Board.

Gaya mengikuti set ikon cuaca datar: awan putih dengan alas biru muda,
matahari dan bulan kuning, hujan biru, awan badai gelap, kabut, dan
salju. Semua ikon digambar pada kanvas 4x lalu diperkecil ke 256x256
agar tepinya halus.

Jalankan dari akar repo:
    py ClassicBoard/source/scripts/make_weather_icons.py
"""

from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
ICONS = ROOT / "skin" / "@Resources" / "Images" / "Ikon"

SIZE = 256
SS = 4
CANVAS = SIZE * SS

CLOUD = (255, 255, 255, 255)
CLOUD_SHADE = (214, 229, 244, 255)
STORM = (88, 103, 124, 255)
SUN = (255, 197, 49, 255)
MOON = (255, 209, 92, 255)
RAIN = (74, 144, 217, 255)
BOLT = (255, 197, 49, 255)
FOG = (143, 166, 188, 255)
SNOW = (104, 177, 230, 255)
STAR = (255, 197, 62, 255)
SHADOW = (90, 120, 150, 38)


def q(value: float) -> int:
    return int(round(value * SS))


def rect(x0: float, y0: float, x1: float, y1: float):
    return (q(x0), q(y0), q(x1), q(y1))


def circle(d: ImageDraw.ImageDraw, cx: float, cy: float, r: float,
           fill) -> None:
    d.ellipse(rect(cx - r, cy - r, cx + r, cy + r), fill=fill)


def capsule(d: ImageDraw.ImageDraw, x1: float, y1: float, x2: float,
            y2: float, width: float, fill) -> None:
    d.line((q(x1), q(y1), q(x2), q(y2)), fill=fill,
           width=max(1, q(width)))
    r = width / 2
    circle(d, x1, y1, r, fill)
    circle(d, x2, y2, r, fill)


# Siluet awan: punggung kiri, puncak besar, sisi kanan membulat, dan
# alas rata dengan sudut lembut.
_CLOUD_PATH = [
    ("M", (19.35, 10.04)),
    ("C", (18.67, 6.59), (15.64, 4.00), (12.00, 4.00)),
    ("C", (9.11, 4.00), (6.60, 5.64), (5.35, 8.04)),
    ("C", (2.34, 8.36), (0.00, 10.91), (0.00, 14.00)),
    ("C", (0.00, 17.31), (2.69, 20.00), (6.00, 20.00)),
    ("L", (19.00, 20.00)),
    ("C", (21.76, 20.00), (24.00, 17.76), (24.00, 15.00)),
    ("C", (24.00, 12.36), (21.95, 10.22), (19.35, 10.04)),
    ("Z", ()),
]


def bezier(p0, p1, p2, p3, steps: int = 20):
    points = []
    for i in range(steps + 1):
        t = i / steps
        u = 1 - t
        points.append((
            u ** 3 * p0[0] + 3 * u * u * t * p1[0] +
            3 * u * t * t * p2[0] + t ** 3 * p3[0],
            u ** 3 * p0[1] + 3 * u * u * t * p1[1] +
            3 * u * t * t * p2[1] + t ** 3 * p3[1],
        ))
    return points


def cloud_points(box):
    x, y, w, h = box
    points = []
    current = None
    for segment in _CLOUD_PATH:
        if segment[0] == "M":
            current = segment[1]
            points.append(current)
        elif segment[0] == "L":
            current = segment[1]
            points.append(current)
        elif segment[0] == "C":
            sampled = bezier(current, segment[1], segment[2],
                             segment[3])
            points.extend(sampled[1:])
            current = segment[3]
    return [
        (x + px / 24 * w, y + (py - 4) / 16 * h)
        for px, py in points
    ]


def cloud_mask(box) -> Image.Image:
    mask = Image.new("L", (CANVAS, CANVAS), 0)
    ImageDraw.Draw(mask).polygon(
        [(q(px), q(py)) for px, py in cloud_points(box)], fill=255)
    return mask


def draw_cloud(im: Image.Image, box, fill=None, shade=None,
               shadow=True) -> None:
    fill = CLOUD if fill is None else fill
    shade = CLOUD_SHADE if shade is None and fill == CLOUD else shade
    mask = cloud_mask(box)
    if shadow:
        soft = mask.filter(ImageFilter.GaussianBlur(q(3.2)))
        layer = Image.new("RGBA", im.size, SHADOW)
        layer.putalpha(soft)
        im.alpha_composite(layer, (0, q(4)))
    if shade is not None:
        lower = (box[0], box[1] + box[3] * 0.10, box[2], box[3])
        layer = Image.new("RGBA", im.size, shade)
        layer.putalpha(cloud_mask(lower))
        im.alpha_composite(layer)
    layer = Image.new("RGBA", im.size, fill)
    layer.putalpha(mask)
    im.alpha_composite(layer)


def draw_sun(im: Image.Image, cx: float, cy: float, r: float,
             rays=True, ray_gap=1.30, ray_len=1.80,
             ray_w=0.26) -> None:
    d = ImageDraw.Draw(im)
    if rays:
        for k in range(8):
            ang = math.radians(45 * k)
            ca, sa = math.cos(ang), math.sin(ang)
            capsule(d,
                    cx + r * ray_gap * ca, cy + r * ray_gap * sa,
                    cx + r * ray_len * ca, cy + r * ray_len * sa,
                    r * ray_w, SUN)
    circle(d, cx, cy, r, SUN)


def draw_moon(im: Image.Image, cx: float, cy: float, r: float,
              stars=()) -> None:
    mask = Image.new("L", (CANVAS, CANVAS), 0)
    md = ImageDraw.Draw(mask)
    md.ellipse(rect(cx - r, cy - r, cx + r, cy + r), fill=255)

    cut_cx = cx + 0.42 * r
    cut_cy = cy - 0.18 * r
    cut_r = 0.90 * r
    md.ellipse(rect(cut_cx - cut_r, cut_cy - cut_r,
                    cut_cx + cut_r, cut_cy + cut_r), fill=0)

    layer = Image.new("RGBA", im.size, MOON)
    layer.putalpha(mask)
    im.alpha_composite(layer)

    d = ImageDraw.Draw(im)
    for sx, sy, sr in stars:
        points = []
        for k in range(8):
            ang = math.radians(45 * k)
            rad = sr if k % 2 == 0 else sr * 0.26
            points.append((sx + rad * math.cos(ang),
                           sy + rad * math.sin(ang)))
        d.polygon([(q(x), q(y)) for x, y in points], fill=STAR)


def draw_rain(im: Image.Image, xs, top: float, length: float,
              width: float = 13, slant: float = 7) -> None:
    d = ImageDraw.Draw(im)
    for x in xs:
        capsule(d, x + slant, top, x - slant, top + length, width, RAIN)


def draw_snow(im: Image.Image, xs, top: float, r: float = 16) -> None:
    d = ImageDraw.Draw(im)
    for x in xs:
        for ang in (0, 60, 120):
            rad = math.radians(ang)
            dx, dy = r * math.cos(rad), r * math.sin(rad)
            capsule(d, x - dx, top - dy, x + dx, top + dy, 6, SNOW)
        circle(d, x, top, 3, SNOW)


def draw_fog(im: Image.Image) -> None:
    d = ImageDraw.Draw(im)
    for y, x1, x2, width in (
        (174, 48, 216, 12),
        (202, 76, 230, 12),
        (230, 56, 200, 12),
    ):
        capsule(d, x1, y, x2, y, width, FOG)


def draw_bolt(im: Image.Image, dx: float = 0, dy: float = 0) -> None:
    d = ImageDraw.Draw(im)
    points = [
        (142 + dx, 150 + dy),
        (106 + dx, 208 + dy),
        (130 + dx, 208 + dy),
        (116 + dx, 246 + dy),
        (164 + dx, 190 + dy),
        (138 + dx, 190 + dy),
        (156 + dx, 150 + dy),
    ]
    d.polygon([(q(x), q(y)) for x, y in points], fill=BOLT)


def weather_icon(kind: str) -> Image.Image:
    im = Image.new("RGBA", (CANVAS, CANVAS), (0, 0, 0, 0))

    if kind == "cerah":
        draw_sun(im, 128, 128, 58, ray_len=1.78)
    elif kind == "cerah-malam":
        draw_moon(im, 120, 128, 64, stars=((206, 74, 7),
                                          (216, 176, 7)))
    elif kind == "cerah-berawan":
        draw_sun(im, 186, 68, 42, ray_len=1.55)
        draw_cloud(im, (4, 96, 178, 120))
    elif kind == "malam-berawan":
        draw_moon(im, 190, 68, 42, stars=((232, 44, 7),))
        draw_cloud(im, (4, 96, 178, 120))
    elif kind == "berawan":
        draw_cloud(im, (18, 64, 220, 146))
    elif kind == "mendung":
        draw_cloud(im, (90, 22, 146, 104))
        draw_cloud(im, (8, 82, 208, 138))
    elif kind == "gerimis":
        draw_cloud(im, (20, 30, 216, 144))
        draw_rain(im, [76, 128, 180], 188, 28, 9, 5)
    elif kind == "hujan":
        draw_cloud(im, (20, 30, 216, 144))
        draw_rain(im, [76, 128, 180], 186, 40, 12, 7)
    elif kind == "hujan-lebat":
        draw_cloud(im, (20, 24, 216, 144))
        draw_rain(im, [60, 102, 144, 186], 180, 52, 12, 8)
    elif kind == "hujan-lokal":
        draw_sun(im, 190, 66, 38, ray_len=1.55)
        draw_cloud(im, (4, 94, 176, 118))
        draw_rain(im, [66, 110, 154], 216, 30, 10, 5)
    elif kind == "malam-hujan":
        draw_moon(im, 192, 66, 40, stars=((232, 44, 6),))
        draw_cloud(im, (4, 94, 176, 118))
        draw_rain(im, [66, 110, 154], 216, 30, 10, 5)
    elif kind == "badai":
        draw_cloud(im, (16, 22, 214, 146), fill=STORM, shade=None,
                   shadow=False)
        draw_bolt(im)
    elif kind == "badai-hujan":
        draw_cloud(im, (16, 22, 214, 146), fill=STORM, shade=None,
                   shadow=False)
        draw_rain(im, [62, 96], 178, 36, 10, 5)
        draw_rain(im, [186], 184, 30, 10, 5)
        draw_bolt(im)
    elif kind == "kabut":
        draw_cloud(im, (20, 20, 216, 136))
        draw_fog(im)
    elif kind == "salju":
        draw_cloud(im, (20, 30, 216, 144))
        draw_snow(im, [72, 128, 184], 204, 16)
    else:
        raise ValueError(kind)

    return im.resize((SIZE, SIZE), Image.LANCZOS)


KINDS = (
    "cerah", "cerah-malam", "cerah-berawan", "malam-berawan",
    "berawan", "mendung", "gerimis", "hujan", "hujan-lebat",
    "hujan-lokal", "malam-hujan", "badai", "badai-hujan",
    "kabut", "salju",
)


def main() -> None:
    ICONS.mkdir(parents=True, exist_ok=True)
    for kind in KINDS:
        weather_icon(kind).save(ICONS / f"cuaca-{kind}.png")
        print("ikon", kind)


if __name__ == "__main__":
    main()
