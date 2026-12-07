"""Render pratinjau Cat Board untuk situs.

Sumbernya tangkapan layar papan 1920x1050. Kanvas pratinjau situs tetap
16:9 (1920x1080). Tiga baris terbawah tangkapan berisi garis tepi gelap
wallpaper, jadi dibuang, lalu 33 px sisanya diisi warna permukaan meja
yang diambil dari atas garis tepi itu. Dengan begitu panel tetap utuh,
tanpa taskbar, dan tanpa garis gelap di kaki pratinjau.

Jalankan dari akar repo:
    py CatBoard/source/scripts/make_preview.py
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "source" / "assets" / "preview-raw.png"
WALLPAPER = ROOT / "skin" / "@Resources" / "Images" / "wallpaper.png"
SITE_IMG = ROOT.parent / "docs" / "assets" / "img"
ASSETS = ROOT / "source" / "assets"

CANVAS_H = 1080
# Baris paling bawah wallpaper adalah garis tepi cokelat tua, bukan meja.
EDGE_ROWS = 3


def extend_board(shot: Image.Image, wallpaper: Image.Image) -> Image.Image:
    """Kembalikan pratinjau 16:9 dengan serat meja yang menyambung."""
    if shot.size == (wallpaper.width, CANVAS_H):
        return shot

    if shot.size != wallpaper.size:
        raise SystemExit(
            f"Ukuran tidak cocok: tangkapan {shot.size}, "
            f"wallpaper {wallpaper.size}"
        )

    board_h = shot.height - EDGE_ROWS
    board = shot.crop((0, 0, shot.width, board_h))
    # Ambil warna meja beberapa baris di atas sambungan, lalu lanjutkan
    # sebagai bidang datar. Mencerminkan tekstur akan ikut menggandakan
    # teks kredit di kaki papan.
    desk = board.getpixel((board.width // 2, board_h - 6))

    full = Image.new("RGB", (shot.width, CANVAS_H), desk)
    full.paste(board, (0, 0))
    return full


def main() -> None:
    if not RAW.is_file():
        raise SystemExit(f"Tangkapan layar tidak ditemukan: {RAW}")
    shot = Image.open(RAW).convert("RGB")
    wallpaper = Image.open(WALLPAPER).convert("RGB")
    full = extend_board(shot, wallpaper)

    ASSETS.mkdir(parents=True, exist_ok=True)
    full.save(ASSETS / "preview.jpg", quality=93, subsampling=1)

    SITE_IMG.mkdir(parents=True, exist_ok=True)
    for name, width in (("catboard", 1600), ("catboard-800", 800)):
        height = round(full.height * width / full.width)
        out = full.resize((width, height), Image.LANCZOS)
        out.save(SITE_IMG / f"{name}.webp", quality=88, method=6)
        print(
            f"{name}.webp",
            out.size,
            (SITE_IMG / f"{name}.webp").stat().st_size,
        )

    print("preview.jpg", full.size)


if __name__ == "__main__":
    main()
