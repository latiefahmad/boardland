"""Render pratinjau Pastel Board untuk situs.

Sumbernya tangkapan layar papan 1920x1050 yang sudah diperiksa. Kanvas
pratinjau situs tetap 16:9 (1920x1080), jadi 30 px terakhir diisi lanjutan
latar wallpaper: warna dasar yang sama dan satu baris titik grid. Dengan
begitu panel tetap utuh dan pratinjau tidak memuat taskbar.

Jalankan dari akar repo:
    py PastelBoard/source/scripts/make_preview.py
"""

from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "source" / "assets" / "preview-raw.png"
WALLPAPER = ROOT / "skin" / "@Resources" / "Images" / "wallpaper.png"
SITE_IMG = ROOT.parent / "docs" / "assets" / "img"
ASSETS = ROOT / "source" / "assets"

CANVAS_H = 1080
TASKBAR = 30
DOT = (206, 176, 168)


def extend_board(shot: Image.Image, wallpaper: Image.Image) -> Image.Image:
    """Kembalikan pratinjau 16:9 tanpa taskbar."""
    if shot.size == (wallpaper.width, CANVAS_H):
        # Tangkapan desktop lama: ganti strip taskbar dengan wallpaper.
        full = wallpaper.copy()
        full.paste(shot.crop((0, 0, shot.width, CANVAS_H - TASKBAR)), (0, 0))
        return full

    if shot.size == wallpaper.size:
        # Papan baru setinggi area kerja (1050). Lanjutkan latar 30 px.
        bg = wallpaper.getpixel((0, wallpaper.height - 1))
        full = Image.new("RGB", (shot.width, CANVAS_H), bg)
        full.paste(shot, (0, 0))
        draw = ImageDraw.Draw(full)
        for y in range(14, CANVAS_H, 26):
            if y < shot.height:
                continue
            for x in range(14, shot.width, 26):
                draw.ellipse((x - 1, y - 1, x + 1, y + 1), fill=DOT)
        return full

    raise SystemExit(
        f"Ukuran tidak cocok: tangkapan {shot.size}, wallpaper {wallpaper.size}"
    )


def main() -> None:
    if not RAW.is_file():
        raise SystemExit(f"Tangkapan layar tidak ditemukan: {RAW}")
    shot = Image.open(RAW).convert("RGB")
    wallpaper = Image.open(WALLPAPER).convert("RGB")
    full = extend_board(shot, wallpaper)

    full.save(ASSETS / "preview.jpg", quality=93, subsampling=1)

    SITE_IMG.mkdir(parents=True, exist_ok=True)
    for name, width in (("pastelboard", 1600), ("pastelboard-800", 800)):
        height = round(full.height * width / full.width)
        out = full.resize((width, height), Image.LANCZOS)
        out.save(SITE_IMG / f"{name}.webp", quality=88, method=6)
        print(f"{name}.webp", out.size, (SITE_IMG / f"{name}.webp").stat().st_size)

    print("preview.jpg", full.size)


if __name__ == "__main__":
    main()
