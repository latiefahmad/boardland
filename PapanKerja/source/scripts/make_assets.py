# -*- coding: utf-8 -*-
"""Aset bitmap kecil: hewan piksel (Calico, Kitsune, Bebek) dan wajah suasana hati."""
from pathlib import Path
from PIL import Image, ImageDraw

from pet_sprites import ACTIONS, PETS, sprite

BASE = Path(__file__).resolve().parents[2] / "skin" / "@Resources" / "Images"
CAT = BASE / "Cat"
MOOD = BASE / "Mood"
CAT.mkdir(parents=True, exist_ok=True)
MOOD.mkdir(parents=True, exist_ok=True)

# ---------- hewan piksel ----------
# Sprite 48 x 33 blok, 2 px per blok = 96 x 66 px. Kaki selalu mendarat
# di baris terbawah supaya hewan duduk tepat di atas rak papan.

# Bersihkan sprite lama supaya nama file 4-frame tidak tertinggal.
for old in CAT.glob("*.png"):
    old.unlink()

for pet, _ in PETS:
    for action in ACTIONS:
        for i in range(4):
            for direction, suffix in (("right", "kanan"), ("left", "kiri")):
                sprite(pet, action, i, direction).save(
                    CAT / f"{pet}-{action}-{i + 1}-{suffix}.png"
                )

# ---------- wajah suasana hati ----------
FACES = {
    "gembira": ("#ffd84a", "arc", (26, 46, 74, 76), 18, 162),
    "baik": ("#ffe27a", "arc", (29, 50, 71, 73), 20, 160),
    "biasa": ("#f2e6c8", "line", (32, 64, 68, 64), 0, 0),
    "sedih": ("#bfe3f5", "arc", (31, 55, 69, 77), 200, 342),
    "tertekan": ("#fbb8cc", "wave", (30, 62, 70, 70), 0, 0),
}
SS = 4  # supersampling
SIZE = 100


def hexrgb(h: str):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


for name, (fill, kind, box, a1, a2) in FACES.items():
    W = SIZE * SS
    img = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    ink = (42, 29, 20, 255)
    d.ellipse((6 * SS, 6 * SS, 94 * SS, 94 * SS), fill=hexrgb(fill) + (255,), outline=ink, width=5 * SS)
    for cx in (36, 64):
        r = 5 * SS
        d.ellipse((cx * SS - r, 42 * SS - r, cx * SS + r, 42 * SS + r), fill=ink)
    if kind == "line":
        d.line((32 * SS, 64 * SS, 68 * SS, 64 * SS), fill=ink, width=5 * SS)
    elif kind == "arc":
        d.arc(tuple(v * SS for v in box), start=a1, end=a2, fill=ink, width=5 * SS)
    else:
        # gelombang kecil untuk suasana berat
        pts = []
        for i in range(41):
            x = 30 + i
            y = 66 + (2.2 if (i // 5) % 2 == 0 else -2.2)
            pts.append((x * SS, y * SS))
        d.line(pts, fill=ink, width=5 * SS, joint="curve")
    img = img.resize((SIZE, SIZE), Image.Resampling.LANCZOS)
    img.save(MOOD / f"{name}.png")

print("cat + mood assets written")
