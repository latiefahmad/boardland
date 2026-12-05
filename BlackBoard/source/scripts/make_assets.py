"""Buat aset gambar Black Board dari gambar referensi.

Masukan:
  source/reference/konsep.jpg     mockup terisi (acuan tata letak)
  source/reference/wallpaper.jpg  wallpaper kosong 1672x941

Keluaran:
  skin/@Resources/Images/wallpaper.jpg   1920x1080
  skin/@Resources/Images/media.png       pill pemutar musik (2x)
  skin/@Resources/Images/cover-mask.png  masker sampul bulat
  skin/@Resources/Images/tombol-*.png    tombol timer
  skin/@Resources/Images/ikon-*.png      ikon tombol cepat
  skin/@Resources/Images/foto1..3.png    foto galeri bawaan
  source/assets/rmskin.bmp               banner installer

Jalankan dari akar repo:
    py BlackBoard/source/scripts/make_assets.py
"""

from __future__ import annotations

import os
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[2]
REF = ROOT / "source" / "reference"
ASSETS = ROOT / "source" / "assets"
FONTS = ASSETS / "fonts"
IMAGES = ROOT / "skin" / "@Resources" / "Images"

WALLPAPER = REF / "wallpaper.jpg"
KONSEP = REF / "konsep.jpg"

BASE_W, BASE_H = 1920, 1080
PURPLE = (177, 140, 255)
INK = (42, 33, 64)
TEXT = (245, 241, 255)


def font(name: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONTS / name), size)


def lerp(a: tuple[int, int, int], b: tuple[int, int, int], t: float) -> tuple[int, int, int]:
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(3))


def rounded_mask(size: tuple[int, int], radius: int, supersample: int = 4) -> Image.Image:
    mask = Image.new("L", (size[0] * supersample, size[1] * supersample), 0)
    draw = ImageDraw.Draw(mask)
    draw.rounded_rectangle(
        (0, 0, size[0] * supersample - 1, size[1] * supersample - 1),
        radius=radius * supersample,
        fill=255,
    )
    return mask.resize(size, Image.LANCZOS)


def circle_mask(size: tuple[int, int], supersample: int = 4) -> Image.Image:
    mask = Image.new("L", (size[0] * supersample, size[1] * supersample), 0)
    draw = ImageDraw.Draw(mask)
    draw.ellipse(
        (0, 0, size[0] * supersample - 1, size[1] * supersample - 1),
        fill=255,
    )
    return mask.resize(size, Image.LANCZOS)


def make_wallpaper() -> None:
    source = Image.open(WALLPAPER).convert("RGB")
    out = source.resize((BASE_W, BASE_H), Image.LANCZOS)
    IMAGES.mkdir(parents=True, exist_ok=True)
    out.save(IMAGES / "wallpaper.jpg", quality=92, subsampling=1, optimize=True)
    print("wallpaper:", out.size, (IMAGES / "wallpaper.jpg").stat().st_size, "byte")


def make_media_pill() -> None:
    width, height = 683 * 2, 76 * 2
    big = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    draw = ImageDraw.Draw(big)

    # Gradien ungu terang, sama seperti pil pada konsep.
    for x in range(width):
        t = x / (width - 1)
        color = lerp((190, 163, 255), (176, 149, 249), t)
        draw.line((x, 0, x, height), fill=color + (255,))

    # Kilau lembut di bagian atas dan bayangan tipis di bawah.
    shine = Image.new("RGBA", big.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shine)
    sd.ellipse(
        (-width * 0.18, -height * 1.55, width * 1.18, height * 0.82),
        fill=(255, 255, 255, 46),
    )
    shine = shine.filter(ImageFilter.GaussianBlur(height * 0.16))
    big = Image.alpha_composite(big, shine)

    shade = Image.new("RGBA", big.size, (0, 0, 0, 0))
    shd = ImageDraw.Draw(shade)
    shd.ellipse(
        (-width * 0.2, height * 0.72, width * 1.2, height * 2.25),
        fill=(73, 45, 128, 28),
    )
    shade = shade.filter(ImageFilter.GaussianBlur(height * 0.22))
    big = Image.alpha_composite(big, shade)

    mask = rounded_mask(big.size, 76)
    big.putalpha(mask)

    border = Image.new("RGBA", big.size, (0, 0, 0, 0))
    bd = ImageDraw.Draw(border)
    bd.rounded_rectangle(
        (3, 3, width - 4, height - 4),
        radius=73,
        outline=(239, 231, 255, 110),
        width=3,
    )
    big = Image.alpha_composite(big, border)

    big.save(IMAGES / "media.png", optimize=True)
    print("media.png:", big.size)


def make_cover_mask() -> None:
    size = (128, 128)
    out = Image.new("RGBA", size, (255, 255, 255, 255))
    out.putalpha(circle_mask(size, 6))
    out.save(IMAGES / "cover-mask.png")
    print("cover-mask.png:", out.size)


def draw_icon(draw: ImageDraw.ImageDraw, kind: str, box: tuple[float, float, float, float],
              color: tuple[int, int, int, int]) -> None:
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    cx, cy = x0 + w / 2, y0 + h / 2
    stroke = max(2, round(min(w, h) * 0.07))

    if kind == "play":
        r = min(w, h) * 0.20
        draw.polygon(
            [(cx - r * 0.55, cy - r), (cx + r * 1.05, cy), (cx - r * 0.55, cy + r)],
            fill=color,
        )
    elif kind == "pause":
        bar_w = min(w, h) * 0.085
        bar_h = min(w, h) * 0.36
        gap = min(w, h) * 0.11
        for dx in (-gap / 2 - bar_w / 2, gap / 2 + bar_w / 2):
            draw.rounded_rectangle(
                (cx + dx - bar_w / 2, cy - bar_h / 2, cx + dx + bar_w / 2, cy + bar_h / 2),
                radius=bar_w / 3,
                fill=color,
            )
    elif kind == "reset":
        import math
        r = min(w, h) * 0.29
        ring = max(3, round(min(w, h) * 0.095))
        # Busur hampir penuh dengan celah di kanan.
        draw.arc((cx - r, cy - r, cx + r, cy + r), start=55, end=305,
                 fill=color, width=ring)
        # Kepala panah di ujung atas busur, mengarah searah jarum jam.
        angle = math.radians(305)
        ex, ey = cx + math.cos(angle) * r, cy + math.sin(angle) * r
        tx, ty = -math.sin(angle), math.cos(angle)
        nx, ny = math.cos(angle), math.sin(angle)
        size = min(w, h) * 0.21
        bx, by = ex - tx * size * 0.3, ey - ty * size * 0.3
        half = size * 0.66
        draw.polygon(
            [
                (ex + tx * size, ey + ty * size),
                (bx + nx * half, by + ny * half),
                (bx - nx * half, by - ny * half),
            ],
            fill=color,
        )
    elif kind == "skip":
        r = min(w, h) * 0.17
        draw.polygon([(cx - r, cy - r), (cx + r * 0.35, cy), (cx - r, cy + r)], fill=color)
        draw.rounded_rectangle(
            (cx + r * 0.5, cy - r, cx + r * 0.5 + stroke, cy + r),
            radius=stroke / 2,
            fill=color,
        )
    elif kind == "sun":
        r = min(w, h) * 0.13
        draw.ellipse((cx - r, cy - r, cx + r, cy + r), fill=color)
        import math
        for i in range(8):
            angle = math.radians(i * 45)
            rr = min(w, h) * 0.27
            ex, ey = cx + math.cos(angle) * rr, cy + math.sin(angle) * rr
            sx, sy = cx + math.cos(angle) * rr * 0.55, cy + math.sin(angle) * rr * 0.55
            draw.line((sx, sy, ex, ey), fill=color, width=stroke)
    elif kind == "volume":
        r = min(w, h) * 0.20
        draw.polygon(
            [(cx - r * 1.05, cy - r * 0.45), (cx - r * 0.5, cy - r * 0.45),
             (cx + r * 0.1, cy - r), (cx + r * 0.1, cy + r),
             (cx - r * 0.5, cy + r * 0.45), (cx - r * 1.05, cy + r * 0.45)],
            fill=color,
        )
        draw.arc((cx - r * 0.3, cy - r * 0.8, cx + r * 1.35, cy + r * 0.8),
                 start=-55, end=55, fill=color, width=stroke)
        draw.arc((cx - r * 0.3, cy - r * 1.25, cx + r * 1.9, cy + r * 1.25),
                 start=-50, end=50, fill=color, width=stroke)
    elif kind == "music":
        r = min(w, h) * 0.13
        draw.ellipse((cx - r * 1.4, cy + r * 0.9, cx + r * 0.1, cy + r * 2.1), fill=color)
        draw.rounded_rectangle(
            (cx - r * 0.1, cy - r * 1.5, cx - r * 0.1 + stroke, cy + r * 1.7),
            radius=stroke / 2,
            fill=color,
        )
        draw.polygon(
            [(cx - r * 0.1 + stroke, cy - r * 1.5), (cx + r * 1.25, cy - r * 1.15),
             (cx + r * 1.25, cy - r * 0.55), (cx - r * 0.1 + stroke, cy - r * 0.9)],
            fill=color,
        )


def draw_reset_icon(draw: ImageDraw.ImageDraw, size: int,
                    color: tuple[int, int, int, int]) -> None:
    """Ikon atur ulang: glyph Refresh bawaan Windows, dengan cadangan vektor."""
    font_path = Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts" / "segmdl2.ttf"
    if font_path.is_file():
        font = ImageFont.truetype(str(font_path), round(size * 0.45))
        draw.text((size / 2, size / 2), "\ue72c", font=font,
                  fill=color, anchor="mm")
        return
    draw_icon(draw, "reset", (size * 0.24, size * 0.24, size * 0.76, size * 0.76),
              color)


def make_timer_buttons() -> None:
    specs = (
        ("tombol-reset.png", 62, "reset"),
        ("tombol-play.png", 78, "play"),
        ("tombol-pause.png", 78, "pause"),
        ("tombol-skip.png", 62, "skip"),
    )
    for name, display, kind in specs:
        size = display * 3
        big = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        draw = ImageDraw.Draw(big)
        for y in range(size):
            t = y / (size - 1)
            color = lerp((205, 180, 255), (147, 112, 235), t)
            draw.line((0, y, size, y), fill=color + (255,))
        mask = circle_mask((size, size), 4)
        big.putalpha(mask)

        shine = Image.new("RGBA", big.size, (0, 0, 0, 0))
        sd = ImageDraw.Draw(shine)
        sd.ellipse(
            (size * 0.15, size * 0.05, size * 0.85, size * 0.48),
            fill=(255, 255, 255, 56),
        )
        shine = shine.filter(ImageFilter.GaussianBlur(size * 0.035))
        shine.putalpha(Image.composite(shine.getchannel("A"), Image.new("L", big.size, 0), mask))
        big = Image.alpha_composite(big, shine)

        d = ImageDraw.Draw(big)
        if kind == "reset":
            draw_reset_icon(d, size, INK + (255,))
        else:
            draw_icon(d, kind, (size * 0.24, size * 0.24, size * 0.76, size * 0.76),
                      INK + (255,))
        out = big.resize((display * 2, display * 2), Image.LANCZOS)
        out.save(IMAGES / name, optimize=True)
        print(name, out.size)


def make_quick_icons() -> None:
    size = 40 * 3
    specs = (
        ("ikon-matahari.png", "sun", (221, 210, 255, 255)),
        ("ikon-suara.png", "volume", (221, 210, 255, 255)),
        ("ikon-musik.png", "music", INK + (255,)),
    )
    for name, kind, color in specs:
        big = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        draw_icon(ImageDraw.Draw(big), kind, (0, 0, size, size), color)
        out = big.resize((40 * 2, 40 * 2), Image.LANCZOS)
        out.save(IMAGES / name, optimize=True)
        print(name, out.size)


def gallery_gradient(size: tuple[int, int], stops: list[tuple[float, tuple[int, int, int]]]) -> Image.Image:
    """Gradien vertikal dengan beberapa titik warna."""
    width, height = size
    image = Image.new("RGB", size)
    draw = ImageDraw.Draw(image)
    for y in range(height):
        t = y / max(1, height - 1)
        for index in range(len(stops) - 1):
            p0, c0 = stops[index]
            p1, c1 = stops[index + 1]
            if p0 <= t <= p1:
                local = (t - p0) / max(1e-6, p1 - p0)
                draw.line((0, y, width, y), fill=lerp(c0, c1, local))
                break
        else:
            draw.line((0, y, width, y), fill=stops[-1][1])
    return image


def gallery_sunset(size: tuple[int, int]) -> Image.Image:
    width, height = size
    image = gallery_gradient(size, [
        (0.0, (44, 31, 76)),
        (0.48, (126, 74, 118)),
        (0.76, (210, 132, 136)),
        (1.0, (246, 184, 146)),
    ]).convert("RGBA")
    draw = ImageDraw.Draw(image)

    for x, y, r in ((48, 70, 3), (120, 42, 2), (206, 92, 2), (292, 48, 3),
                    (366, 84, 2), (482, 54, 3), (548, 118, 2), (92, 150, 2)):
        draw.ellipse((x - r, y - r, x + r, y + r), fill=(255, 238, 200, 210))

    glow = Image.new("RGBA", size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((300, 200, 520, 420), fill=(255, 218, 162, 110))
    glow = glow.filter(ImageFilter.GaussianBlur(34))
    image = Image.alpha_composite(image, glow)

    draw = ImageDraw.Draw(image)
    draw.ellipse((354, 254, 466, 366), fill=(255, 226, 178, 255))
    draw.ellipse((380, 274, 440, 334), fill=(255, 236, 200, 230))

    cloud = Image.new("RGBA", size, (0, 0, 0, 0))
    cd = ImageDraw.Draw(cloud)
    for box in ((42, 250, 210, 300), (120, 222, 290, 280), (330, 180, 480, 226),
                (410, 214, 570, 258)):
        cd.rounded_rectangle(box, radius=24, fill=(252, 224, 214, 120))
    cloud = cloud.filter(ImageFilter.GaussianBlur(9))
    image = Image.alpha_composite(image, cloud)

    draw = ImageDraw.Draw(image)
    draw.polygon([(0, 586), (118, 548), (238, 588), (360, 548), (486, 582),
                  (608, 560), (608, 816), (0, 816)], fill=(94, 62, 112, 255))
    draw.polygon([(0, 644), (138, 612), (286, 652), (430, 608), (608, 642),
                  (608, 816), (0, 816)], fill=(62, 42, 82, 255))
    draw.polygon([(0, 706), (150, 674), (320, 716), (468, 682), (608, 710),
                  (608, 816), (0, 816)], fill=(38, 28, 52, 255))

    # Pantulan tipis di kaki bukit.
    draw.line((0, 712, 608, 686), fill=(122, 84, 126, 80), width=2)
    return image.convert("RGB")


def gallery_plant(size: tuple[int, int]) -> Image.Image:
    width, height = size
    image = gallery_gradient(size, [
        (0.0, (14, 32, 28)),
        (0.55, (25, 58, 46)),
        (1.0, (13, 28, 24)),
    ]).convert("RGBA")

    bokeh = Image.new("RGBA", size, (0, 0, 0, 0))
    bd = ImageDraw.Draw(bokeh)
    for x, y, r, a in ((70, 90, 46, 24), (520, 120, 60, 20), (470, 300, 38, 18),
                       (92, 380, 30, 16), (300, 62, 24, 18)):
        bd.ellipse((x - r, y - r, x + r, y + r), fill=(126, 206, 144, a))
    bokeh = bokeh.filter(ImageFilter.GaussianBlur(18))
    image = Image.alpha_composite(image, bokeh)

    stems = ImageDraw.Draw(image)
    for x0, y0, x1, y1 in ((292, 660, 212, 392), (298, 660, 306, 300),
                           (304, 660, 408, 360), (300, 660, 368, 470)):
        stems.line((x0, y0, x1, y1), fill=(76, 124, 82, 255), width=7)

    def leaf(cx: int, cy: int, rx: int, ry: int, angle: float,
             fill: tuple[int, int, int], vein: tuple[int, int, int]) -> None:
        layer = Image.new("RGBA", (rx * 2 + 10, ry * 2 + 10), (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        ld.ellipse((5, 5, 5 + rx * 2, 5 + ry * 2), fill=fill + (255,))
        ld.line((5 + rx, 12, 5 + rx, 5 + ry * 2 - 12), fill=vein + (220,), width=3)
        layer = layer.rotate(angle, expand=True, resample=Image.BICUBIC)
        image.alpha_composite(layer, (int(cx - layer.width / 2), int(cy - layer.height / 2)))

    leaf(212, 380, 74, 40, 28, (88, 154, 100), (53, 102, 64))
    leaf(306, 292, 64, 38, -8, (112, 182, 120), (61, 116, 72))
    leaf(410, 350, 78, 42, -32, (74, 138, 88), (45, 92, 58))
    leaf(366, 462, 62, 34, -18, (132, 198, 136), (72, 130, 80))
    leaf(246, 508, 58, 32, 24, (100, 168, 108), (55, 108, 68))

    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((196, 632, 400, 676), radius=16, fill=(172, 102, 78, 255))
    draw.polygon([(214, 666), (384, 666), (356, 790), (242, 790)], fill=(198, 120, 90, 255))
    draw.polygon([(214, 666), (384, 666), (376, 690), (222, 690)], fill=(218, 142, 108, 255))
    draw.ellipse((214, 626, 386, 660), fill=(58, 44, 38, 255))
    return image.convert("RGB")


def gallery_coffee(size: tuple[int, int]) -> Image.Image:
    width, height = size
    image = gallery_gradient(size, [
        (0.0, (43, 31, 34)),
        (0.58, (32, 25, 30)),
        (1.0, (21, 18, 24)),
    ]).convert("RGBA")
    draw = ImageDraw.Draw(image)

    draw.rounded_rectangle((42, 48, 566, 470), radius=12, fill=(48, 66, 78, 255),
                           outline=(22, 28, 34, 255), width=6)
    draw.rounded_rectangle((56, 62, 552, 456), radius=8, fill=(58, 82, 96, 255))
    for i in range(12):
        x = 74 + i * 41
        y = 80 + (i * 37) % 250
        draw.line((x, y, x - 12, y + 54), fill=(154, 188, 198, 150), width=3)
    draw.line((300, 56, 300, 466), fill=(24, 30, 36, 255), width=8)
    draw.line((48, 250, 560, 250), fill=(24, 30, 36, 255), width=8)

    draw.rectangle((0, 566, 608, 816), fill=(57, 40, 38, 255))
    draw.line((0, 566, 608, 566), fill=(92, 64, 58, 255), width=3)
    draw.ellipse((126, 626, 482, 708), fill=(208, 192, 178, 255))
    draw.ellipse((144, 638, 464, 694), fill=(228, 214, 198, 255))

    draw.rounded_rectangle((192, 470, 416, 654), radius=26, fill=(246, 238, 224, 255))
    draw.ellipse((200, 452, 408, 520), fill=(246, 238, 224, 255))
    draw.ellipse((212, 468, 396, 512), fill=(82, 48, 34, 255))
    draw.ellipse((230, 478, 300, 498), fill=(122, 76, 52, 120))
    draw.arc((390, 504, 482, 604), start=-80, end=80, fill=(246, 238, 224, 255), width=18)
    draw.arc((390, 504, 482, 604), start=-80, end=80, fill=(210, 198, 184, 180), width=3)

    steam = Image.new("RGBA", size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(steam)
    for x in (258, 300, 342):
        sd.arc((x - 20, 330, x + 20, 410), start=250, end=70, fill=(255, 244, 232, 110), width=5)
        sd.arc((x - 28, 390, x + 12, 470), start=250, end=70, fill=(255, 244, 232, 80), width=4)
    steam = steam.filter(ImageFilter.GaussianBlur(2))
    image = Image.alpha_composite(image, steam)
    return image.convert("RGB")


def make_gallery() -> None:
    radius = 18
    scenes = [gallery_sunset, gallery_plant, gallery_coffee]
    for index, scene in enumerate(scenes, start=1):
        photo = scene((608, 816)).resize((152, 204), Image.LANCZOS)
        frame = Image.new("RGBA", (152 + 8, 204 + 8), (0, 0, 0, 0))
        # Bayangan dan bingkai gelap tipis.
        shadow = Image.new("RGBA", frame.size, (0, 0, 0, 0))
        sd = ImageDraw.Draw(shadow)
        sd.rounded_rectangle((4, 6, frame.size[0] - 4, frame.size[1] - 2),
                             radius=radius + 4, fill=(0, 0, 0, 120))
        shadow = shadow.filter(ImageFilter.GaussianBlur(3))
        frame = Image.alpha_composite(frame, shadow)
        frame.paste(photo, (4, 4), rounded_mask(photo.size, radius))

        border = ImageDraw.Draw(frame)
        border.rounded_rectangle((4, 4, 155, 207), radius=radius,
                                 outline=(48, 49, 56, 255), width=3)
        out = frame.resize((160 * 2, 212 * 2), Image.LANCZOS)
        out.save(IMAGES / f"foto{index}.png", optimize=True)
        print(f"foto{index}.png", out.size)


def make_banner() -> None:
    width, height = 600, 260
    bg = Image.open(IMAGES / "wallpaper.jpg").convert("RGB")
    ratio = width / height
    src_ratio = bg.width / bg.height
    if src_ratio > ratio:
        new_w = int(bg.height * ratio)
        box = ((bg.width - new_w) // 2, 0, (bg.width + new_w) // 2, bg.height)
    else:
        new_h = int(bg.width / ratio)
        box = (0, (bg.height - new_h) // 2, bg.width, (bg.height + new_h) // 2)
    bg = bg.crop(box).resize((width, height), Image.LANCZOS)
    bg = bg.filter(ImageFilter.GaussianBlur(2.4))

    overlay = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    for x in range(width):
        t = x / width
        alpha = round(236 - 116 * t)
        od.line((x, 0, x, height), fill=(12, 11, 16, alpha))
    bg = Image.alpha_composite(bg.convert("RGBA"), overlay)

    d = ImageDraw.Draw(bg)
    d.rounded_rectangle((26, 24, width - 26, height - 24), radius=18,
                        outline=(177, 140, 255, 110), width=2)
    d.rounded_rectangle((44, 44, 52, height - 44), radius=4, fill=PURPLE + (255,))

    d.text((74, 52), "BLACK BOARD", font=font("Chewy-Regular.ttf", 52), fill=PURPLE + (255,))
    d.text((76, 128), "Dashboard gelap untuk hari yang fokus.",
           font=font("Fredoka-SemiBold.ttf", 20), fill=TEXT + (255,))
    d.text((76, 164), "Rainmeter 4.5.28+  ·  1920×1080  ·  CC BY-NC 4.0",
           font=font("Fredoka-Regular.ttf", 14), fill=(196, 188, 214, 255))
    d.text((76, 202), "BoardLand  ·  Latief Ahmad",
           font=font("Fredoka-SemiBold.ttf", 13), fill=PURPLE + (255,))

    out = bg.convert("RGB")
    out.save(ASSETS / "rmskin.bmp", format="BMP")
    print("rmskin.bmp:", out.size, (ASSETS / "rmskin.bmp").stat().st_size, "byte")


def main() -> None:
    if not WALLPAPER.is_file():
        raise SystemExit(f"Wallpaper tidak ditemukan: {WALLPAPER}")
    if not KONSEP.is_file():
        raise SystemExit(f"Konsep tidak ditemukan: {KONSEP}")
    make_wallpaper()
    make_media_pill()
    make_cover_mask()
    make_timer_buttons()
    make_quick_icons()
    make_gallery()
    make_banner()


if __name__ == "__main__":
    main()
