"""Buat seluruh aset gambar Git Board secara prosedural.

Keluaran:
  skin/@Resources/Images/wallpaper.jpg       latar 1920x1050 + panel
  skin/@Resources/Images/akuarium.png        tabung akuarium
  skin/@Resources/Images/ikan_mas_*.png      sprite ikan mas koki kiri/kanan
  skin/@Resources/Images/penyu_*.png         sprite penyu kiri/kanan
  skin/@Resources/Images/gelembung.png       gelembung
  skin/@Resources/Images/pelet.png           pelet ikan
  skin/@Resources/Images/cuaca_*.png         ikon cuaca
  skin/@Resources/Images/app_*.png           ikon aplikasi
  skin/@Resources/Images/bebek.png           bebek README
  source/assets/rmskin.bmp                   banner installer

Jalankan dari akar repo:
    py GitBoard/source/scripts/make_assets.py
"""

from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[2]
ASSETS = ROOT / "source" / "assets"
FONTS = ASSETS / "fonts"
IMAGES = ROOT / "skin" / "@Resources" / "Images"

BASE_W, BASE_H = 1920, 1050

BG_TOP = (32, 33, 39)
BG_BOTTOM = (21, 22, 26)
PANEL = (35, 36, 41)
TITLE = (43, 44, 50)
BORDER = (55, 56, 64)
DOT = (46, 47, 53)
TEXT = (232, 230, 240)
MUTED = (138, 139, 150)
DIM = (100, 101, 112)
CYAN = (123, 231, 224)
CYAN_D = (45, 178, 170)
PURPLE = (167, 139, 250)
PURPLE_D = (124, 92, 220)
PINK = (244, 114, 182)
GREEN = (74, 222, 128)
GREEN_D = (34, 166, 91)
YELLOW = (250, 204, 21)
ORANGE = (251, 146, 60)
RED = (255, 95, 87)
# Warna titik judul panel, disamakan dengan referensi tab editor.
DOT_RED = (255, 97, 86)
DOT_YELLOW = (255, 187, 44)
DOT_GREEN = (37, 201, 65)

PANELS = {
    "calendar": (940, 24, 500, 580),
    "todo": (1470, 24, 420, 580),
    "timer": (32, 264, 380, 350),
    "apps": (32, 630, 380, 390),
    "aquarium": (440, 630, 470, 390),
    "habits": (940, 630, 500, 390),
    "sholat": (1470, 630, 420, 180),
    "readme": (1470, 826, 420, 194),
}

PANEL_TITLES = {
    "calendar": "$ kalender.sh",
    "todo": "$ todo.md",
    "timer": "$ focus.terminal",
    "apps": "$ apps.lnk",
    "aquarium": "$ aquarium.js",
    "habits": "$ habits.git",
    "sholat": "$ sholat.json",
    "readme": "$ README.md",
}

TANK = (452, 678, 446, 330)


def font(name: str, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONTS / name), size)


def mono(size: int, bold: bool = False) -> ImageFont.FreeTypeFont:
    name = "JetBrainsMono-Bold.ttf" if bold else "JetBrainsMono-Regular.ttf"
    return ImageFont.truetype(str(FONTS / name), size)


def lerp(a, b, t: float):
    return tuple(round(a[i] + (b[i] - a[i]) * t) for i in range(len(a)))


def rrect(draw: ImageDraw.ImageDraw, box, radius, fill=None, outline=None, width=1):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def text(draw, xy, body, f, fill, anchor="la"):
    draw.text(xy, body, font=f, fill=fill, anchor=anchor)


def glow(base: Image.Image, draw_fn, blur: int) -> Image.Image:
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(layer))
    layer = layer.filter(ImageFilter.GaussianBlur(blur))
    return Image.alpha_composite(base, layer)


def vertical_gradient(size, top, bottom) -> Image.Image:
    w, h = size
    im = Image.new("RGBA", size)
    d = ImageDraw.Draw(im)
    for y in range(h):
        t = y / max(1, h - 1)
        d.line((0, y, w, y), fill=lerp(top, bottom, t) + (255,))
    return im


def fill_gradient(base: Image.Image, mask: Image.Image, top, bottom) -> None:
    box = mask.getbbox()
    if not box:
        return
    w, h = box[2] - box[0], box[3] - box[1]
    grad = vertical_gradient((w, h), top, bottom)
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    layer.paste(grad, (0, 0), mask.crop(box))
    base.alpha_composite(layer, (box[0], box[1]))


def shape_mask(size, draw_fn) -> Image.Image:
    mask = Image.new("L", size, 0)
    draw_fn(ImageDraw.Draw(mask))
    return mask


def soft_shadow(base: Image.Image, box, alpha=90, blur=8) -> None:
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).ellipse(box, fill=(0, 0, 0, alpha))
    base.alpha_composite(layer.filter(ImageFilter.GaussianBlur(blur)))


def leaf_image(length: int, width: int, top, bottom) -> Image.Image:
    S = 4
    w, h = max(2, int(width * S)), max(2, int(length * S))
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    mask = Image.new("L", (w, h), 0)
    md = ImageDraw.Draw(mask)
    pts = []
    for i in range(33):
        t = i / 32
        half = (w / 2 - 2 * S) * (math.sin(math.pi * t) ** 0.72)
        pts.append((w / 2 - half, t * h))
    for i in range(32, -1, -1):
        t = i / 32
        half = (w / 2 - 2 * S) * (math.sin(math.pi * t) ** 0.72)
        pts.append((w / 2 + half, t * h))
    md.polygon(pts, fill=255)
    fill_gradient(im, mask, top, bottom)
    d = ImageDraw.Draw(im)
    d.line((w / 2, 2 * S, w / 2, h - 2 * S), fill=(38, 92, 66, 150),
           width=max(1, S))
    for i in range(1, 5):
        t = i / 5
        y = t * h
        spread = (w / 2 - 3 * S) * (math.sin(math.pi * t) ** 0.7)
        d.line((w / 2, y, w / 2 - spread, y - 7 * S),
               fill=(255, 255, 255, 40), width=max(1, S // 2))
        d.line((w / 2, y, w / 2 + spread, y - 7 * S),
               fill=(0, 0, 0, 34), width=max(1, S // 2))
    return im.resize((max(1, int(width)), max(1, int(length))), Image.LANCZOS)


def draw_flower(base: Image.Image, cx: int, cy: int, r: int, petal, center) -> None:
    layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    for i in range(5):
        a = math.radians(i * 72 - 90)
        px = cx + math.cos(a) * r * 0.72
        py = cy + math.sin(a) * r * 0.72
        d.ellipse((px - r * 0.58, py - r * 0.58,
                   px + r * 0.58, py + r * 0.58), fill=petal)
    d.ellipse((cx - r * 0.36, cy - r * 0.36,
               cx + r * 0.36, cy + r * 0.36), fill=center)
    base.alpha_composite(layer.filter(ImageFilter.GaussianBlur(0.35)))


def dot_grid(draw: ImageDraw.ImageDraw) -> None:
    for y in range(14, BASE_H, 26):
        for x in range(14, BASE_W, 26):
            draw.ellipse((x - 1, y - 1, x + 1, y + 1), fill=DOT + (255,))


def draw_plant(base: Image.Image) -> None:
    # Tanaman dari gambar pengguna, dibersihkan dari latar kotak-kotak.
    plant = Image.open(ASSETS / "plant.png").convert("RGBA")
    h = 128
    w = round(plant.width * h / plant.height)
    plant = plant.resize((w, h), Image.LANCZOS)
    x, y = 58, 250 - h
    soft_shadow(base, (x + 6, y + h - 12, x + w - 4, y + h + 1), 90, 6)
    base.alpha_composite(plant, (x, y))


def draw_laptop(d: ImageDraw.ImageDraw) -> None:
    # Laptop: layar lebar dengan baris kode berwarna dan alas keyboard.
    d.rounded_rectangle((226, 148, 344, 230), radius=10, fill=(36, 37, 43, 255),
                        outline=(63, 64, 73, 255), width=2)
    d.rounded_rectangle((234, 157, 336, 222), radius=5, fill=(15, 24, 31, 255))
    d.line((234, 166, 336, 166), fill=(44, 58, 64, 255), width=1)
    for i, color in enumerate([(255, 95, 87), (254, 188, 46), (40, 200, 64)]):
        d.ellipse((239 + i * 9, 160, 244 + i * 9, 165), fill=color + (255,))
    # panel samping tipis, lalu baris kode.
    d.rectangle((234, 167, 244, 222), fill=(22, 30, 37, 255))
    for i, (x, w, color) in enumerate([
        (250, 30, CYAN), (286, 38, PURPLE), (250, 20, PINK),
        (276, 46, YELLOW), (250, 34, GREEN), (290, 28, CYAN),
        (250, 48, (116, 122, 134)),
    ]):
        y = 174 + i * 6
        d.rounded_rectangle((x, y, x + w, y + 3), radius=1, fill=color + (255,))
    # Alas dan trackpad.
    d.rounded_rectangle((212, 229, 358, 248), radius=7, fill=(54, 55, 63, 255))
    d.line((220, 231, 350, 231), fill=(86, 87, 97, 255), width=1)
    d.rounded_rectangle((258, 234, 312, 241), radius=2, fill=(35, 36, 42, 255))


def user_art(name: str, crop=None, white: int = 238,
             kernel: int = 11, band: int = 5) -> Image.Image:
    """Buang latar putih dari gambar pengguna tanpa menghapus kilau di dalam.

    Latar luar dibuang dengan flood fill dari tepi. Lubang putih besar yang
    tertutup garis (misalnya rongga headset) ikut dibuang lewat operasi
    morfologi, sedangkan garis kilau tipis dibiarkan tetap opak.
    """
    src = Image.open(ASSETS / name).convert("RGBA")
    if crop:
        src = src.crop(crop)

    r, g, b = src.convert("RGB").split()
    minc = ImageChops.darker(ImageChops.darker(r, g), b)
    putih = minc.point(lambda v: 255 if v >= white else 0)

    # Latar putih yang menyentuh tepi gambar.
    luar = putih.copy()
    w, h = luar.size
    for x in range(w):
        if luar.getpixel((x, 0)) == 255:
            ImageDraw.floodfill(luar, (x, 0), 128)
        if luar.getpixel((x, h - 1)) == 255:
            ImageDraw.floodfill(luar, (x, h - 1), 128)
    for y in range(h):
        if luar.getpixel((0, y)) == 255:
            ImageDraw.floodfill(luar, (0, y), 128)
        if luar.getpixel((w - 1, y)) == 255:
            ImageDraw.floodfill(luar, (w - 1, y), 128)
    luar = luar.point(lambda v: 255 if v == 128 else 0)

    # Lubang putih besar di dalam objek; garis kilau tipis tidak ikut.
    pad = 8
    putih_pad = Image.new("L", (w + pad * 2, h + pad * 2), 0)
    putih_pad.paste(putih, (pad, pad))
    opened = putih_pad.filter(ImageFilter.MinFilter(kernel))
    opened = opened.filter(ImageFilter.MaxFilter(kernel))
    opened = opened.crop((pad, pad, pad + w, pad + h))
    lubang = ImageChops.subtract(opened, luar)
    latar = ImageChops.lighter(luar, lubang)

    # Tepi anti-alias dibuat setengah transparan agar tidak berkerak putih.
    tepi = ImageChops.subtract(latar.filter(ImageFilter.MaxFilter(band)), latar)
    alpha = Image.new("L", src.size, 255)
    alpha.paste(0, (0, 0), latar)
    band_alpha = minc.point(lambda v: max(0, min(255, 255 - v)))
    alpha = Image.composite(band_alpha, alpha, tepi)
    src.putalpha(alpha)
    return src.crop(src.getbbox())


def draw_coffee(base: Image.Image) -> None:
    art = user_art("coffee_user.png", crop=(20, 0, 240, 258), kernel=7)
    h = 82
    w = round(art.width * h / art.height)
    art = art.resize((w, h), Image.LANCZOS)
    x, y = 430 - w // 2, 250 - h
    soft_shadow(base, (x + 4, y + h - 8, x + w - 4, y + h + 1), 75, 5)
    base.alpha_composite(art, (x, y))


def user_duck() -> Image.Image:
    """Bebek dari gambar pengguna, latar putih dibuang dan dipotong rapat."""
    src = Image.open(ASSETS / "duck_user.png").convert("RGBA")
    r, g, b, _ = src.split()
    minc = ImageChops.darker(ImageChops.darker(r, g), b)
    # Buang latar putih beserta sisa anti-alias di tepinya.
    alpha = minc.point(lambda v: 0 if v >= 225 else 255)
    src.putalpha(alpha)
    src = src.crop(src.getbbox())

    # Garis luar hitam tipis agar tidak ada sisa putih di latar gelap.
    mask = src.getchannel("A").point(lambda v: 255 if v else 0)
    ring = ImageChops.subtract(mask.filter(ImageFilter.MaxFilter(3)), mask)
    out = Image.new("RGBA", src.size, (0, 0, 0, 0))
    outline = Image.new("RGBA", src.size, (0, 0, 0, 0))
    outline.putalpha(ring)
    out.alpha_composite(outline)
    out.alpha_composite(src)

    pad = Image.new("RGBA", (out.width + 8, out.height + 8), (0, 0, 0, 0))
    pad.alpha_composite(out, (4, 4))
    return pad


def duck_sprite(w: int = 120, h: int = 105) -> Image.Image:
    """Bebek karet 2D bergaris tegas, seperti ikon di gambar contoh."""
    S = 4
    DW, DH = 128, 112
    W, H = DW * S, DH * S
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))

    def p(v):
        return round(v * S)

    body = [(p(24), p(48), p(104), p(104))]
    head = [(p(72), p(16), p(118), p(70))]
    tail = [[(p(36), p(58)), (p(18), p(38)), (p(25), p(32)),
             (p(35), p(45)), (p(46), p(52))]]
    beak_top = [[(p(108), p(40)), (p(126), p(43)), (p(125), p(49)),
                 (p(108), p(51))]]
    beak_bottom = [[(p(108), p(51)), (p(122), p(53)), (p(117), p(59)),
                    (p(108), p(57))]]

    # Siluet gabungan untuk garis luar.
    sil = Image.new("L", im.size, 0)
    sd = ImageDraw.Draw(sil)
    sd.ellipse(body[0], fill=255)
    sd.ellipse(head[0], fill=255)
    for pts in tail + beak_top + beak_bottom:
        sd.polygon(pts, fill=255)
    sil = sil.filter(ImageFilter.MaxFilter(9))
    im.paste((54, 40, 18, 255), (0, 0), sil)

    # Badan, kepala, ekor, dan paruh.
    body_m = shape_mask(im.size, lambda d: d.ellipse(body[0], fill=255))
    fill_gradient(im, body_m, (255, 232, 105), (243, 193, 36))
    head_m = shape_mask(im.size, lambda d: d.ellipse(head[0], fill=255))
    fill_gradient(im, head_m, (255, 246, 160), (247, 206, 52))
    tail_m = shape_mask(im.size, lambda d: d.polygon(tail[0], fill=255))
    fill_gradient(im, tail_m, (252, 222, 92), (232, 176, 24))
    for pts, top, bottom in ((beak_top[0], (255, 190, 70), (240, 140, 20)),
                             (beak_bottom[0], (241, 158, 34), (207, 101, 10))):
        m = shape_mask(im.size, lambda d, pp=pts: d.polygon(pp, fill=255))
        fill_gradient(im, m, top, bottom)

    # Sayap.
    wing = shape_mask(im.size, lambda d: d.polygon(
        [(p(38), p(68)), (p(58), p(61)), (p(80), p(67)),
         (p(75), p(85)), (p(61), p(91)), (p(47), p(86)),
         (p(40), p(78))], fill=255))
    fill_gradient(im, wing, (241, 209, 74), (219, 169, 30))

    d = ImageDraw.Draw(im)
    # Garis sayap dan bulu.
    d.arc((p(38), p(62), p(80), p(92)), 205, 340,
          fill=(188, 128, 12, 210), width=p(1.2))
    for i in range(2):
        d.arc((p(45 + i * 9), p(70), p(66 + i * 9), p(86)),
              210, 335, fill=(196, 138, 16, 150), width=p(0.9))
    # Kilau kepala.
    d.arc((p(78), p(20), p(112), p(54)), 205, 315,
          fill=(255, 255, 214, 185), width=p(1.8))
    # Mata.
    d.ellipse((p(96), p(34), p(106), p(44)), fill=(32, 26, 16, 255))
    d.ellipse((p(97), p(35), p(100), p(38)), fill=(255, 255, 255, 255))
    d.ellipse((p(102), p(40), p(104), p(42)), fill=(255, 255, 255, 210))
    # Lubang hidung di paruh.
    d.ellipse((p(115), p(44), p(117), p(46)), fill=(176, 94, 8, 220))

    return im.resize((w, h), Image.LANCZOS)


def draw_duck(base: Image.Image, x: int, y: int, scale: float = 1.0) -> None:
    sprite = user_duck()
    w = round(120 * scale)
    h = round(w * sprite.height / sprite.width)
    sprite = sprite.resize((w, h), Image.LANCZOS)
    soft_shadow(base, (x + w * 0.08, y + h * 0.86, x + w * 0.92, y + h + 1),
                70, 5)
    base.alpha_composite(sprite, (x, y))


def draw_headset(base: Image.Image) -> None:
    art = user_art("headset_user.png", crop=(60, 35, 680, 700), kernel=11,
                   band=7)
    h = 118
    w = round(art.width * h / art.height)
    art = art.resize((w, h), Image.LANCZOS)
    x, y = 684 - w // 2, 250 - h
    soft_shadow(base, (x + 14, y + h - 10, x + w - 14, y + h + 1), 65, 5)
    base.alpha_composite(art, (x, y))


def draw_tags(d: ImageDraw.ImageDraw) -> None:
    rrect(d, (790, 176, 890, 203), 5, CYAN + (255,))
    text(d, (840, 190), "PYTHON", mono(11, True), (17, 44, 46, 255), "mm")
    rrect(d, (790, 210, 890, 237), 5, YELLOW + (255,))
    text(d, (840, 224), "POWER BI", mono(10, True), (50, 40, 10, 255), "mm")


def draw_battery(d: ImageDraw.ImageDraw) -> None:
    # Hanya wadah. Ikon, isi, dan persennya digambar meter Rainmeter
    # supaya nilainya mengikuti baterai laptop.
    rrect(d, (790, 142, 890, 164), 5, (37, 38, 44, 255), (59, 60, 68, 255), 1)


def draw_dock(base: Image.Image) -> None:
    d = ImageDraw.Draw(base)
    draw_plant(base)
    draw_laptop(d)
    draw_coffee(base)
    draw_duck(base, 500, 174, 0.9)
    draw_headset(base)
    draw_battery(d)
    draw_tags(d)

    # garis neon
    line_layer = Image.new("RGBA", base.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(line_layer)
    ld.line((32, 252, 950, 252), fill=PURPLE + (120,), width=10)
    line_layer = line_layer.filter(ImageFilter.GaussianBlur(8))
    base.alpha_composite(line_layer)
    d = ImageDraw.Draw(base)
    d.line((32, 252, 950, 252), fill=(198, 180, 255, 255), width=2)
    d.line((32, 252, 230, 252), fill=CYAN + (180,), width=1)
    d.ellipse((946, 248, 954, 256), fill=CYAN + (255,))
    for x in (130, 300, 500, 700, 870):
        d.ellipse((x - 2, 250, x + 2, 254), fill=(208, 196, 255, 180))


def draw_header_pills(base: Image.Image) -> None:
    d = ImageDraw.Draw(base)
    # Tiga kartu header: tanggal, jam, dan cuaca.
    for box, accent in [
        ((32, 24, 362, 104), CYAN),
        ((378, 24, 650, 104), GREEN),
        ((666, 24, 898, 104), PURPLE),
    ]:
        rrect(d, box, 18, (35, 36, 41, 255), (58, 59, 67, 255), 1)
        d.rounded_rectangle(
            (box[0] + 8, box[1] + 18, box[0] + 11, box[3] - 18),
            radius=2, fill=accent + (190,))


def draw_panel(base: Image.Image, x: int, y: int, w: int, h: int,
               title: str = "") -> None:
    # bayangan
    shadow = Image.new("RGBA", base.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(shadow)
    rrect(sd, (x + 2, y + 10, x + w + 2, y + h + 10), 16, (0, 0, 0, 110))
    shadow = shadow.filter(ImageFilter.GaussianBlur(18))
    base.alpha_composite(shadow)

    d = ImageDraw.Draw(base)
    rrect(d, (x, y, x + w, y + h), 14, PANEL + (255,), BORDER + (255,), 1)
    # titlebar
    rrect(d, (x, y, x + w, y + 34), 14, TITLE + (255,))
    d.rectangle((x, y + 20, x + w, y + 34), fill=TITLE + (255,))
    # lampu jendela: tiga titik datar seperti tab editor.
    for i, color in enumerate([DOT_RED, DOT_YELLOW, DOT_GREEN]):
        cx = x + 18 + i * 14
        d.ellipse((cx - 4, y + 13, cx + 4, y + 21), fill=color + (255,))
    # chip nama berkas: tab yang menempel di kiri, tepat setelah titik.
    if title:
        # Rainmeter merender FontSize 10.5 sebagai ±14 px, jadi ukur chip
        # dengan ukuran itu agar ekstensi nama berkas tidak keluar.
        tw = int(d.textlength(title, font=mono(14))) + 32
        left = x + 58
        d.rounded_rectangle((left, y + 6, left + tw, y + 34), 7,
                            fill=(44, 45, 52, 255),
                            outline=(66, 67, 76, 255), width=1,
                            corners=(True, True, False, False))
        d.rectangle((left + 1, y + 33, left + tw - 1, y + 34),
                    fill=(44, 45, 52, 255))
        d.rounded_rectangle((left + 6, y + 12, left + 9, y + 26),
                            radius=1, fill=CYAN + (170,))


def make_wallpaper() -> None:
    base = Image.new("RGBA", (BASE_W, BASE_H), BG_BOTTOM + (255,))
    d = ImageDraw.Draw(base)
    for y in range(BASE_H):
        t = y / (BASE_H - 1)
        d.line((0, y, BASE_W, y), fill=lerp(BG_TOP, BG_BOTTOM, t) + (255,))

    # cahaya lembut
    def glow_left(dd):
        dd.ellipse((-320, -260, 900, 660), fill=(108, 76, 180, 26))

    def glow_right(dd):
        dd.ellipse((1180, -320, 2200, 520), fill=(36, 150, 160, 22))

    base = glow(base, glow_left, 150)
    base = glow(base, glow_right, 150)
    d = ImageDraw.Draw(base)
    dot_grid(d)

    draw_dock(base)
    draw_header_pills(base)
    for name, (x, y, w, h) in PANELS.items():
        draw_panel(base, x, y, w, h, PANEL_TITLES.get(name, ""))

    # akuarium ditempel terpisah sebagai meter, bukan di wallpaper

    base.convert("RGB").save(IMAGES / "wallpaper.jpg", quality=93,
                             subsampling=1, optimize=True)
    print("wallpaper:", (IMAGES / "wallpaper.jpg").stat().st_size, "byte")


def tank_gradient(size):
    w, h = size
    im = Image.new("RGBA", size)
    d = ImageDraw.Draw(im)
    for y in range(h):
        t = y / (h - 1)
        color = lerp((18, 54, 60), (7, 22, 28), t)
        d.line((0, y, w, y), fill=color + (255,))
    # cahaya lembut di tengah air
    glow_layer = Image.new("RGBA", size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow_layer)
    gd.ellipse((w * 0.18, -h * 0.3, w * 0.82, h * 0.75),
               fill=(70, 190, 190, 28))
    im.alpha_composite(glow_layer.filter(ImageFilter.GaussianBlur(60)))
    # sinar dari permukaan
    rays = Image.new("RGBA", size, (0, 0, 0, 0))
    rd = ImageDraw.Draw(rays)
    for x, width in [(60, 34), (150, 20), (250, 42), (340, 24)]:
        rd.polygon([(x, 0), (x + width, 0), (x + width + 60, h), (x + 20, h)],
                   fill=(120, 235, 225, 20))
    rays = rays.filter(ImageFilter.GaussianBlur(10))
    return Image.alpha_composite(im, rays)


def draw_seaweed(base: Image.Image, x, base_y, height, color, width,
                 phase=0.0, leaves=6, scale=1.0) -> None:
    pts = []
    for i in range(49):
        t = i / 48
        yy = base_y - height * t
        xx = x + math.sin(t * 5.0 + phase) * (8 + 10 * t) * scale
        pts.append((xx, yy))

    left, right = [], []
    for i, (xx, yy) in enumerate(pts):
        t = i / 48
        j0, j1 = max(0, i - 1), min(48, i + 1)
        dx = pts[j1][0] - pts[j0][0]
        dy = pts[j1][1] - pts[j0][1]
        norm = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / norm, dx / norm
        ww = width * (1 - t * 0.88) + 0.8
        left.append((xx + nx * ww, yy + ny * ww))
        right.append((xx - nx * ww, yy - ny * ww))

    mask = shape_mask(base.size, lambda d: d.polygon(left + right[::-1], fill=255))
    light = lerp(color, (196, 255, 218), 0.34)
    dark = lerp(color, (7, 34, 27), 0.42)
    fill_gradient(base, mask, light, dark)

    d = ImageDraw.Draw(base)
    d.line(left[::4], fill=lerp(color, (230, 255, 240), 0.45) + (110,),
           width=max(1, int(scale * 0.8)), joint="curve")

    for i in range(leaves):
        t = 0.12 + 0.8 * i / max(1, leaves - 1)
        yy = base_y - height * t
        xx = x + math.sin(t * 5.0 + phase) * (8 + 10 * t) * scale
        side = -1 if i % 2 else 1
        span = (13 + 9 * math.sin(t * math.pi)) * scale
        tipx = xx + side * span
        tipy = yy - (5 + 7 * (1 - t)) * scale
        leaf = [
            (xx, yy + 3 * scale),
            (xx + side * 4 * scale, yy - 2 * scale),
            (xx + side * 8 * scale, yy - 5 * scale),
            (tipx, tipy),
            (xx + side * 5 * scale, yy + 3 * scale),
        ]
        lm = shape_mask(base.size, lambda dd: dd.polygon(leaf, fill=255))
        fill_gradient(base, lm, light, dark)
        d.line((xx, yy, tipx, tipy), fill=(226, 255, 238, 100),
               width=max(1, int(scale * 0.8)))


def make_tank() -> None:
    w, h = TANK[2], TANK[3]
    S = 3
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    water = tank_gradient((w * S, h * S))
    mask = Image.new("L", (w * S, h * S), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w * S - 1, h * S - 1),
                                           radius=12 * S, fill=255)
    water.putalpha(mask)
    im.alpha_composite(water)
    d = ImageDraw.Draw(im)

    def p(v):
        return round(v * S)

    # pasir bergradasi dan berbutir
    sand_pts = [(p(0), p(h - 18)), (p(60), p(h - 30)), (p(150), p(h - 24)),
                (p(260), p(h - 34)), (p(370), p(h - 25)), (p(w), p(h - 34)),
                (p(w), p(h)), (p(0), p(h))]
    sand = shape_mask(im.size, lambda dd: dd.polygon(sand_pts, fill=255))
    fill_gradient(im, sand, (88, 96, 74), (34, 44, 37))

    front_pts = [(p(0), p(h - 12)), (p(120), p(h - 20)), (p(250), p(h - 14)),
                 (p(w), p(h - 24)), (p(w), p(h)), (p(0), p(h))]
    front = shape_mask(im.size, lambda dd: dd.polygon(front_pts, fill=255))
    fill_gradient(im, front, (58, 68, 53), (24, 32, 27))

    d = ImageDraw.Draw(im)
    for i in range(90):
        sx = (i * 137 + 29) % (w * S)
        sy = p(h - 30) + ((i * 53 + 11) % p(30))
        r = max(1, S // 2)
        d.ellipse((sx - r, sy - r, sx + r, sy + r),
                  fill=(168, 174, 132, 70) if i % 3 else (18, 28, 23, 90))

    # batu dengan sisi terang dan bayangan
    for box, top, bottom in [
        ((p(328), p(h - 48), p(402), p(h - 20)), (92, 112, 101), (38, 55, 51)),
        ((p(350), p(h - 54), p(394), p(h - 32)), (112, 134, 118), (52, 74, 66)),
        ((p(42), p(h - 38), p(98), p(h - 17)), (82, 105, 94), (36, 54, 49)),
    ]:
        rm = shape_mask(im.size, lambda dd, b=box: dd.ellipse(b, fill=255))
        fill_gradient(im, rm, top, bottom)
    d = ImageDraw.Draw(im)
    d.arc((p(342), p(h - 50), p(388), p(h - 34)), 200, 330,
          fill=(190, 220, 200, 70), width=p(1.2))
    d.arc((p(48), p(h - 35), p(92), p(h - 22)), 200, 330,
          fill=(180, 210, 190, 55), width=p(1))

    # karang bercabang dan anemon kecil
    coral = Image.new("RGBA", im.size, (0, 0, 0, 0))
    cd = ImageDraw.Draw(coral)
    for x0, y0, x1, y1, wdt in [
        (p(360), p(h - 26), p(348), p(h - 64), p(2.2)),
        (p(368), p(h - 28), p(378), p(h - 58), p(2.0)),
        (p(374), p(h - 40), p(392), p(h - 52), p(1.6)),
        (p(352), p(h - 46), p(338), p(h - 58), p(1.5)),
        (p(72), p(h - 22), p(62), p(h - 50), p(1.8)),
        (p(80), p(h - 24), p(88), p(h - 44), p(1.5)),
    ]:
        cd.line((x0, y0, x1, y1), fill=(242, 132, 162, 220), width=wdt)
        cd.ellipse((x1 - p(2), y1 - p(2), x1 + p(2), y1 + p(2)),
                   fill=(255, 186, 202, 230))
    coral = coral.filter(ImageFilter.GaussianBlur(0.5))
    im.alpha_composite(coral)
    draw_flower(im, p(78), p(h - 58), p(7), (248, 170, 198, 190),
                (255, 222, 120, 230))
    draw_flower(im, p(354), p(h - 64), p(10), (255, 158, 132, 200),
                (255, 224, 120, 240))
    draw_flower(im, p(336), p(h - 46), p(7), (246, 150, 190, 180),
                (255, 220, 110, 230))

    # tanaman, tiga lapis per rumpun agar tidak terlihat kaku
    for x, hh, color, phase, width in [
        (36, 150, (61, 160, 116), 0.2, 4),
        (62, 118, (47, 138, 103), 1.1, 3),
        (84, 170, (77, 184, 132), 2.0, 4),
        (390, 130, (55, 150, 112), 0.8, 4),
        (414, 168, (71, 172, 124), 1.6, 3),
        (430, 112, (48, 132, 100), 2.4, 3),
    ]:
        draw_seaweed(im, p(x - 8), p(h - 18), p(hh + 14),
                     lerp(color, (6, 30, 24), 0.34), p(width * 0.55),
                     phase - 0.7, leaves=6, scale=S)
        draw_seaweed(im, p(x), p(h - 20), p(hh), color, p(width * 0.8),
                     phase, leaves=8, scale=S)
        draw_seaweed(im, p(x + 8), p(h - 18), p(hh - 20),
                     lerp(color, (190, 255, 215), 0.16), p(width * 0.5),
                     phase + 0.9, leaves=5, scale=S)

    # gelembung statis dekat tanaman
    for x, y, r in [(400, h - 110, 4), (408, h - 140, 3), (396, h - 168, 2),
                    (60, h - 120, 2.5), (70, h - 150, 2),
                    (376, h - 190, 1.8), (84, h - 96, 1.6)]:
        d.ellipse((p(x - r), p(y - r), p(x + r), p(y + r)),
                  outline=(170, 240, 235, 110), width=max(1, p(0.8)))

    # kilau kaca dan cahaya permukaan
    caustic = Image.new("RGBA", im.size, (0, 0, 0, 0))
    cd = ImageDraw.Draw(caustic)
    for i in range(7):
        y = p(18 + i * 9)
        cd.arc((p(-30 + i * 20), y - p(6), p(180 + i * 28), y + p(14)),
               200, 340, fill=(160, 245, 235, 24), width=p(1.2))
    caustic = caustic.filter(ImageFilter.GaussianBlur(p(2)))
    im.alpha_composite(caustic)

    d = ImageDraw.Draw(im)
    d.arc((p(2), p(2), p(w - 3), p(h - 3)), 200, 340,
          fill=(190, 255, 250, 55), width=p(2))
    d.rounded_rectangle((0, 0, w * S - 1, h * S - 1), radius=12 * S,
                        outline=(96, 214, 205, 110), width=p(1.5))
    d.line((p(18), p(18), p(18), p(70)), fill=(210, 255, 252, 45), width=p(3))

    im = im.resize((w, h), Image.LANCZOS)
    im.save(IMAGES / "akuarium.png", optimize=True)
    print("akuarium.png:", im.size)


def make_goldfish(name: str, body, fin, belly, cheek) -> None:
    """Ikan mas koki 2D menghadap kiri, mengikuti gambar referensi."""
    S = 4
    w, h = 128, 96
    im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))

    def p(v):
        return round(v * S)

    body_mask = shape_mask(im.size, lambda d: d.ellipse(
        (p(22), p(22), p(92), p(80)), fill=255))

    # Ekor dua lobus di belakang badan.
    tail_pts = [(p(86), p(48)), (p(124), p(18)), (p(116), p(42)),
                (p(126), p(50)), (p(114), p(58)), (p(122), p(82)),
                (p(86), p(54))]
    tail_mask = shape_mask(im.size, lambda d: d.polygon(tail_pts, fill=255))
    fill_gradient(im, tail_mask, fin[0], fin[1])

    # Sirip punggung.
    dorsal = [(p(50), p(24)), (p(64), p(4)), (p(86), p(20)), (p(74), p(26))]
    dorsal_mask = shape_mask(im.size, lambda d: d.polygon(dorsal, fill=255))
    fill_gradient(im, dorsal_mask, fin[0], fin[1])

    d = ImageDraw.Draw(im)
    for pts in [
        [(p(88), p(48)), (p(118), p(24))],
        [(p(88), p(50)), (p(122), p(34))],
        [(p(88), p(52)), (p(120), p(50))],
        [(p(88), p(54)), (p(120), p(68))],
        [(p(88), p(56)), (p(116), p(78))],
        [(p(56), p(22)), (p(64), p(8))],
        [(p(64), p(24)), (p(72), p(10))],
        [(p(72), p(25)), (p(80), p(16))],
    ]:
        d.line(pts, fill=(214, 120, 8, 120), width=p(0.9))

    # Badan.
    fill_gradient(im, body_mask, body[0], body[1])
    d = ImageDraw.Draw(im)
    d.ellipse((p(22), p(22), p(92), p(80)),
              outline=(226, 132, 16, 160), width=p(1))

    # Perut krem dan kilau kepala.
    belly_mask = shape_mask(im.size, lambda dd: dd.ellipse(
        (p(27), p(56), p(70), p(84)), fill=255))
    belly_mask = ImageChops.multiply(belly_mask, body_mask)
    fill_gradient(im, belly_mask, belly, lerp(belly, (255, 255, 255), 0.4))
    stripe = Image.new("L", im.size, 0)
    ImageDraw.Draw(stripe).arc((p(22), p(22), p(58), p(46)), 195, 325,
                               fill=255, width=p(4))
    stripe = ImageChops.multiply(stripe, body_mask)
    im.paste(belly + (235,), (0, 0), stripe)

    # Bintik-bintik di badan.
    d = ImageDraw.Draw(im)
    for cx, cy, r in [(52, 34, 2.4), (61, 40, 2.8), (70, 35, 2.2),
                      (78, 44, 2.6), (66, 50, 2.4), (56, 50, 2.0),
                      (74, 58, 2.2), (84, 54, 1.8), (62, 62, 1.8),
                      (50, 42, 1.6)]:
        d.ellipse((p(cx - r), p(cy - r), p(cx + r), p(cy + r)),
                  fill=(234, 138, 12, 150))

    # Insang.
    d.arc((p(54), p(30), p(68), p(64)), 265, 95,
          fill=(220, 120, 10, 150), width=p(1.1))

    # Sirip dada di bawah badan.
    pec = [(p(52), p(60)), (p(66), p(88)), (p(80), p(62))]
    pec_mask = shape_mask(im.size, lambda dd: dd.polygon(pec, fill=255))
    fill_gradient(im, pec_mask, fin[0], fin[1])
    d = ImageDraw.Draw(im)
    for i in range(3):
        d.line((p(58 + i * 5), p(64), p(64 + i * 4), p(80)),
               fill=(214, 120, 8, 110), width=p(0.8))

    # Mata besar, pipi, dan mulut.
    d.ellipse((p(40), p(36), p(58), p(54)), fill=(26, 22, 18, 255))
    d.ellipse((p(43), p(39), p(48), p(44)), fill=(255, 255, 255, 255))
    d.ellipse((p(51), p(46), p(54), p(49)), fill=(255, 255, 255, 210))
    d.ellipse((p(34), p(56), p(44), p(66)), fill=cheek + (255,))
    d.arc((p(23), p(54), p(35), p(64)), 20, 150,
          fill=(176, 92, 6, 220), width=p(1.2))

    im = im.resize((w, h), Image.LANCZOS)
    im.save(IMAGES / f"ikan_mas_{name}_kiri.png", optimize=True)
    im.transpose(Image.FLIP_LEFT_RIGHT).save(
        IMAGES / f"ikan_mas_{name}_kanan.png", optimize=True)


def make_turtle() -> None:
    """Sprite penyu dari gambar pengguna, menghadap kanan dan kiri."""
    art = user_art("turtle_user.png", crop=(10, 45, 250, 215), kernel=7)
    w, h = 160, 100
    scale = min((w - 8) / art.width, (h - 8) / art.height)
    nw, nh = round(art.width * scale), round(art.height * scale)
    sprite = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sprite.alpha_composite(
        art.resize((nw, nh), Image.LANCZOS), ((w - nw) // 2, (h - nh) // 2))
    sprite.save(IMAGES / "penyu_kanan.png", optimize=True)
    sprite.transpose(Image.FLIP_LEFT_RIGHT).save(
        IMAGES / "penyu_kiri.png", optimize=True)
    print("penyu_kanan.png:", sprite.size)


def make_bubble() -> None:
    S = 4
    w = 22
    im = Image.new("RGBA", (w * S, w * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((2 * S, 2 * S, 20 * S, 20 * S), fill=(190, 250, 250, 26),
              outline=(190, 250, 250, 150), width=round(1.2 * S))
    d.arc((4 * S, 4 * S, 18 * S, 18 * S), 210, 300, fill=(235, 255, 255, 210),
          width=round(1.1 * S))
    im.resize((w, w), Image.LANCZOS).save(IMAGES / "gelembung.png", optimize=True)


def make_pellet() -> None:
    S = 4
    w = 12
    im = Image.new("RGBA", (w * S, w * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((1 * S, 1 * S, 11 * S, 11 * S), fill=(240, 184, 96, 255),
              outline=(178, 123, 53, 255), width=round(0.8 * S))
    im.resize((w, w), Image.LANCZOS).save(IMAGES / "pelet.png", optimize=True)


def weather_icon(kind: str) -> None:
    S = 4
    w = 56
    im = Image.new("RGBA", (w * S, w * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    def p(v):
        return round(v * S)

    sun_x, sun_y, sun_r = 21, 20, 9
    if kind in ("sun", "partly"):
        d.ellipse((p(sun_x - sun_r), p(sun_y - sun_r), p(sun_x + sun_r), p(sun_y + sun_r)),
                  fill=YELLOW + (255,))
        for i in range(8):
            a = math.radians(i * 45)
            d.line((p(sun_x + math.cos(a) * 13), p(sun_y + math.sin(a) * 13),
                    p(sun_x + math.cos(a) * 19), p(sun_y + math.sin(a) * 19)),
                   fill=(250, 204, 21, 220), width=p(2))

    if kind in ("moon", "moon_cloud"):
        # Bulan sabit: lingkaran terang lalu potongan transparan.
        d.ellipse((p(9), p(10), p(35), p(36)), fill=(226, 232, 240, 255))
        d.ellipse((p(17), p(5), p(41), p(29)), fill=(0, 0, 0, 0))
        for sx, sy, r in [(37, 13, 1.6), (41, 22, 1.2), (34, 8, 1.1)]:
            d.ellipse((p(sx - r), p(sy - r), p(sx + r), p(sy + r)),
                      fill=(226, 232, 240, 210))
        if kind == "moon":
            im.resize((w, w), Image.LANCZOS).save(IMAGES / "cuaca_malam.png", optimize=True)
            return

    if kind == "sun":
        im.resize((w, w), Image.LANCZOS).save(IMAGES / "cuaca_cerah.png", optimize=True)
        return

    # awan dasar
    if kind in ("cloud", "partly", "fog", "drizzle", "rain", "storm", "snow",
                "moon_cloud"):
        cx, cy = 31, 25
        d.ellipse((p(cx - 17), p(cy - 4), p(cx + 3), p(cy + 14)), fill=(196, 202, 215, 255))
        d.ellipse((p(cx - 8), p(cy - 12), p(cx + 12), p(cy + 8)), fill=(216, 221, 231, 255))
        d.ellipse((p(cx + 4), p(cy - 4), p(cx + 20), p(cy + 12)), fill=(186, 193, 207, 255))
        d.rounded_rectangle((p(cx - 13), p(cy + 5), p(cx + 18), p(cy + 14)),
                            radius=p(4), fill=(196, 202, 215, 255))

    if kind == "partly":
        name = "cuaca_cerah_berawan.png"
    elif kind == "moon_cloud":
        name = "cuaca_malam_berawan.png"
    elif kind == "cloud":
        name = "cuaca_berawan.png"
    elif kind == "fog":
        name = "cuaca_kabut.png"
        for i in range(3):
            d.line((p(11), p(38 + i * 5), p(45), p(38 + i * 5)),
                   fill=(170, 178, 192, 200), width=p(2.2))
    elif kind == "drizzle":
        name = "cuaca_gerimis.png"
        for x in (19, 29, 39):
            d.line((p(x), p(38), p(x - 2), p(43)), fill=(123, 231, 224, 230), width=p(2))
    elif kind == "rain":
        name = "cuaca_hujan.png"
        for x in (17, 28, 39):
            d.line((p(x), p(36), p(x - 3), p(47)), fill=(123, 231, 224, 240), width=p(2.4))
    elif kind == "storm":
        name = "cuaca_badai.png"
        d.polygon([(p(31), p(32)), (p(24), p(45)), (p(30), p(45)),
                   (p(27), p(54)), (p(39), p(39)), (p(32), p(39))],
                  fill=(250, 204, 21, 255))
    elif kind == "snow":
        name = "cuaca_salju.png"
        for x, y in [(18, 40), (30, 44), (40, 39)]:
            for a in range(0, 180, 60):
                dx = math.cos(math.radians(a)) * 4
                dy = math.sin(math.radians(a)) * 4
                d.line((p(x - dx), p(y - dy), p(x + dx), p(y + dy)),
                       fill=(235, 245, 255, 230), width=p(1.4))
    else:
        name = "cuaca_berawan.png"

    im.resize((w, w), Image.LANCZOS).save(IMAGES / name, optimize=True)


def make_app_icons() -> None:
    S = 4
    size = 56
    base = Image.new("RGBA", (size * S, size * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(base)

    def p(v):
        return round(v * S)

    def tile(bg=(47, 48, 56, 255), border=(70, 71, 82, 255)):
        r = Image.new("RGBA", base.size, (0, 0, 0, 0))
        rd = ImageDraw.Draw(r)
        rd.rounded_rectangle((p(1), p(1), p(55), p(55)), radius=p(13),
                             fill=bg, outline=border, width=p(1))
        return r

    # browser
    im = tile((39, 48, 60, 255))
    d = ImageDraw.Draw(im)
    cx = cy = p(28)
    r = p(18)
    colors = [(234, 67, 53, 255), (251, 188, 5, 255), (52, 168, 83, 255)]
    for i, color in enumerate(colors):
        start = -90 + i * 120
        d.pieslice((cx - r, cy - r, cx + r, cy + r), start, start + 120, fill=color)
    d.ellipse((cx - p(8), cy - p(8), cx + p(8), cy + p(8)), fill=(66, 133, 244, 255))
    d.ellipse((cx - p(3), cy - p(3), cx + p(3), cy + p(3)), fill=(255, 255, 255, 255))
    im.save(IMAGES / "app_browser.png", optimize=True)

    # explorer
    im = tile((62, 52, 36, 255))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((p(8), p(17), p(26), p(23)), radius=p(3), fill=(245, 196, 81, 255))
    d.rounded_rectangle((p(8), p(20), p(48), p(41)), radius=p(4), fill=(250, 204, 21, 255))
    d.rounded_rectangle((p(8), p(24), p(48), p(41)), radius=p(4), fill=(255, 224, 110, 255))
    im.save(IMAGES / "app_explorer.png", optimize=True)

    # notepad
    im = tile((40, 46, 58, 255))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((p(14), p(9), p(42), p(47)), radius=p(4), fill=(238, 242, 248, 255))
    d.rounded_rectangle((p(14), p(9), p(42), p(18)), radius=p(4), fill=(81, 151, 240, 255))
    for i in range(4):
        y = p(24 + i * 5)
        d.line((p(18), y, p(38), y), fill=(150, 162, 180, 255), width=p(1.4))
    im.save(IMAGES / "app_notepad.png", optimize=True)

    # calculator
    im = tile((34, 42, 52, 255))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((p(13), p(8), p(43), p(48)), radius=p(5), fill=(28, 35, 47, 255),
                        outline=(90, 104, 128, 255), width=p(1))
    d.rounded_rectangle((p(17), p(12), p(39), p(21)), radius=p(2), fill=(123, 231, 224, 255))
    for row in range(3):
        for col in range(3):
            x = p(17 + col * 8)
            y = p(26 + row * 6)
            d.rounded_rectangle((x, y, x + p(5), y + p(4)), radius=p(1.2),
                                fill=(89, 103, 128, 255))
    im.save(IMAGES / "app_calculator.png", optimize=True)

    # settings
    im = tile((45, 40, 58, 255))
    d = ImageDraw.Draw(im)
    cx = cy = p(28)
    for i in range(8):
        a = math.radians(i * 45)
        x0 = cx + math.cos(a) * p(13)
        y0 = cy + math.sin(a) * p(13)
        x1 = cx + math.cos(a) * p(19)
        y1 = cy + math.sin(a) * p(19)
        d.line((x0, y0, x1, y1), fill=PURPLE + (255,), width=p(5))
    d.ellipse((cx - p(14), cy - p(14), cx + p(14), cy + p(14)),
              outline=PURPLE + (255,), width=p(4))
    d.ellipse((cx - p(5), cy - p(5), cx + p(5), cy + p(5)),
              fill=(221, 214, 254, 255))
    im.save(IMAGES / "app_settings.png", optimize=True)

    # recycle bin
    im = tile((42, 50, 45, 255))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((p(15), p(18), p(41), p(46)), radius=p(4),
                        fill=(120, 134, 128, 255), outline=(170, 184, 178, 255), width=p(1))
    d.rounded_rectangle((p(13), p(13), p(43), p(19)), radius=p(2), fill=(157, 170, 164, 255))
    d.rectangle((p(23), p(10), p(33), p(14)), fill=(157, 170, 164, 255))
    d.line((p(22), p(23), p(22), p(41)), fill=(70, 82, 77, 255), width=p(1.5))
    d.line((p(28), p(23), p(28), p(41)), fill=(70, 82, 77, 255), width=p(1.5))
    d.line((p(34), p(23), p(34), p(41)), fill=(70, 82, 77, 255), width=p(1.5))
    # panah daur ulang kecil
    d.arc((p(20), p(26), p(36), p(40)), 30, 300, fill=(74, 222, 128, 255), width=p(2))
    im.save(IMAGES / "app_recycle.png", optimize=True)

    # terminal
    im = tile((29, 37, 42, 255))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((p(8), p(11), p(48), p(45)), radius=p(5),
                        fill=(13, 21, 28, 255), outline=(62, 76, 88, 255), width=p(1))
    d.line((p(14), p(20), p(20), p(26), p(14), p(32)), fill=CYAN + (255,),
           width=p(2), joint="curve")
    d.line((p(25), p(32), p(34), p(32)), fill=GREEN + (255,), width=p(2))
    im.save(IMAGES / "app_terminal.png", optimize=True)

    # code
    im = tile((34, 36, 46, 255))
    d = ImageDraw.Draw(im)
    text(d, (p(28), p(29)), "</>", mono(p(16), True), CYAN + (255,), "mm")
    d.line((p(13), p(40), p(43), p(40)), fill=PURPLE + (190,), width=p(1.4))
    im.save(IMAGES / "app_code.png", optimize=True)

    # folder
    im = tile((62, 52, 36, 255))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((p(8), p(16), p(26), p(23)), radius=p(3), fill=(245, 196, 81, 255))
    d.rounded_rectangle((p(8), p(20), p(48), p(42)), radius=p(4), fill=(250, 204, 21, 255))
    d.rounded_rectangle((p(8), p(24), p(48), p(42)), radius=p(4), fill=(255, 224, 110, 255))
    im.save(IMAGES / "app_folder.png", optimize=True)

    # music
    im = tile((48, 36, 48, 255))
    d = ImageDraw.Draw(im)
    for x in (20, 34):
        d.ellipse((p(x - 4), p(34), p(x + 4), p(42)), fill=PINK + (255,))
        d.line((p(x + 4), p(36), p(x + 4), p(16)), fill=PINK + (255,), width=p(2))
    d.line((p(24), p(17), p(38), p(20)), fill=PINK + (255,), width=p(3))
    im.save(IMAGES / "app_music.png", optimize=True)

    # chat
    im = tile((34, 46, 52, 255))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((p(9), p(13), p(47), p(37)), radius=p(7),
                        fill=(123, 231, 224, 255))
    d.polygon([(p(17), p(36)), (p(15), p(46)), (p(27), p(37))],
              fill=(123, 231, 224, 255))
    for y in (21, 27):
        d.line((p(17), p(y), p(39), p(y)), fill=(20, 43, 46, 255), width=p(2))
    im.save(IMAGES / "app_chat.png", optimize=True)

    # camera
    im = tile((40, 38, 54, 255))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((p(8), p(17), p(48), p(43)), radius=p(6),
                        fill=(221, 214, 254, 255))
    d.rounded_rectangle((p(18), p(13), p(38), p(19)), radius=p(2),
                        fill=(221, 214, 254, 255))
    d.ellipse((p(18), p(21), p(38), p(41)), fill=(60, 52, 82, 255))
    d.ellipse((p(22), p(25), p(34), p(37)), fill=PURPLE + (255,))
    d.ellipse((p(24), p(26), p(28), p(30)), fill=(255, 255, 255, 180))
    im.save(IMAGES / "app_camera.png", optimize=True)

    # game
    im = tile((34, 42, 48, 255))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((p(9), p(19), p(47), p(40)), radius=p(10),
                        fill=(45, 58, 76, 255), outline=(90, 110, 135, 255), width=p(1))
    d.ellipse((p(14), p(25), p(22), p(33)), fill=(123, 231, 224, 255))
    d.rectangle((p(16), p(27), p(20), p(31)), fill=(20, 40, 48, 255))
    d.ellipse((p(35), p(24), p(41), p(30)), fill=YELLOW + (255,))
    d.ellipse((p(40), p(29), p(46), p(35)), fill=PINK + (255,))
    im.save(IMAGES / "app_game.png", optimize=True)

    # mail
    im = tile((40, 44, 54, 255))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((p(9), p(15), p(47), p(41)), radius=p(4),
                        fill=(238, 242, 248, 255))
    d.line((p(10), p(17), p(28), p(29), p(46), p(17)),
           fill=(81, 151, 240, 255), width=p(2), joint="curve")
    d.line((p(10), p(40), p(24), p(27)), fill=(81, 151, 240, 255), width=p(1.4))
    d.line((p(46), p(40), p(32), p(27)), fill=(81, 151, 240, 255), width=p(1.4))
    im.save(IMAGES / "app_mail.png", optimize=True)

    # generic app
    im = tile((40, 42, 50, 255))
    d = ImageDraw.Draw(im)
    for row in range(2):
        for col in range(2):
            x = p(14 + col * 15)
            y = p(14 + row * 15)
            d.rounded_rectangle((x, y, x + p(11), y + p(11)), radius=p(3),
                                fill=(123, 231, 224, 255) if (row + col) % 2 == 0
                                else (167, 139, 250, 255))
    im.save(IMAGES / "app_generic.png", optimize=True)


def make_duck_asset() -> None:
    w = 96
    im = Image.new("RGBA", (w, w), (0, 0, 0, 0))
    sprite = user_duck()
    scale = min(92 / sprite.width, 92 / sprite.height)
    nw, nh = round(sprite.width * scale), round(sprite.height * scale)
    sprite = sprite.resize((nw, nh), Image.LANCZOS)
    im.alpha_composite(sprite, ((w - nw) // 2, w - nh - 2))
    im.save(IMAGES / "bebek.png", optimize=True)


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
    bg = bg.filter(ImageFilter.GaussianBlur(2.2))

    overlay = Image.new("RGBA", (width, height), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    for x in range(width):
        t = x / width
        od.line((x, 0, x, height), fill=(10, 12, 15, round(240 - 120 * t)))
    bg = Image.alpha_composite(bg.convert("RGBA"), overlay)

    d = ImageDraw.Draw(bg)
    d.rounded_rectangle((24, 22, width - 24, height - 22), radius=18,
                        outline=(123, 231, 224, 110), width=2)
    d.rounded_rectangle((42, 42, 50, height - 42), radius=4, fill=CYAN + (255,))
    d.text((72, 48), "GIT BOARD", font=font("JetBrainsMono-Bold.ttf", 46), fill=CYAN + (255,))
    d.text((74, 124), "Papan gelap untuk commit hari ini.",
           font=font("JetBrainsMono-Regular.ttf", 18), fill=TEXT + (255,))
    d.text((74, 160), "Rainmeter 4.5.28+   |   1920x1050   |   CC BY-NC 4.0",
           font=font("JetBrainsMono-Regular.ttf", 12), fill=(190, 200, 208, 255))
    d.text((74, 198), "BoardLand   |   Latief Ahmad",
           font=font("JetBrainsMono-Bold.ttf", 12), fill=PURPLE + (255,))
    bg.convert("RGB").save(ASSETS / "rmskin.bmp", format="BMP")
    print("rmskin.bmp:", bg.size, (ASSETS / "rmskin.bmp").stat().st_size, "byte")


def main() -> None:
    IMAGES.mkdir(parents=True, exist_ok=True)
    ASSETS.mkdir(parents=True, exist_ok=True)
    make_wallpaper()
    make_tank()
    make_goldfish("orange", ((253, 186, 68), (245, 158, 11)),
                  ((250, 170, 40), (234, 140, 10)), (254, 243, 199), (244, 114, 90))
    make_goldfish("gold", ((253, 210, 92), (245, 180, 24)),
                  ((250, 200, 80), (230, 160, 10)), (255, 250, 210), (244, 114, 90))
    make_goldfish("amber", ((250, 204, 21), (224, 166, 8)),
                  ((245, 190, 30), (206, 144, 0)), (255, 248, 190), (235, 100, 70))
    make_turtle()
    make_bubble()
    make_pellet()
    for kind in ("sun", "moon", "partly", "moon_cloud", "cloud", "fog",
                 "drizzle", "rain", "storm", "snow"):
        weather_icon(kind)
    make_app_icons()
    make_duck_asset()
    make_banner()


if __name__ == "__main__":
    main()
