# -*- coding: utf-8 -*-
"""Sprite hewan 48x33 (2 px per blok = 96x66) untuk Papan Kerja.

Sumber gambar: tiga modul lampiran pengguna, yaitu calico (pet_cat.py),
kitsune (pet_kitsune.py), dan bebek (pet_duck.py). Setiap hewan punya
pose idle, walk, dan run; masing-masing empat frame dan dua arah.

Semua frame digeser bersama-sama supaya kaki terendah menyentuh baris
terakhir kanvas. Dengan begitu hewan duduk tepat di atas rak papan tanpa
kehilangan gerakan naik-turun badan saat animasi.
"""
from PIL import Image

import pet_cat
import pet_duck
import pet_kitsune

GRID = (48, 33)
SCALE = 2
ACTIONS = ("idle", "walk", "run")
DIRECTIONS = ("right", "left")

PETS = [
    ("kucing", pet_cat.draw_cat),
    ("rubah", pet_kitsune.draw_kitsune),
    ("bebek", pet_duck.draw_duck),
]

_CACHE = {}


def _build(draw):
    """Render 24 frame logis, ratakan baseline, lalu perbesar 2x."""
    raw = {}
    bottom = 0
    for action in ACTIONS:
        for direction in DIRECTIONS:
            for frame in range(4):
                im = draw(frame, action, direction, scale=1).convert("RGBA")
                raw[(action, direction, frame)] = im
                bottom = max(bottom, im.getbbox()[3])

    shift = GRID[1] - bottom
    out = {}
    for key, im in raw.items():
        canvas = Image.new("RGBA", GRID, (0, 0, 0, 0))
        canvas.alpha_composite(im, (0, shift))
        out[key] = canvas.resize(
            (GRID[0] * SCALE, GRID[1] * SCALE),
            Image.Resampling.NEAREST,
        )
    return out


def sprite(pet, action="walk", frame=0, direction="right"):
    """Kembalikan sprite 96x66 untuk hewan, pose, frame 0..3, dan arah."""
    if action not in ACTIONS:
        raise ValueError("Unknown action: " + str(action))
    if direction not in DIRECTIONS:
        raise ValueError("Invalid direction: " + str(direction))
    if pet not in _CACHE:
        for name, draw in PETS:
            if name == pet:
                _CACHE[pet] = _build(draw)
                break
        else:
            raise KeyError(pet)
    return _CACHE[pet][(action, direction, frame % 4)]
