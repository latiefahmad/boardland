"""Membersihkan area tombol Focus FM pada wallpaper BluePastel.

Tombol bawaan wallpaper diganti tombol Rainmeter agar tidak ada
bayangan ganda saat mode fokus berganti. Area dibersihkan dengan
interpolasi horizontal dari tepi panel yang masih bersih.

Jalankan sekali setelah wallpaper sumber berubah:
    py D:\\Pegboard\\BluePastel\\source\\scripts\\patch_wallpaper.py
"""

from __future__ import annotations

import math
import shutil
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "source" / "assets" / "wallpaper.png"
SKIN = ROOT / "skin" / "@Resources" / "Images" / "wallpaper.png"


def lerp(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def fill_h(px, x0, x1, y0, y1, left, right):
    """Isi kotak dengan gradien horizontal dari dua kolom bersih."""
    for y in range(y0, y1 + 1):
        c0 = px[left, y]
        c1 = px[right, y]
        for x in range(x0, x1 + 1):
            t = (x - x0) / max(1, x1 - x0)
            px[x, y] = lerp(c0, c1, t)


def clean_play_glyph(px):
    """Hapus segitiga putih bawaan di dalam lingkaran play.

    Ikon play/pause digambar oleh Rainmeter supaya bisa berganti saat
    timer berjalan. Bagian dalam lingkaran diratakan per baris dari
    warna bersih di kiri dan kanannya, lalu diblend ke tepi agar tidak
    ada sisa segitiga atau garis samar.
    """
    cx, cy = 1657.5, 678.0
    for y in range(650, 707):
        sampel = []
        for x in range(1628, 1688):
            if math.hypot(x - cx, y - cy) > 25:
                continue
            if 1644 <= x <= 1678:
                continue
            sampel.append(px[x, y])
        if not sampel:
            continue
        avg = tuple(sum(c[i] for c in sampel) // len(sampel) for i in range(3))
        for x in range(1628, 1688):
            d = math.hypot(x - cx, y - cy)
            if d > 24:
                continue
            t = 1.0 if d <= 20 else (24 - d) / 4.0
            asli = px[x, y]
            px[x, y] = tuple(
                int(round(asli[i] * (1 - t) + avg[i] * t)) for i in range(3))


def clean_session_dots(px):
    """Hapus deretan titik sesi bawaan di bawah tombol play.

    Titik-titik ini sudah diganti label "sesi hari ini" di Rainmeter.
    Sisanya diisi gradien vertikal dari baris bersih di atas dan bawah
    agar latar kartu tetap mulus.
    """
    x0, x1 = 1592, 1726
    y0, y1 = 710, 729
    for x in range(x0, x1 + 1):
        atas = px[x, y0]
        bawah = px[x, y1]
        for y in range(y0 + 1, y1):
            t = (y - y0) / (y1 - y0)
            px[x, y] = lerp(atas, bawah, t)


def main() -> None:
    im = Image.open(SRC).convert("RGB")
    px = im.load()

    # Tiga tombol mode di baris atas, termasuk bayangannya.
    fill_h(px, 1478, 1832, 590, 645, 1482, 1835)
    # Tombol "ulang" dan "lewat" di baris bawah; lingkaran play dibiarkan.
    fill_h(px, 1512, 1618, 645, 700, 1515, 1618)
    fill_h(px, 1700, 1808, 645, 700, 1700, 1810)
    # Segitiga bawaan di tengah lingkaran play dibersihkan.
    clean_play_glyph(px)
    # Deretan titik sesi bawaan di bawah tombol play dibersihkan.
    clean_session_dots(px)

    im.save(SRC)
    SKIN.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(SRC, SKIN)
    print("patched", SRC)
    print("copied ", SKIN)


if __name__ == "__main__":
    main()
