"""Membuat banner RMSKIN.bmp untuk Classic Board.

Banner digambar dua kali ukuran (1200x520), lalu diperkecil ke 600x260
supaya tepi lengkung dan teks tetap halus. Latar memakai cuplikan kartu
hangat, panel krem, dan kucing oranye yang sama dengan papan.

Jalankan dari akar repo:
    py ClassicBoard/source/scripts/make_banner.py
"""

from __future__ import annotations

import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

from make_assets import icon  # noqa: E402

ROOT = SCRIPT_DIR.parents[1]
FONTS = ROOT / "skin" / "@Resources" / "Fonts"
OUT = ROOT / "source" / "assets" / "rmskin.bmp"

W, H = 600, 260
S = 2

INK = (62, 44, 36, 255)
INK_SOFT = (118, 92, 77, 255)
MUTED = (158, 134, 118, 255)
ACCENT = (242, 166, 92, 255)
ACCENT_DARK = (214, 129, 55, 255)
ACCENT_SOFT = (252, 231, 209, 255)
CREAM = (255, 251, 245, 255)
EDGE = (242, 210, 180, 255)
PINK = (255, 226, 224, 255)
YELLOW = (255, 243, 199, 255)
BG_TOP = (250, 232, 215)
BG_BOTTOM = (238, 195, 161)


def sc(value: float) -> int:
    return int(round(value * S))


def box(x: float, y: float, w: float, h: float) -> tuple[int, int, int, int]:
    return sc(x), sc(y), sc(x + w), sc(y + h)


def font(name: str, size: float) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONTS / name), sc(size))


def fit_font(name: str, size: float, text: str, max_w: float):
    while size > 8:
        f = font(name, size)
        if f.getbbox(text)[2] - f.getbbox(text)[0] <= sc(max_w):
            return f
        size -= 0.5
    return font(name, size)


def soft_shadow(size: tuple[int, int], draw_fn, blur: float) -> Image.Image:
    layer = Image.new("RGBA", size, (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(layer))
    return layer.filter(ImageFilter.GaussianBlur(sc(blur)))


def alpha_icon(name: str, size: float, alpha: int) -> Image.Image:
    im = icon(name).resize((sc(size), sc(size)), Image.LANCZOS)
    mask = im.getchannel("A").point(lambda a: a * alpha // 255)
    im.putalpha(mask)
    return im


def main() -> None:
    im = Image.new("RGBA", (sc(W), sc(H)), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    # Latar bergradasi hangat.
    for y in range(sc(H)):
        t = y / max(1, sc(H) - 1)
        color = tuple(
            round(BG_TOP[i] + (BG_BOTTOM[i] - BG_TOP[i]) * t) for i in range(3)
        )
        d.line(((0, y), (sc(W), y)), fill=color + (255,))

    # Cuplikan kartu di balik panel.
    d.rounded_rectangle(box(-18, -22, 220, 170), radius=sc(18),
                        fill=(255, 249, 242, 190),
                        outline=(243, 225, 209, 170), width=sc(1))
    d.rounded_rectangle(box(-18, -22, 220, 170), radius=sc(18),
                        outline=(243, 225, 209, 160), width=sc(1))
    d.rounded_rectangle(box(10, 10, 92, 8), radius=sc(4),
                        fill=ACCENT[:3] + (120,))
    d.rounded_rectangle(box(430, -30, 210, 160), radius=sc(18),
                        fill=(255, 244, 236, 185),
                        outline=(243, 225, 209, 150), width=sc(1))
    d.ellipse(box(548, 16, 30, 30), fill=YELLOW[:3] + (200,))
    d.rounded_rectangle(box(-38, 196, 220, 110), radius=sc(18),
                        fill=(255, 250, 244, 175),
                        outline=(243, 225, 209, 140), width=sc(1))
    d.rounded_rectangle(box(430, 202, 200, 100), radius=sc(18),
                        fill=(255, 246, 238, 180),
                        outline=(243, 225, 209, 140), width=sc(1))
    d.rounded_rectangle(box(452, 222, 76, 8), radius=sc(4),
                        fill=PINK[:3] + (150,))

    # Jejak kaki samar.
    for name, x, y, size, alpha in (
        ("paw", 16, 36, 16, 70),
        ("paw", 4, 236, 14, 55),
        ("paw", 566, 218, 16, 60),
        ("paw", 238, 12, 12, 50),
    ):
        im.alpha_composite(alpha_icon(name, size, alpha), (sc(x), sc(y)))

    # Bayangan panel.
    def draw_shadow(pd: ImageDraw.ImageDraw) -> None:
        pd.rounded_rectangle(
            (sc(34), sc(36), sc(566), sc(236)),
            radius=sc(30), fill=(80, 50, 30, 70),
        )

    im.alpha_composite(soft_shadow(im.size, draw_shadow, 5))

    # Panel krem.
    d.rounded_rectangle(box(30, 30, 540, 200), radius=sc(24),
                        fill=CREAM, outline=EDGE, width=sc(1.5))
    # Garis aksen tipis di sisi dalam panel.
    d.rounded_rectangle(box(34, 34, 532, 192), radius=sc(21),
                        outline=(247, 224, 203, 255), width=sc(1))

    # Kucing oranye duduk di bibir panel.
    cat = icon("cat").resize((sc(64), sc(64)), Image.LANCZOS)
    im.alpha_composite(cat, (sc(454), sc(2)))

    # Judul dan keterangan.
    title = fit_font("Fredoka-Bold.ttf", 43, "Classic Board", 330)
    d.text((sc(56), sc(48)), "Classic Board", font=title, fill=INK,
           anchor="lt")
    sub1 = font("Fredoka-Regular.ttf", 13.5)
    d.text((sc(58), sc(104)), "Papan hangat untuk hari yang tenang.",
           font=sub1, fill=INK_SOFT, anchor="lt")
    sub2 = font("Fredoka-Regular.ttf", 13.5)
    d.text((sc(58), sc(124)),
           "Cuaca, kalender, tugas, timer, dan catatan.",
           font=sub2, fill=INK_SOFT, anchor="lt")

    # Chip merek.
    chip_w = 108
    d.rounded_rectangle(box(56, 156, chip_w, 24), radius=sc(12),
                        fill=ACCENT_SOFT, outline=(244, 210, 176, 255),
                        width=sc(1))
    chip = font("Fredoka-SemiBold.ttf", 9.5)
    d.text((sc(56 + chip_w / 2), sc(168)), "PurrlyPulse", font=chip,
           fill=ACCENT_DARK, anchor="mm")

    # Catatan tangan di kanan bawah.
    script = font("Chewy-Regular.ttf", 23)
    d.text((sc(546), sc(206)), "stay cozy", font=script,
           fill=ACCENT_DARK, anchor="rs")

    # Bingkai luar tipis.
    d.rounded_rectangle(box(0, 0, W - 1, H - 1), radius=sc(10),
                        outline=(224, 176, 136, 255), width=sc(1))

    final = im.convert("RGB").resize((W, H), Image.LANCZOS)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    final.save(OUT, format="BMP")
    print(f"rmskin.bmp: {OUT} ({OUT.stat().st_size} byte, {final.size})")


if __name__ == "__main__":
    main()
