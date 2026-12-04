"""Membuat ikon play/pause transparan untuk Focus FM.

Lingkaran gelap sudah ada di wallpaper; berkas ini hanya berisi
glyph putih sehingga tidak ada lingkaran ganda saat dipasang.

Jalankan:
    py D:\\Pegboard\\BluePastel\\source\\scripts\\make_focus_icons.py
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
DEST = ROOT / "skin" / "@Resources" / "Images" / "Focus"
SIZE = 60
SCALE = 4


def canvas() -> Image.Image:
    return Image.new("RGBA", (SIZE * SCALE, SIZE * SCALE), (0, 0, 0, 0))


def save(im: Image.Image, name: str) -> None:
    im = im.resize((SIZE, SIZE), Image.LANCZOS)
    DEST.mkdir(parents=True, exist_ok=True)
    im.save(DEST / name)
    print("wrote", DEST / name)


def main() -> None:
    # Play: segitiga dengan titik berat tepat di tengah kanvas.
    # Titik berat (22+22+46)/3 = 30 dan (18+42+30)/3 = 30.
    im = canvas()
    d = ImageDraw.Draw(im)
    d.polygon([(22 * SCALE, 18 * SCALE),
               (22 * SCALE, 42 * SCALE),
               (46 * SCALE, 30 * SCALE)], fill=(255, 253, 250, 255))
    save(im, "play.png")

    # Pause: dua batang membulat, simetris di tengah.
    im = canvas()
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((21 * SCALE, 19 * SCALE, 27 * SCALE, 41 * SCALE),
                        radius=2 * SCALE, fill=(255, 253, 250, 255))
    d.rounded_rectangle((33 * SCALE, 19 * SCALE, 39 * SCALE, 41 * SCALE),
                        radius=2 * SCALE, fill=(255, 253, 250, 255))
    save(im, "pause.png")


if __name__ == "__main__":
    main()
