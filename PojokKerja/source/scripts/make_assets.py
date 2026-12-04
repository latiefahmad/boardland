"""Membuat aset Pojok Kerja dari wallpaper referensi kanan.

Semua aset dibuat ulang: wallpaper empat waktu, glow lampu, ikon,
akuarium, ikan, gelembung, pelet, dan banner RMSKIN.
"""

from __future__ import annotations

import math
import shutil
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "source"
REF = SRC / "assets" / "right_wallpaper.png"
SKIN = ROOT / "skin"
IMG = SKIN / "@Resources" / "Images"
LATAR = IMG / "Latar"
IKON = IMG / "Ikon"
AKU = IMG / "Akuarium"
FONT = SKIN / "@Resources" / "Fonts"
ASSETS = SRC / "generated"
PREVIEW = ASSETS / "preview"

for p in (LATAR, IKON, AKU, FONT, ASSETS, PREVIEW):
    p.mkdir(parents=True, exist_ok=True)

INK = (42, 29, 20)
MUTE = (122, 106, 92)
CORAL = (217, 107, 95)
CORAL_L = (240, 179, 168)
CORAL_D = (176, 88, 76)
SAGE = (111, 139, 90)
SAGE_L = (169, 189, 142)
SAGE_LL = (214, 226, 196)
SAGE_D = (109, 137, 89)
BUTTER = (245, 217, 139)
BUTTER_D = (181, 137, 47)
BROWN = (107, 76, 54)
PAPER = (255, 250, 240)
CREAM = (255, 247, 232)


def font(name: str, pt: float, scale: int = 1) -> ImageFont.FreeTypeFont:
    path = FONT / name
    if not path.exists():
        path = SRC / "assets" / "fonts" / name
    return ImageFont.truetype(str(path), max(1, round(pt * 4 / 3 * scale)))


def rounded_mask(size, radius):
    m = Image.new("L", size, 0)
    d = ImageDraw.Draw(m)
    d.rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), radius=radius, fill=255)
    return m


def paste_rgba(base: Image.Image, layer: Image.Image, xy=(0, 0)):
    base.alpha_composite(layer, xy)


def vertical_gradient(size, top, bottom):
    w, h = size
    t = np.linspace(0, 1, h, dtype=np.float32)[:, None]
    top = np.array(top, dtype=np.float32)
    bottom = np.array(bottom, dtype=np.float32)
    arr = top[None, :] * (1 - t) + bottom[None, :] * t
    arr = np.repeat(arr[:, None, :], w, axis=1)
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGBA")


# ---------------------------------------------------------------------------
# wallpaper
# ---------------------------------------------------------------------------

def clean_wallpaper() -> Image.Image:
    """Hapus motif tapak kaki hewan dari karpet, lalu perbesar ke 1920x1080.

    Inpaint biasa meninggalkan bayangan samar pada pola kotak-kotak. Karena
    motif karpet berulang, potongan karpet bersih di sebelah kiri dipakai
    sebagai penambal. Warna penambal digeser sedikit agar menyambung dengan
    cahaya di sekitar tapak kaki, lalu tepinya dilembutkan 7 piksel.
    """
    bgr = cv2.imread(str(REF))
    if bgr is None:
        raise SystemExit(f"tidak bisa membaca {REF}")

    # Kotak tapak kaki dan kandidat penambal pada gambar 1671x941.
    x, y, w, h = 1366, 828, 80, 52
    sx, sy = 1268, 780
    patch = bgr[sy:sy + h, sx:sx + w].astype(np.float32)

    # Cincin di luar kotak target dipakai untuk mencocokkan warna penambal.
    ring = 10
    outer = bgr[y - ring:y + h + ring, x - ring:x + w + ring].astype(np.float32)
    souter = bgr[sy - ring:sy + h + ring, sx - ring:sx + w + ring].astype(np.float32)
    border = np.ones((h + 2 * ring, w + 2 * ring), np.uint8)
    border[ring:ring + h, ring:ring + w] = 0
    valid = (border > 0)
    valid &= (outer[:, :, 2] > 200)
    valid &= (souter[:, :, 2] > 200)
    offset = np.median((outer - souter)[valid], axis=0)
    patch = np.clip(patch + offset, 0, 255)

    # Tepi kotak penambal dibuat lembut supaya tidak terlihat sebagai garis.
    yy, xx = np.mgrid[0:h, 0:w]
    edge = np.minimum.reduce([xx, yy, w - 1 - xx, h - 1 - yy]).astype(np.float32)
    feather = np.clip(edge / 7.0, 0, 1)
    feather = cv2.GaussianBlur(feather, (0, 0), 2.2)
    roi = bgr[y:y + h, x:x + w].astype(np.float32)
    blended = roi * (1 - feather[..., None]) + patch * feather[..., None]
    bgr[y:y + h, x:x + w] = np.clip(blended, 0, 255).astype(np.uint8)

    im = Image.fromarray(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB))
    im = im.resize((1920, 1080), Image.LANCZOS)
    im = im.filter(ImageFilter.UnsharpMask(radius=1.1, percent=55, threshold=2))
    return im


def color_phase(base: Image.Image, phase: str) -> Image.Image:
    arr = np.asarray(base, dtype=np.float32) / 255.0
    h, w = arr.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    vig = 1.0 - 0.10 * (((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2)

    if phase == "pagi":
        arr = arr * np.array([1.035, 1.005, 0.955], dtype=np.float32)
        arr = arr + np.array([0.018, 0.010, -0.004], dtype=np.float32)
        arr = np.clip(arr * vig[..., None], 0, 1)
    elif phase == "siang":
        arr = arr * np.array([1.045, 1.055, 1.040], dtype=np.float32)
        arr = arr + np.array([0.012, 0.014, 0.012], dtype=np.float32)
        arr = 0.5 + (arr - 0.5) * 1.045
        arr = np.clip(arr * (0.5 + 0.5 * vig)[..., None], 0, 1)
    elif phase == "sore":
        arr = arr * np.array([1.095, 0.965, 0.865], dtype=np.float32)
        arr = arr + np.array([0.030, 0.008, -0.010], dtype=np.float32)
        # Cahaya keemasan dari jendela kanan.
        glow = np.exp(-(((xx - 1840) / 520) ** 2 + ((yy - 470) / 760) ** 2))
        arr = arr + glow[..., None] * np.array([0.075, 0.038, 0.004], dtype=np.float32)
        arr = 0.5 + (arr - 0.5) * 1.05
        arr = np.clip(arr * (0.55 + 0.45 * vig)[..., None], 0, 1)
    elif phase == "malam":
        lum = arr * np.array([0.299, 0.587, 0.114], dtype=np.float32)
        lum = lum.sum(axis=2, keepdims=True)
        arr = arr * 0.54 + lum * 0.18
        arr = arr * np.array([0.82, 0.90, 1.06], dtype=np.float32)
        arr = arr + np.array([0.022, 0.020, 0.030], dtype=np.float32)
        # Jendela tetap hangat seperti lampu luar, tetapi lebih redup.
        win = np.exp(-(((xx - 1860) / 280) ** 2 + ((yy - 360) / 620) ** 2))
        arr = arr + win[..., None] * np.array([0.110, 0.075, 0.025], dtype=np.float32)
        arr = 0.5 + (arr - 0.5) * 1.02
        arr = np.clip(arr * (0.66 + 0.34 * vig)[..., None], 0, 1)
        arr = np.power(np.clip(arr, 0, 1), 0.88)
    else:
        raise ValueError(phase)

    return Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8), "RGB")


def make_wallpapers(base: Image.Image):
    # Malam dibangun dari suasana pagi agar hangatnya tetap terbawa,
    # sesuai varian yang sudah diuji langsung di papan.
    pagi = color_phase(base, "pagi")
    for phase in ("pagi", "siang", "sore", "malam"):
        im = pagi if phase == "pagi" else (
            color_phase(pagi, "malam") if phase == "malam" else color_phase(base, phase)
        )
        im.save(
            LATAR / f"{phase}.jpg",
            "JPEG",
            quality=90,
            optimize=True,
            progressive=True,
            subsampling=1,
        )
        im.resize((960, 540), Image.LANCZOS).save(PREVIEW / f"latar_{phase}.jpg", quality=88)
    # Bersihkan latar PNG dari versi lama supaya paket tidak membawa
    # gambar ganda. lampu.png tetap PNG karena memakai transparansi.
    for phase in ("pagi", "siang", "sore", "malam"):
        lama = LATAR / f"{phase}.png"
        if lama.exists():
            lama.unlink()


def make_lamp_glow():
    w, h = 1920, 1080
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    cx, cy = 1764, 493
    d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
    alpha = 105 * np.exp(-((d / 280) ** 2)) + 14 * np.exp(-((d / 430) ** 2))
    core = 130 * np.exp(-((d / 48) ** 2))
    alpha = np.clip(alpha + core, 0, 190)
    # Kolam cahaya hangat di meja.
    pool = np.exp(-(((xx - 1670) / 300) ** 2 + ((yy - 790) / 190) ** 2))
    alpha = np.clip(alpha + pool * 36, 0, 200)
    rgb = np.zeros((h, w, 4), dtype=np.uint8)
    rgb[..., 0] = 255
    rgb[..., 1] = 207
    rgb[..., 2] = 137
    rgb[..., 3] = alpha.astype(np.uint8)
    im = Image.fromarray(rgb, "RGBA")
    im.save(LATAR / "lampu.png", optimize=True)
    im.resize((960, 540), Image.LANCZOS).convert("RGB").save(PREVIEW / "lampu.jpg", quality=88)


# ---------------------------------------------------------------------------
# ikon
# ---------------------------------------------------------------------------

def icon_canvas(n=96, s=4):
    return Image.new("RGBA", (n * s, n * s), (0, 0, 0, 0)), s


def doc_base(d: ImageDraw.ImageDraw, s: int, accent=CORAL):
    def p(v):
        return round(v * s)
    page = (18, 8, 78, 88)
    d.rounded_rectangle([p(page[0]), p(page[1]), p(page[2]), p(page[3])],
                        radius=p(8), fill=PAPER + (255,), outline=BROWN + (255,), width=p(2.4))
    # lipatan kanan atas
    d.polygon([(p(60), p(8)), (p(78), p(26)), (p(60), p(26))], fill=BUTTER + (255,))
    d.line([(p(60), p(8)), (p(60), p(26)), (p(78), p(26))], fill=BROWN + (255,), width=p(2.0))
    # garis aksen
    d.rounded_rectangle([p(26), p(14), p(50), p(20)], radius=p(3), fill=accent + (255,))


def save_icon(im: Image.Image, s: int, name: str):
    im = im.resize((96, 96), Image.LANCZOS)
    im.save(IKON / f"{name}.png", optimize=True)


def make_file_icon(kind: str):
    im, s = icon_canvas()
    d = ImageDraw.Draw(im)

    def p(v):
        return round(v * s)

    accents = {
        "kosong": SAGE,
        "doc": (127, 170, 190),
        "img": SAGE,
        "pdf": CORAL,
        "ppt": BUTTER_D,
        "xls": SAGE_D,
        "txt": MUTE,
        "kode": CORAL,
        "lain": BROWN,
    }
    doc_base(d, s, accents[kind])

    if kind == "kosong":
        # dokumen kosong dengan tanda plus
        d.ellipse([p(37), p(38), p(59), p(60)], fill=CORAL + (255,))
        d.line([p(48), p(43), p(48), p(55)], fill=PAPER + (255,), width=p(3.0))
        d.line([p(42), p(49), p(54), p(49)], fill=PAPER + (255,), width=p(3.0))
    elif kind == "doc":
        d.rounded_rectangle([p(27), p(34), p(69), p(40)], radius=p(3), fill=(127, 170, 190, 255))
        for y in (48, 56, 64, 72):
            d.rounded_rectangle([p(27), p(y), p(65 if y < 70 else 52), p(y + 4)],
                                radius=p(2), fill=(122, 106, 92, 190))
    elif kind == "img":
        d.rounded_rectangle([p(27), p(34), p(69), p(72)], radius=p(5), fill=(214, 232, 238, 255),
                            outline=(127, 170, 190, 255), width=p(1.8))
        d.ellipse([p(31), p(38), p(41), p(48)], fill=BUTTER + (255,))
        d.polygon([(p(28), p(69)), (p(43), p(50)), (p(53), p(62)), (p(60), p(54)),
                   (p(69), p(69))], fill=SAGE + (255,))
        d.polygon([(p(28), p(69)), (p(43), p(50)), (p(50), p(58)), (p(43), p(69))],
                  fill=SAGE_D + (255,))
    elif kind == "pdf":
        d.rounded_rectangle([p(27), p(36), p(69), p(68)], radius=p(4), fill=(255, 245, 238, 255))
        d.text((p(48), p(52)), "PDF", font=font("Fredoka-Bold.ttf", 7.0, s),
               fill=CORAL_D + (255,), anchor="mm")
    elif kind == "ppt":
        for i, hh in enumerate((12, 22, 17, 28)):
            x = 28 + i * 10
            d.rounded_rectangle([p(x), p(68 - hh), p(x + 6), p(68)], radius=p(2),
                                fill=(BUTTER_D if i % 2 else CORAL) + (255,))
        d.line([p(26), p(69), p(70), p(69)], fill=BROWN + (200,), width=p(1.6))
    elif kind == "xls":
        d.rounded_rectangle([p(27), p(34), p(69), p(70)], radius=p(4), fill=(245, 252, 246, 255),
                            outline=SAGE_D + (255,), width=p(1.8))
        for x in (27, 41, 55):
            d.line([p(x), p(34), p(x), p(70)], fill=SAGE_D + (180,), width=p(1.3))
        for y in (34, 46, 58):
            d.line([p(27), p(y), p(69), p(y)], fill=SAGE_D + (180,), width=p(1.3))
    elif kind == "txt":
        for i, y in enumerate((38, 48, 58, 68)):
            d.rounded_rectangle([p(27), p(y), p(67 if i < 3 else 53), p(y + 4)],
                                radius=p(2), fill=MUTE + (190,))
    elif kind == "kode":
        d.text((p(48), p(52)), "</>", font=font("Fredoka-Bold.ttf", 11.0, s),
               fill=CORAL_D + (255,), anchor="mm")
    else:
        d.ellipse([p(40), p(40), p(56), p(56)], fill=BROWN + (255,))
        d.ellipse([p(45), p(45), p(51), p(51)], fill=PAPER + (255,))

    save_icon(im, s, f"berkas_{kind}")


def make_app_icon(kind: str):
    im, s = icon_canvas()
    d = ImageDraw.Draw(im)

    def p(v):
        return round(v * s)

    if kind == "browser":
        d.ellipse([p(10), p(10), p(86), p(86)], fill=SAGE_L + (255,), outline=SAGE_D + (255,), width=p(2.6))
        d.ellipse([p(21), p(18), p(75), p(78)], fill=(255, 250, 240, 255), outline=(127, 170, 190, 255), width=p(2.2))
        d.ellipse([p(39), p(18), p(57), p(78)], outline=(127, 170, 190, 255), width=p(1.8))
        d.line([p(22), p(42), p(74), p(42)], fill=(127, 170, 190, 255), width=p(1.8))
        d.line([p(22), p(56), p(74), p(56)], fill=(127, 170, 190, 255), width=p(1.8))
        d.arc([p(28), p(24), p(68), p(72)], 200, 340, fill=SAGE_D + (255,), width=p(1.5))
    elif kind == "berkas":
        d.rounded_rectangle([p(12), p(26), p(84), p(78)], radius=p(8), fill=BUTTER + (255,),
                            outline=BUTTER_D + (255,), width=p(2.6))
        d.rounded_rectangle([p(18), p(16), p(48), p(36)], radius=p(6), fill=(250, 229, 166, 255),
                            outline=BUTTER_D + (255,), width=p(2.2))
        d.rounded_rectangle([p(24), p(38), p(72), p(66)], radius=p(5), fill=(255, 249, 230, 120))
    elif kind == "catatan":
        d.rounded_rectangle([p(18), p(12), p(78), p(84)], radius=p(8), fill=CORAL_L + (255,),
                            outline=CORAL_D + (255,), width=p(2.6))
        d.polygon([(p(66), p(12)), (p(78), p(24)), (p(66), p(24))], fill=CORAL + (255,))
        for y in (34, 46, 58):
            d.rounded_rectangle([p(27), p(y), p(61 if y < 50 else 51), p(y + 5)],
                                radius=p(2.5), fill=PAPER + (210,))
        d.ellipse([p(58), p(66), p(68), p(76)], fill=SAGE + (255,))
    elif kind == "pengaturan":
        cx, cy = p(48), p(48)
        for i in range(8):
            a = math.radians(i * 45)
            x = cx + math.cos(a) * p(29)
            y = cy + math.sin(a) * p(29)
            d.rounded_rectangle([x - p(9), y - p(9), x + p(9), y + p(9)], radius=p(5),
                                fill=PAPER + (255,), outline=BROWN + (255,), width=p(2.0))
        d.ellipse([p(20), p(20), p(76), p(76)], fill=PAPER + (255,), outline=BROWN + (255,), width=p(2.6))
        d.ellipse([p(35), p(35), p(61), p(61)], fill=SAGE_L + (255,), outline=BROWN + (255,), width=p(2.2))
        d.ellipse([p(42), p(42), p(54), p(54)], fill=PAPER + (255,))
    elif kind == "musik":
        d.rounded_rectangle([p(14), p(16), p(82), p(80)], radius=p(10), fill=(203, 184, 216, 255),
                            outline=(127, 106, 144, 255), width=p(2.4))
        d.ellipse([p(28), p(50), p(44), p(66)], fill=PAPER + (255,))
        d.ellipse([p(54), p(42), p(70), p(58)], fill=PAPER + (255,))
        d.line([p(42), p(56), p(42), p(28)], fill=PAPER + (255,), width=p(3.0))
        d.line([p(68), p(48), p(68), p(22)], fill=PAPER + (255,), width=p(3.0))
        d.line([p(42), p(28), p(68), p(22)], fill=PAPER + (255,), width=p(4.0))
    elif kind == "lain":
        d.rounded_rectangle([p(14), p(14), p(82), p(82)], radius=p(12), fill=CREAM + (255,),
                            outline=BROWN + (255,), width=p(2.6))
        # bintang kecil sebagai penanda aplikasi lain
        pts = []
        for i in range(10):
            a = math.radians(-90 + i * 36)
            r = 22 if i % 2 == 0 else 9
            pts.append((p(48 + math.cos(a) * r), p(48 + math.sin(a) * r)))
        d.polygon(pts, fill=SAGE_L + (255,), outline=SAGE_D + (255,))
        d.ellipse([p(42), p(42), p(54), p(54)], fill=CORAL + (255,))
    else:
        raise ValueError(kind)

    save_icon(im, s, f"app_{kind}")


def make_gear_only():
    im, s = icon_canvas()

    def p(v):
        return round(v * s)

    d = ImageDraw.Draw(im)
    cx, cy = p(48), p(48)
    for i in range(8):
        a = math.radians(i * 45)
        x = cx + math.cos(a) * p(29)
        y = cy + math.sin(a) * p(29)
        d.rounded_rectangle([x - p(9), y - p(9), x + p(9), y + p(9)], radius=p(5),
                            fill=CREAM + (255,), outline=BROWN + (255,), width=p(2.2))
    d.ellipse([p(20), p(20), p(76), p(76)], fill=CREAM + (255,), outline=BROWN + (255,), width=p(2.8))
    d.ellipse([p(35), p(35), p(61), p(61)], fill=SAGE_L + (255,), outline=BROWN + (255,), width=p(2.2))
    d.ellipse([p(42), p(42), p(54), p(54)], fill=CREAM + (255,))
    save_icon(im, s, "ikon_gear")


def make_icons():
    for kind in ("kosong", "doc", "img", "pdf", "ppt", "xls", "txt", "kode", "lain"):
        make_file_icon(kind)
    for kind in ("browser", "berkas", "catatan", "pengaturan", "musik", "lain"):
        make_app_icon(kind)
    make_gear_only()

    # lembar pratinjau
    names = ["berkas_kosong", "berkas_doc", "berkas_img", "berkas_pdf", "berkas_ppt",
             "berkas_xls", "berkas_txt", "berkas_kode", "berkas_lain",
             "app_browser", "app_berkas", "app_catatan", "app_pengaturan", "app_musik", "app_lain", "ikon_gear"]
    sheet = Image.new("RGBA", (7 * 110, 2 * 110), (255, 247, 232, 255))
    for i, n in enumerate(names):
        ic = Image.open(IKON / f"{n}.png").resize((86, 86), Image.LANCZOS)
        sheet.alpha_composite(ic, ((i % 7) * 110 + 12, (i // 7) * 110 + 12))
    sheet.convert("RGB").save(PREVIEW / "ikon_sheet.jpg", quality=92)


# ---------------------------------------------------------------------------
# akuarium
# ---------------------------------------------------------------------------

def tank_water(size, radius):
    w, h = size
    grad = vertical_gradient(size, (198, 235, 238, 238), (83, 146, 158, 248))
    mask = rounded_mask(size, radius)
    grad.putalpha(Image.composite(grad.getchannel("A"), Image.new("L", size, 0), mask))
    return grad


def draw_seaweed(d, s, x, base_y, height, color, width, phase=0.0, leaves=7):
    pts = []
    for i in range(41):
        t = i / 40
        yy = base_y - height * t
        xx = x + math.sin(t * 5.0 + phase) * (10 + 7 * t) * s
        pts.append((xx * s, yy * s))
    d.line(pts, fill=color + (255,), width=max(1, round(width * s)), joint="curve")
    for i in range(leaves):
        t = 0.12 + 0.78 * i / max(1, leaves - 1)
        yy = base_y - height * t
        xx = x + math.sin(t * 5.0 + phase) * (10 + 7 * t)
        side = -1 if i % 2 else 1
        lx = xx + side * (9 + 4 * math.sin(i)) * s
        ly = (yy - 5) * s
        d.ellipse([lx - 9 * s, ly - 4 * s, lx + 9 * s, ly + 4 * s], fill=color + (255,))


def make_tank():
    S = 2
    W, H = 560, 245
    im = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    def p(v):
        return round(v * S)

    # bayangan bawah
    sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.ellipse([p(26), p(214), p(534), p(244)], fill=(55, 36, 24, 74))
    sh = sh.filter(ImageFilter.GaussianBlur(p(5)))
    im.alpha_composite(sh)

    # meja/stand kayu
    d.rounded_rectangle([p(20), p(202), p(540), p(233)], radius=p(9),
                        fill=(201, 133, 74, 255))
    d.rounded_rectangle([p(20), p(202), p(540), p(214)], radius=p(8),
                        fill=(226, 157, 92, 255))
    d.rounded_rectangle([p(20), p(222), p(540), p(233)], radius=p(7),
                        fill=(169, 100, 53, 255))
    # kaki pendek
    for x in (54, 486):
        d.rounded_rectangle([p(x), p(228), p(x + 20), p(242)], radius=p(4),
                            fill=(160, 94, 49, 255))
    # papan nama
    d.rounded_rectangle([p(224), p(211), p(336), p(230)], radius=p(6),
                        fill=(255, 250, 240, 255), outline=(176, 88, 76, 255), width=p(1.6))
    d.text((p(280), p(220)), "akuarium", font=font("Chewy-Regular.ttf", 8.2, S),
           fill=(176, 88, 76, 255), anchor="mm")

    # air
    water = tank_water((540 * S, 200 * S), p(15))
    im.alpha_composite(water, (p(10), p(8)))

    # pasir
    sand = Image.new("RGBA", im.size, (0, 0, 0, 0))
    sd = ImageDraw.Draw(sand)
    pts = [(p(12), p(205))]
    for i in range(25):
        x = 12 + i * 22.3
        y = 178 + math.sin(i * 0.72) * 4 + (3 if i % 3 == 0 else 0)
        pts.append((p(x), p(y)))
    pts += [(p(552), p(205))]
    sd.polygon(pts, fill=(232, 212, 174, 255))
    # lapisan pasir lebih gelap
    pts2 = [(p(12), p(205))]
    for i in range(25):
        x = 12 + i * 22.3
        y = 190 + math.sin(i * 0.55 + 1) * 3
        pts2.append((p(x), p(y)))
    pts2 += [(p(552), p(205))]
    sd.polygon(pts2, fill=(210, 183, 142, 255))
    # butiran
    rng = np.random.default_rng(7)
    for _ in range(180):
        x = rng.uniform(24, 546)
        y = rng.uniform(182, 204)
        r = rng.uniform(0.8, 2.2)
        c = [(255, 245, 218, 180), (190, 156, 113, 150), (244, 226, 190, 160)][int(rng.integers(0, 3))]
        sd.ellipse([p(x - r), p(y - r * 0.6), p(x + r), p(y + r * 0.6)], fill=c)
    im.alpha_composite(sand)

    # batu
    rocks = [
        (120, 182, 184, 205, (142, 156, 150, 255), (110, 126, 120, 255)),
        (160, 190, 208, 207, (172, 181, 170, 255), (140, 152, 143, 255)),
        (438, 184, 500, 205, (133, 151, 153, 255), (101, 121, 124, 255)),
        (404, 193, 454, 207, (168, 174, 163, 255), (136, 145, 136, 255)),
    ]
    for x0, y0, x1, y1, fill, line in rocks:
        d.ellipse([p(x0), p(y0), p(x1), p(y1)], fill=fill, outline=line, width=p(1.4))
        d.arc([p(x0 + 6), p(y0 + 4), p(x1 - 8), p(y1 - 4)], 200, 320, fill=(235, 240, 230, 120), width=p(1.2))

    # kayu apung
    d.line([(p(330), p(190)), (p(352), p(166)), (p(380), p(178)), (p(398), p(158)),
            (p(424), p(170))], fill=(139, 92, 58, 255), width=p(5), joint="curve")
    d.line([(p(330), p(190)), (p(352), p(166)), (p(380), p(178)), (p(398), p(158)),
            (p(424), p(170))], fill=(172, 120, 76, 255), width=p(2), joint="curve")

    # tanaman belakang
    draw_seaweed(d, S, 74, 198, 78, (62, 126, 112), 3.2, 0.2, 8)
    draw_seaweed(d, S, 94, 200, 58, (86, 148, 116), 2.8, 1.7, 7)
    draw_seaweed(d, S, 486, 198, 84, (66, 132, 116), 3.4, 2.4, 8)
    draw_seaweed(d, S, 466, 200, 62, (94, 157, 122), 2.6, 0.8, 7)
    draw_seaweed(d, S, 244, 198, 48, (107, 157, 104), 2.4, 3.0, 6)
    # tanaman merah
    draw_seaweed(d, S, 300, 198, 56, (208, 120, 108), 2.6, 1.1, 6)
    # tanaman kecil depan
    draw_seaweed(d, S, 210, 201, 30, (94, 157, 112), 2.0, 0.4, 4)
    draw_seaweed(d, S, 512, 201, 34, (80, 142, 122), 2.0, 2.0, 4)

    # gelembung statis kecil di dekat batu
    for (x, y, r) in [(490, 150, 2.4), (496, 132, 1.8), (504, 118, 1.4), (486, 166, 1.6)]:
        d.ellipse([p(x - r), p(y - r), p(x + r), p(y + r)], fill=(255, 255, 255, 80),
                  outline=(255, 255, 255, 155), width=p(0.8))

    # batu aerasi
    d.rounded_rectangle([p(500), p(190), p(520), p(202)], radius=p(3), fill=(125, 136, 132, 255))
    d.line([(p(510), p(190)), (p(510), p(60)), (p(536), p(44))], fill=(205, 224, 222, 130), width=p(1.4))

    # sinar cahaya
    rays = Image.new("RGBA", im.size, (0, 0, 0, 0))
    rd = ImageDraw.Draw(rays)
    rd.polygon([(p(120), p(20)), (p(190), p(20)), (p(270), p(198)), (p(160), p(198))],
               fill=(255, 255, 240, 18))
    rd.polygon([(p(300), p(20)), (p(350), p(20)), (p(410), p(198)), (p(330), p(198))],
               fill=(255, 255, 240, 14))
    im.alpha_composite(rays)

    # kaca: bingkai luar dan kilau
    d.rounded_rectangle([p(10), p(8), p(550), p(208)], radius=p(17),
                        outline=(246, 252, 248, 235), width=p(3.0))
    d.rounded_rectangle([p(10), p(8), p(550), p(208)], radius=p(17),
                        outline=(154, 184, 181, 110), width=p(1.0))
    d.rounded_rectangle([p(16), p(14), p(544), p(22)], radius=p(4),
                        fill=(245, 253, 250, 80))
    d.line([(p(26), p(28)), (p(26), p(190))], fill=(255, 255, 255, 55), width=p(4))
    d.line([(p(536), p(28)), (p(536), p(186))], fill=(255, 255, 255, 38), width=p(3))

    # siput kecil di kaca
    d.ellipse([p(522), p(150), p(538), p(166)], fill=(234, 211, 176, 220), outline=(150, 121, 90, 200), width=p(1.0))
    d.arc([p(526), p(154), p(534), p(162)], 20, 320, fill=(150, 121, 90, 220), width=p(1.0))

    im = im.resize((W, H), Image.LANCZOS)
    im.save(AKU / "akuarium.png", optimize=True)
    im.resize((W * 2, H * 2), Image.LANCZOS).save(PREVIEW / "akuarium_2x.png")


def make_tank_glow():
    W, H = 560, 245
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    # cahaya biru lembut di sekitar kaca
    inside = np.exp(-(((xx - 280) / 240) ** 2 + ((yy - 120) / 130) ** 2))
    rim = np.exp(-(((xx - 280) / 300) ** 2 + ((yy - 220) / 45) ** 2))
    alpha = np.clip(inside * 52 + rim * 40, 0, 88)
    arr = np.zeros((H, W, 4), dtype=np.uint8)
    arr[..., 0] = 158
    arr[..., 1] = 220
    arr[..., 2] = 225
    arr[..., 3] = alpha.astype(np.uint8)
    im = Image.fromarray(arr, "RGBA").filter(ImageFilter.GaussianBlur(8))
    im.save(AKU / "akuarium_cahaya.png", optimize=True)
    im.save(PREVIEW / "akuarium_cahaya.png")


def make_fish(name: str, body, tail, fin):
    S = 4
    W, H = 96, 60
    im = Image.new("RGBA", (W * S, H * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    def p(v):
        return round(v * S)

    # sirip ekor
    d.polygon([(p(20), p(30)), (p(5), p(12)), (p(9), p(30)), (p(5), p(48))],
              fill=tail + (255,))
    d.polygon([(p(20), p(30)), (p(5), p(12)), (p(9), p(30))], fill=fin + (255,))
    # sirip punggung dan perut
    d.polygon([(p(32), p(18)), (p(52), p(8)), (p(58), p(20))], fill=fin + (255,))
    d.polygon([(p(38), p(42)), (p(52), p(52)), (p(56), p(41))], fill=fin + (255,))
    # badan
    d.ellipse([p(18), p(12), p(84), p(48)], fill=body + (255,),
              outline=(80, 58, 44, 90), width=p(1.1))
    # gradasi perut
    d.ellipse([p(30), p(28), p(80), p(48)], fill=(255, 250, 240, 55))
    # garis insang
    d.arc([p(28), p(16), p(44), p(44)], 270, 90, fill=(80, 58, 44, 90), width=p(1.0))
    # mata
    d.ellipse([p(70), p(22), p(80), p(32)], fill=(255, 252, 244, 255),
              outline=(80, 58, 44, 150), width=p(0.9))
    d.ellipse([p(74), p(25), p(79), p(30)], fill=(42, 29, 20, 255))
    d.ellipse([p(75), p(26), p(77), p(28)], fill=(255, 255, 255, 230))
    # mulut
    d.arc([p(80), p(32), p(88), p(38)], 20, 160, fill=(80, 58, 44, 170), width=p(1.0))
    # kilau
    d.arc([p(28), p(16), p(64), p(36)], 200, 320, fill=(255, 255, 255, 80), width=p(1.6))

    im = im.resize((W, H), Image.LANCZOS)
    im.save(AKU / f"ikan_{name}_kanan.png", optimize=True)
    im.transpose(Image.FLIP_LEFT_RIGHT).save(AKU / f"ikan_{name}_kiri.png", optimize=True)


def make_fish_all():
    make_fish("coral", (232, 128, 116), (214, 96, 84), (246, 178, 164))
    make_fish("kuning", (245, 199, 96), (226, 169, 61), (252, 224, 149))
    make_fish("biru", (116, 166, 190), (88, 138, 164), (167, 204, 220))
    make_fish("lavender", (178, 154, 198), (153, 126, 178), (208, 188, 224))

    # pratinjau
    sheet = Image.new("RGBA", (4 * 110, 80), (198, 235, 238, 255))
    for i, n in enumerate(("coral", "kuning", "biru", "lavender")):
        ic = Image.open(AKU / f"ikan_{n}_kanan.png").resize((96, 60), Image.LANCZOS)
        sheet.alpha_composite(ic, (i * 110 + 7, 10))
    sheet.convert("RGB").save(PREVIEW / "ikan_sheet.jpg", quality=92)


def make_bubble():
    S = 4
    W = 24
    im = Image.new("RGBA", (W * S, W * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([2 * S, 2 * S, 22 * S, 22 * S], fill=(255, 255, 255, 42),
              outline=(255, 255, 255, 165), width=round(1.4 * S))
    d.arc([4 * S, 4 * S, 20 * S, 20 * S], 210, 300, fill=(255, 255, 255, 220), width=round(1.2 * S))
    im = im.resize((W, W), Image.LANCZOS)
    im.save(AKU / "gelembung.png", optimize=True)


def make_pellet():
    S = 4
    W = 12
    im = Image.new("RGBA", (W * S, W * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([1 * S, 1 * S, 11 * S, 11 * S], fill=(143, 94, 52, 255),
              outline=(104, 64, 34, 255), width=round(0.8 * S))
    d.ellipse([3 * S, 3 * S, 6 * S, 6 * S], fill=(196, 148, 99, 220))
    im = im.resize((W, W), Image.LANCZOS)
    im.save(AKU / "pelet.png", optimize=True)


# ---------------------------------------------------------------------------
# banner RMSKIN
# ---------------------------------------------------------------------------

def make_banner():
    base = Image.open(LATAR / "pagi.jpg").convert("RGB")
    # crop area papan dan meja
    crop = base.crop((110, 20, 1250, 760)).resize((600, 390), Image.LANCZOS)
    crop = crop.crop((0, 65, 600, 325))
    veil = Image.new("RGBA", (600, 260), (42, 29, 20, 108))
    crop = Image.alpha_composite(crop.convert("RGBA"), veil)
    d = ImageDraw.Draw(crop)
    d.rounded_rectangle([38, 34, 562, 226], radius=24, fill=(255, 250, 240, 238),
                        outline=(240, 179, 168, 255), width=3)
    d.text((300, 88), "Pojok Kerja", font=font("Chewy-Regular.ttf", 42),
           fill=CORAL + (255,), anchor="mm")
    d.text((300, 137), "meja kecil, ide besar", font=font("Fredoka-SemiBold.ttf", 12),
           fill=MUTE + (255,), anchor="mm")
    d.line([(150, 160), (450, 160)], fill=(229, 203, 178, 255), width=2)
    d.text((300, 181), "Rainmeter 4.5.28+  •  papan kerja hangat", font=font("Fredoka-Regular.ttf", 9),
           fill=MUTE + (255,), anchor="mm")
    crop.convert("RGB").save(SRC / "assets" / "rmskin.bmp", format="BMP")
    crop.convert("RGB").save(PREVIEW / "banner.jpg", quality=92)


def copy_fonts_scripts():
    for p in FONT.glob("*"):
        p.unlink()
    for p in (SRC / "assets" / "fonts").glob("*.ttf"):
        shutil.copy2(p, FONT / p.name)
    shutil.copy2(SRC / "assets" / "fonts" / "Lisensi-Font.txt", FONT / "Lisensi-Font.txt")


def main():
    print("wallpaper...")
    base = clean_wallpaper()
    base.save(ASSETS / "wallpaper_bersih.png", optimize=True)
    make_wallpapers(base)
    make_lamp_glow()
    print("ikon...")
    make_icons()
    print("akuarium...")
    make_tank()
    make_tank_glow()
    make_fish_all()
    make_bubble()
    make_pellet()
    print("banner...")
    make_banner()
    print("font...")
    copy_fonts_scripts()
    print("selesai")


if __name__ == "__main__":
    main()
