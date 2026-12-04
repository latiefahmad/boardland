"""Membuat ikon Spotify kecil untuk tombol BUKA SPOTIFY."""

from pathlib import Path

from PIL import Image, ImageDraw

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "skin" / "@Resources" / "Images" / "spotify_logo.png"

SIZE = 18
SS = 8


def main() -> None:
    big = Image.new("RGBA", (SIZE * SS, SIZE * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(big)
    cx, cy = SIZE * SS / 2, SIZE * SS * 0.98
    # Tiga garis lengkung khas Spotify, makin ke bawah makin pendek.
    for radius, width in ((0.80, 0.115), (0.63, 0.105), (0.46, 0.095)):
        r = radius * SIZE * SS
        d.arc(
            (cx - r, cy - r, cx + r, cy + r),
            218,
            322,
            fill=(0, 0, 0, 255),
            width=max(1, int(width * SIZE * SS)),
        )
    logo = big.resize((SIZE, SIZE), Image.LANCZOS)
    logo.save(OUT)
    print("logo:", OUT)


if __name__ == "__main__":
    main()
