"""Potong latar gambar kucing Cat Board.

Gambar asli disimpan di ``source/assets/cats/raw``. Skrip ini membuat versi
PNG transparan di ``source/assets/cats`` yang dipakai ``make_assets.py`` saat
menggambar wallpaper. Latar dihapus dengan flood-fill berbasis warna sudut,
jadi bayangan dan tepi stiker ikut hilang tanpa menggerus bulu di dalam garis
luar kucing.

Butuh numpy dan scipy (hanya untuk skrip ini, bukan build utama):

    py CatBoard/source/scripts/make_cat_cutouts.py
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

ROOT = Path(__file__).resolve().parents[2]
CATS = ROOT / "source" / "assets" / "cats"
RAW = CATS / "raw"

# nama keluaran, berkas asli, toleransi warna latar
FILES = (
    ("cat-pink.png", "cat-pink.png", 40),
    ("cat-pizza.png", "cat-pizza.jpg", 55),
    ("cat-red.png", "cat-red.jpg", 55),
    ("cat-white.png", "cat-white.jpg", 55),
    ("cat-bottom.png", "cat-bottom.png", 40),
    ("cat-face.png", "cat-face.jpg", 100),
)


def cutout(path: Path, tolerance: int) -> Image.Image:
    """Hapus latar yang menyambung ke tepi gambar."""
    im = Image.open(path).convert("RGB")
    arr = np.asarray(im).astype(np.int16)
    border = np.concatenate([arr[0], arr[-1], arr[:, 0], arr[:, -1]], axis=0)
    bg = np.median(border, axis=0)
    near = np.max(np.abs(arr - bg), axis=2) <= tolerance
    labels, _ = ndimage.label(near)
    edge = np.unique(
        np.concatenate([labels[0], labels[-1], labels[:, 0], labels[:, -1]])
    )
    edge = edge[edge > 0]
    alpha = np.where(np.isin(labels, edge), 0, 255).astype(np.uint8)
    out = np.dstack([np.asarray(im, dtype=np.uint8), alpha])
    im = Image.fromarray(out, "RGBA")
    # Haluskan tepi satu piksel agar tidak bergerigi saat diperkecil.
    im.putalpha(im.getchannel("A").filter(ImageFilter.GaussianBlur(0.7)))
    im = im.crop(im.getbbox())
    padded = Image.new("RGBA", (im.width + 4, im.height + 4))
    padded.alpha_composite(im, (2, 2))
    return padded


def main() -> None:
    for name, source, tolerance in FILES:
        src = RAW / source
        if not src.is_file():
            raise SystemExit(f"Gambar asli tidak ditemukan: {src}")
        im = cutout(src, tolerance)
        out = CATS / name
        im.save(out, optimize=True)
        print(f"{name}: {im.width}x{im.height} ({(out.stat().st_size)} byte)")


if __name__ == "__main__":
    main()
