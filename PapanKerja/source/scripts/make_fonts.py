# -*- coding: utf-8 -*-
"""Buat instance statis Fredoka 400/600/700 dari variable font."""
from pathlib import Path
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

src = Path(__file__).resolve().parents[1] / "assets" / "fonts" / "Fredoka-Variable.ttf"
outdir = Path(__file__).resolve().parents[2] / "skin" / "@Resources" / "Fonts"
outdir.mkdir(parents=True, exist_ok=True)

variants = [
    (400, "Fredoka", "Fredoka-Regular"),
    (600, "Fredoka SemiBold", "Fredoka-SemiBold"),
    (700, "Fredoka Bold", "Fredoka-Bold"),
]

for weight, family, psname in variants:
    font = TTFont(src)
    inst = instantiateVariableFont(font, {"wght": weight, "wdth": 100}, inplace=False)

    name = inst["name"]
    # Hapus nama lama yang tidak perlu.
    name.names = [n for n in name.names if n.nameID not in (1, 2, 3, 4, 6, 16, 17, 21, 22)]

    records = [
        (1, family),
        (2, "Regular"),
        (3, f"{family};PapanKerja;2026"),
        (4, family),
        (6, psname),
        (16, family),
        (17, "Regular"),
    ]
    for nid, val in records:
        name.setName(val, nid, 3, 1, 0x409)  # Windows Unicode English (US)
        name.setName(val, nid, 1, 0, 0)      # Mac Roman

    inst["OS/2"].usWeightClass = weight
    inst["OS/2"].usWidthClass = 5
    inst["OS/2"].fsSelection = (inst["OS/2"].fsSelection & ~0x21) | 0x40  # REGULAR
    inst["head"].macStyle = 0

    dest = outdir / f"{psname}.ttf"
    inst.save(dest)
    print("wrote", dest, dest.stat().st_size)
