"""Membuat paket .rmskin untuk Classic Board.

Format .rmskin adalah berkas ZIP biasa yang diakhiri footer 16 byte:
  int64 ukuran ZIP, uint8 flag, char[7] "RMSKIN".

Isi arsip:
  RMSKIN.ini
  RMSKIN.bmp
  Skins/ClassicBoard/...
  Skins/BoardLand/Pembaruan/...  (panel pembaruan bersama)
  Skins/BoardLand/@Resources/Fonts/...

Panel pembaruan diambil dari shared/pembaruan lalu diubah namanya
menjadi BoardLand saat dibungkus.

Versi dibaca dari VERSION_TEXT di make_skin.py supaya label papan dan
nama paket tidak pernah berbeda.

Jalankan dari akar repo:
    py ClassicBoard/source/scripts/make_rmskin.py
"""

from __future__ import annotations

import hashlib
import re
import shutil
import struct
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "skin"
BANNER = ROOT / "source" / "assets" / "rmskin.bmp"
DIST = ROOT / "release"
NAME = "Classic Board"
SHARED = ROOT.parent / "shared" / "pembaruan"

_skin_script = (ROOT / "source" / "scripts" / "make_skin.py").read_text(
    encoding="utf-8"
)
_match = re.search(r'^VERSION_TEXT\s*=\s*"([^"]+)"', _skin_script, re.M)
if not _match:
    raise SystemExit("VERSION_TEXT tidak ditemukan di make_skin.py")
VERSION = _match.group(1)
OUT = DIST / f"ClassicBoard_{VERSION}.rmskin"

PANEL_FILES = ("Pembaruan.ini", "pembaruan.lua", "UnduhPembaruan.ps1")
PANEL_FONTS = (
    "Fredoka-Regular.ttf",
    "Fredoka-SemiBold.ttf",
    "Fredoka-Bold.ttf",
    "Chewy-Regular.ttf",
    "Lisensi-Font.txt",
)
PANEL_FONT_SRC = SRC / "@Resources" / "Fonts"

REQUIRED = [
    SRC / "ClassicBoard.ini",
    SRC / "@Resources" / "Images" / "wallpaper.png",
    SRC / "@Resources" / "Lua" / "classicboard.lua",
    SRC / "@Resources" / "Lua" / "layar.lua",
    SRC / "@Resources" / "Lua" / "pembaruan_badge.lua",
    SRC / "@Resources" / "Scripts" / "AmbilCuaca.ps1",
    SRC / "@Resources" / "Scripts" / "AmbilKalender.ps1",
    SRC / "@Resources" / "Panduan.txt",
    SRC / "@Resources" / "Lisensi.txt",
    SRC / "@Resources" / "Fonts" / "Lisensi-Font.txt",
]

REQUIRED += [SHARED / name for name in PANEL_FILES]
REQUIRED += [PANEL_FONT_SRC / name for name in PANEL_FONTS]

PANEL_ROOT = "Skins/BoardLand"
FORBIDDEN = (".bak", ".tmp", ".log", ".data", "debug", "preview-raw")


def panel_bytes(name: str) -> bytes:
    """Baca panel bersama dan ganti identitas lama menjadi BoardLand."""
    text = (SHARED / name).read_text(encoding="utf-8")
    text = text.replace("Pegboard", "BoardLand").replace("pegboard", "boardland")
    if name.lower().endswith(".ini"):
        text = text.replace("\r\n", "\n").replace("\r", "\n")
        return b"\xff\xfe" + text.encode("utf-16-le")
    return text.encode("utf-8")


def build_options() -> bytes:
    text = (
        "[rmskin]\n"
        f"Name={NAME}\n"
        "Author=Latief Ahmad\n"
        f"Version={VERSION}\n"
        "LoadType=Skin\n"
        "Load=ClassicBoard\\ClassicBoard.ini\n"
        "MinimumRainmeter=4.5.28\n"
    )
    return text.encode("utf-16")


def main() -> None:
    missing = [str(p) for p in REQUIRED if not p.is_file()]
    if missing:
        raise SystemExit("Berkas wajib tidak ditemukan:\n" + "\n".join(missing))
    if not BANNER.is_file():
        raise SystemExit(f"Banner tidak ditemukan: {BANNER}")

    DIST.mkdir(parents=True, exist_ok=True)
    tmp = DIST / f".{OUT.name}.tmp"
    if tmp.exists():
        tmp.unlink()

    files = sorted(p for p in SRC.rglob("*") if p.is_file())
    files = [
        p
        for p in files
        if "__pycache__" not in p.parts
        and not p.name.startswith(".")
        and not any(bad in p.name.lower() for bad in FORBIDDEN)
    ]
    if not files:
        raise SystemExit("Tidak ada berkas skin untuk dibungkus")

    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        z.writestr("RMSKIN.ini", build_options())
        z.write(BANNER, "RMSKIN.bmp")
        for p in files:
            rel = p.relative_to(SRC).as_posix()
            z.write(p, "Skins/ClassicBoard/" + rel)
        for name in PANEL_FILES:
            z.writestr(f"{PANEL_ROOT}/Pembaruan/{name}", panel_bytes(name))
        for name in PANEL_FONTS:
            z.write(
                PANEL_FONT_SRC / name,
                f"{PANEL_ROOT}/@Resources/Fonts/{name}",
            )

    zip_size = tmp.stat().st_size
    with tmp.open("ab") as f:
        f.write(struct.pack("<qB7s", zip_size, 0, b"RMSKIN"))

    if OUT.exists():
        OUT.unlink()
    tmp.replace(OUT)

    total = OUT.stat().st_size
    with OUT.open("rb") as f:
        f.seek(-16, 2)
        size, flags, key = struct.unpack("<qB7s", f.read(16))
    if size != zip_size or flags != 0 or key.rstrip(b"\0") != b"RMSKIN":
        raise SystemExit("Footer .rmskin tidak valid")
    if total != zip_size + 16:
        raise SystemExit("Ukuran berkas tidak cocok dengan footer")

    with zipfile.ZipFile(OUT) as z:
        names = z.namelist()
        if "RMSKIN.ini" not in names:
            raise SystemExit("RMSKIN.ini tidak ada di akar arsip")
        if "Skins/ClassicBoard/ClassicBoard.ini" not in names:
            raise SystemExit("Skin ClassicBoard.ini tidak ada di arsip")
        if f"{PANEL_ROOT}/Pembaruan/Pembaruan.ini" not in names:
            raise SystemExit("Panel pembaruan tidak ada di arsip")
        if f"{PANEL_ROOT}/Pembaruan/UnduhPembaruan.ps1" not in names:
            raise SystemExit("Pengunduh pembaruan tidak ada di arsip")
        if f"{PANEL_ROOT}/@Resources/Fonts/Fredoka-Regular.ttf" not in names:
            raise SystemExit("Font panel pembaruan tidak ada di arsip")
        if f"{PANEL_ROOT}/@Resources/Fonts/Chewy-Regular.ttf" not in names:
            raise SystemExit("Font judul panel tidak ada di arsip")
        bad = [n for n in names if any(x in n.lower() for x in FORBIDDEN)]
        if bad:
            raise SystemExit("Berkas terlarang ikut terbungkus:\n" + "\n".join(bad))

    digest = hashlib.sha256(OUT.read_bytes()).hexdigest()
    (DIST / (OUT.name + ".sha256")).write_text(
        f"{digest}  {OUT.name}\n", encoding="ascii"
    )

    shutil.copy2(SRC / "@Resources" / "Panduan.txt", DIST / "Panduan.txt")

    print(f"paket   : {OUT}")
    print(f"versi   : {VERSION}")
    print(f"zip     : {zip_size} byte")
    print(f"total   : {total} byte ({total / 1024 / 1024:.2f} MB)")
    print(f"berkas  : {len(files)} berkas skin + RMSKIN.ini + RMSKIN.bmp")
    print(f"sha256  : {digest}")


if __name__ == "__main__":
    main()
