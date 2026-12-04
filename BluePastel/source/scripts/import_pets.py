"""Mengimpor sprite hewan baru dari PixelPets ke BluePastel.

Sumber: PixelPets_All_Animals.zip. Hanya capybara, ayam, hamster, dan
domba yang diimpor; kucing, rubah, dan bebek memakai sprite BluePastel
yang sudah ada. Nama berkas diubah ke pola:
    <hewan>-<pose>-<frame>-<arah>.png

Jalankan:
    py D:\\Pegboard\\BluePastel\\source\\scripts\\import_pets.py
"""

from __future__ import annotations

import io
import zipfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
ZIP = ROOT / "source" / "assets" / "PixelPets_All_Animals.zip"
DEST = ROOT / "skin" / "@Resources" / "Images" / "Cat"

# Hanya hewan baru. Kucing, rubah, dan bebek sudah punya sprite sendiri
# dan tidak ditimpa saat impor ulang.
PETS = {
    "capybara": "capybara",
    "chick": "ayam",
    "hamster": "hamster",
    "sheep": "domba",
}

STATES = ("idle", "walk", "run")
SIDES = {"left": "kiri", "right": "kanan"}

# Sprite capybara dari paket sumber menghadap ke arah yang berlawanan
# dengan nama berkasnya. Tukar sisi saat impor agar animasi berjalan
# searah dengan badannya.
SIDE_SWAP = {"capybara"}


def main() -> None:
    if not ZIP.is_file():
        raise SystemExit(f"ZIP tidak ditemukan: {ZIP}")
    DEST.mkdir(parents=True, exist_ok=True)
    count = 0
    with zipfile.ZipFile(ZIP) as z:
        for src, dst in PETS.items():
            frames = {}
            for state in STATES:
                for side, arah in SIDES.items():
                    target = arah
                    if src in SIDE_SWAP:
                        target = "kiri" if arah == "kanan" else "kanan"
                    for frame in range(4):
                        name = (
                            f"PixelPets/@Resources/Images/Cat/"
                            f"{src}_{state}_{side}_{frame}.png"
                        )
                        im = Image.open(io.BytesIO(z.read(name))).convert("RGBA")
                        if im.size != (96, 66):
                            raise SystemExit(f"Ukuran tak terduga: {name} {im.size}")
                        frames[(state, side, frame)] = (im, target)

            # Sejajarkan kaki terendah dengan dasar kanvas 96x66 agar
            # hewan baru berdiri tepat di atas rak, seperti hewan lama.
            bottoms = [
                im.getchannel("A").getbbox()[3]
                for im, _ in frames.values()
                if im.getchannel("A").getbbox()
            ]
            shift = max(0, 66 - max(bottoms))
            for (state, side, frame), (im, arah) in frames.items():
                if shift:
                    canvas = Image.new("RGBA", (96, 66), (0, 0, 0, 0))
                    canvas.alpha_composite(im, (0, shift))
                    im = canvas
                out = DEST / f"{dst}-{state}-{frame + 1}-{arah}.png"
                im.save(out)
                count += 1
    print(f"diimpor {count} sprite untuk {len(PETS)} hewan baru ke {DEST}")


if __name__ == "__main__":
    main()
