"""Bangun ulang koleksi skin, paket .rmskin, dan situs dari satu perintah.

Urutan:
  1. generator INI masing-masing skin
  2. patch badge/tautan pembaruan dan versi terbaru
  3. paket .rmskin (termasuk panel BoardLand\\Pembaruan)
  4. situs docs/ dan manifest pembaruan

Pemakaian:
    py tools/build_all.py
"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

LANGKAH = [
    ("BluePastel: INI", ["py", str(ROOT / "BluePastel" / "source" / "scripts" / "make_skin.py")]),
    ("Papan Kerja: papan", ["py", str(ROOT / "PapanKerja" / "source" / "scripts" / "make_board_ini.py")]),
    ("Papan Kerja: pengaturan", ["py", str(ROOT / "PapanKerja" / "source" / "scripts" / "make_pengaturan_ini.py")]),
    ("Pojok Kerja: INI", ["py", str(ROOT / "PojokKerja" / "source" / "scripts" / "build_skin.py")]),
    ("BlackBoard: aset", ["py", str(ROOT / "BlackBoard" / "source" / "scripts" / "make_assets.py")]),
    ("BlackBoard: INI", ["py", str(ROOT / "BlackBoard" / "source" / "scripts" / "make_skin.py")]),
    ("BlackBoard: pratinjau", ["py", str(ROOT / "BlackBoard" / "source" / "scripts" / "make_preview.py")]),
    ("GitBoard: aset", ["py", str(ROOT / "GitBoard" / "source" / "scripts" / "make_assets.py")]),
    ("GitBoard: INI", ["py", str(ROOT / "GitBoard" / "source" / "scripts" / "make_skin.py")]),
    ("GitBoard: pratinjau", ["py", str(ROOT / "GitBoard" / "source" / "scripts" / "make_preview.py")]),
    ("PastelBoard: aset", ["py", str(ROOT / "PastelBoard" / "source" / "scripts" / "make_assets.py")]),
    ("PastelBoard: INI", ["py", str(ROOT / "PastelBoard" / "source" / "scripts" / "make_skin.py")]),
    ("PastelBoard: pratinjau", ["py", str(ROOT / "PastelBoard" / "source" / "scripts" / "make_preview.py")]),
    ("CatBoard: aset", ["py", str(ROOT / "CatBoard" / "source" / "scripts" / "make_assets.py")]),
    ("CatBoard: INI", ["py", str(ROOT / "CatBoard" / "source" / "scripts" / "make_skin.py")]),
    ("CatBoard: pratinjau", ["py", str(ROOT / "CatBoard" / "source" / "scripts" / "make_preview.py")]),
    ("ClassicBoard: aset", ["py", str(ROOT / "ClassicBoard" / "source" / "scripts" / "make_assets.py")]),
    ("ClassicBoard: INI", ["py", str(ROOT / "ClassicBoard" / "source" / "scripts" / "make_skin.py")]),
    ("ClassicBoard: pratinjau", ["py", str(ROOT / "ClassicBoard" / "source" / "scripts" / "make_preview.py")]),
    ("Patch pembaruan", ["py", str(ROOT / "tools" / "patch_skins.py")]),
    ("Paket BluePastel", ["py", str(ROOT / "BluePastel" / "source" / "scripts" / "make_rmskin.py")]),
    ("Paket Papan Kerja", ["py", str(ROOT / "PapanKerja" / "source" / "scripts" / "make_rmskin.py")]),
    ("Paket Pojok Kerja", ["py", str(ROOT / "PojokKerja" / "source" / "scripts" / "make_rmskin.py")]),
    ("Paket BlackBoard", ["py", str(ROOT / "BlackBoard" / "source" / "scripts" / "make_rmskin.py")]),
    ("Paket GitBoard", ["py", str(ROOT / "GitBoard" / "source" / "scripts" / "make_rmskin.py")]),
    ("Paket PastelBoard", ["py", str(ROOT / "PastelBoard" / "source" / "scripts" / "make_rmskin.py")]),
    ("Paket CatBoard", ["py", str(ROOT / "CatBoard" / "source" / "scripts" / "make_rmskin.py")]),
    ("Paket ClassicBoard", ["py", str(ROOT / "ClassicBoard" / "source" / "scripts" / "make_rmskin.py")]),
    ("Situs", ["py", str(ROOT / "tools" / "build_site.py")]),
]


def main() -> None:
    for label, command in LANGKAH:
        print(f"\n== {label} ==", flush=True)
        hasil = subprocess.run(command, cwd=ROOT)
        if hasil.returncode != 0:
            raise SystemExit(f"Gagal: {label} (kode {hasil.returncode})")
    print("\nSelesai.")


if __name__ == "__main__":
    main()
