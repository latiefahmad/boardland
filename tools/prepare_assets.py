"""Siapkan aset web dari tangkapan layar dan font skin.

Jalankan dari akar repo:
    py tools/prepare_assets.py
"""

from __future__ import annotations

import shutil
from pathlib import Path

from fontTools import subset
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[1]
SHOTS = ROOT / "site" / "screenshots"
FONT_SRC = ROOT / "BluePastel" / "skin" / "@Resources" / "Fonts"
FONT_OUT = ROOT / "docs" / "assets" / "fonts"
IMG_OUT = ROOT / "docs" / "assets" / "img"

PAPER = "#FFF6E6"
PAPER_DARK = "#F3DFC0"
INK = "#2E2118"
RED = "#B23D37"
YELLOW = "#F2C14E"
MUTED = "#6D5747"

FONT_FILES = {
    "fredoka-regular": ("Fredoka-Regular.ttf", "Fredoka", 400),
    "fredoka-semibold": ("Fredoka-SemiBold.ttf", "Fredoka", 600),
    "fredoka-bold": ("Fredoka-Bold.ttf", "Fredoka", 700),
    "chewy-regular": ("Chewy-Regular.ttf", "Chewy", 400),
}

UNICODE_RANGES = [
    (0x0020, 0x007E),  # Basic Latin
    (0x00A0, 0x00FF),  # Latin-1 Supplement
    (0x2013, 0x2014),  # en dash, em dash (font coverage, not copy)
    (0x2018, 0x201D),  # quotes
    (0x2022, 0x2022),  # bullet
    (0x2026, 0x2026),  # ellipsis
    (0x00B7, 0x00B7),  # middle dot
    (0x00D7, 0x00D7),  # multiplication sign
    (0x2190, 0x2193),  # arrows
]


def subset_fonts() -> None:
    FONT_OUT.mkdir(parents=True, exist_ok=True)
    for stem, (source, family, weight) in FONT_FILES.items():
        src = FONT_SRC / source
        dst = FONT_OUT / f"{stem}.woff2"
        options = subset.Options()
        options.flavor = "woff2"
        options.layout_features = ["kern", "liga", "calt"]
        options.name_IDs = ["*"]
        options.name_legacy = True
        options.name_languages = ["*"]
        options.notdef_outline = True
        font = subset.load_font(str(src), options)
        subsetter = subset.Subsetter(options=options)
        subsetter.populate(unicodes=unicode_set())
        subsetter.subset(font)
        subset.save_font(font, str(dst), options)
        font.close()
        print(f"font  {dst.relative_to(ROOT)}  {dst.stat().st_size} byte  ({family} {weight})")


def unicode_set() -> set[int]:
    values: set[int] = set()
    for start, end in UNICODE_RANGES:
        values.update(range(start, end + 1))
    return values


def webp(source: Path, out: Path, size: tuple[int, int]) -> None:
    img = Image.open(source).convert("RGB")
    if img.width > size[0]:
        img = img.resize(size, Image.Resampling.LANCZOS)
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out, "WEBP", quality=84, method=6)
    print(f"image {out.relative_to(ROOT)}  {img.width}x{img.height}  {out.stat().st_size} byte")


def make_images() -> None:
    specs = [
        ("bluepastel", (1363, 767)),
        ("papankerja", (1600, 900)),
        ("pojokkerja", (1600, 900)),
    ]
    for name, full_size in specs:
        source = SHOTS / f"{name}.png"
        webp(source, IMG_OUT / f"{name}.webp", full_size)
        webp(source, IMG_OUT / f"{name}-800.webp", (800, 450))
    shutil.copy2(
        ROOT / "BluePastel" / "skin" / "@Resources" / "Images" / "Cat" / "kucing-idle-1-kanan.png",
        IMG_OUT / "kucing.png",
    )
    print("image", (IMG_OUT / "kucing.png").relative_to(ROOT))


def rounded_card(image: Image.Image, border: int = 3) -> Image.Image:
    card = Image.new("RGBA", (image.width + border * 2 + 16, image.height + border * 2 + 16), (0, 0, 0, 0))
    shadow = Image.new("RGBA", card.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(shadow)
    draw.rounded_rectangle(
        (10, 12, card.width - 2, card.height - 2),
        radius=8,
        fill=(46, 33, 24, 60),
    )
    shadow = shadow.filter(ImageFilter.GaussianBlur(6))
    card.alpha_composite(shadow)
    draw = ImageDraw.Draw(card)
    draw.rounded_rectangle(
        (4, 4, card.width - 8, card.height - 12),
        radius=6,
        fill=(255, 253, 248, 255),
        outline=INK,
        width=border,
    )
    inner = image.convert("RGBA")
    card.alpha_composite(inner, (12, 12))
    return card


def make_og() -> None:
    width, height = 1200, 630
    canvas = Image.new("RGB", (width, height), PAPER)
    draw = ImageDraw.Draw(canvas)

    # Tekstur titik halus, seperti papan berlubang.
    for y in range(16, height, 26):
        for x in range(16, width, 26):
            draw.ellipse((x, y, x + 3, y + 3), fill=(46, 33, 24, 20))

    # Bingkai tipis di tepi, memberi kesan kertas.
    draw.rectangle((18, 18, width - 19, height - 19), outline=(46, 33, 24), width=2)

    chewy = ImageFont.truetype(str(FONT_SRC / "Chewy-Regular.ttf"), 84)
    fredoka = ImageFont.truetype(str(FONT_SRC / "Fredoka-Regular.ttf"), 28)
    fredoka_semibold = ImageFont.truetype(str(FONT_SRC / "Fredoka-SemiBold.ttf"), 22)
    fredoka_small = ImageFont.truetype(str(FONT_SRC / "Fredoka-Regular.ttf"), 20)

    draw.text((58, 50), "Pegboard", font=fredoka_semibold, fill=RED)
    draw.text((58, 112), "Meja kerja,", font=chewy, fill=INK)
    draw.text((58, 204), "sesuai suasana.", font=chewy, fill=INK)

    # Stabilo kuning di belakang kata kedua.
    word_box = draw.textbbox((58, 204), "sesuai suasana.", font=chewy)
    draw.rectangle(
        (word_box[0] - 2, word_box[3] - 14, word_box[2] + 2, word_box[3] + 2),
        fill=(242, 193, 78, 150),
    )
    draw.text((58, 204), "sesuai suasana.", font=chewy, fill=INK)

    draw.text((60, 336), "Tiga skin Rainmeter untuk Windows.", font=fredoka, fill=MUTED)
    draw.line((60, 394, 360, 394), fill=RED, width=4)
    draw.text((60, 430), "Rainmeter 5.0+   ·   Windows 10/11   ·   Gratis", font=fredoka_small, fill=MUTED)
    draw.text((60, 524), "latiefahmad.github.io/boardland", font=fredoka_small, fill=INK)

    cards = [
        ("bluepastel", (676, 56), -3.2),
        ("papankerja", (722, 196), 2.4),
        ("pojokkerja", (676, 342), -1.6),
    ]
    for name, position, angle in cards:
        shot = Image.open(IMG_OUT / f"{name}-800.webp").convert("RGB").resize((430, 242), Image.Resampling.LANCZOS)
        card = rounded_card(shot)
        rotated = card.rotate(angle, expand=True, resample=Image.Resampling.BICUBIC)
        canvas.paste(rotated, position, rotated)

    # Pin merah kecil di kartu teratas.
    draw.ellipse((744, 43, 770, 69), fill=RED, outline=INK, width=2)
    draw.ellipse((751, 50, 757, 56), fill=PAPER)

    out = IMG_OUT / "og.jpg"
    canvas.save(out, "JPEG", quality=91, optimize=True, progressive=True)
    print(f"image {out.relative_to(ROOT)}  {out.stat().st_size} byte")


FAVICON = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64">
  <rect x="3" y="3" width="58" height="58" rx="13" fill="#FFF6E6" stroke="#2E2118" stroke-width="4"/>
  <circle cx="20" cy="20" r="4" fill="#2E2118"/>
  <circle cx="44" cy="20" r="4" fill="#2E2118"/>
  <circle cx="20" cy="40" r="4" fill="#2E2118"/>
  <circle cx="44" cy="40" r="4" fill="#2E2118"/>
  <circle cx="32" cy="30" r="10" fill="#B23D37"/>
  <circle cx="32" cy="30" r="3.5" fill="#FFF6E6"/>
</svg>
"""


def make_favicon() -> None:
    out = IMG_OUT / "favicon.svg"
    out.write_text(FAVICON, encoding="utf-8")
    print(f"image {out.relative_to(ROOT)}")


def main() -> None:
    subset_fonts()
    make_images()
    make_og()
    make_favicon()


if __name__ == "__main__":
    main()
