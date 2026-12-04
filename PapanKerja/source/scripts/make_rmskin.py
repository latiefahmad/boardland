"""Membuat paket .rmskin untuk Papan Kerja.

Format baru .rmskin adalah berkas ZIP biasa yang diakhiri footer 16 byte:
  int64 ukuran ZIP, uint8 flag, char[7] "RMSKIN".

Isi arsip:
  RMSKIN.ini
  RMSKIN.bmp
  Skins/PapanKerja/...
"""

from __future__ import annotations

import hashlib
import json
import shutil
import struct
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "skin"
BANNER = ROOT / "source" / "assets" / "rmskin.bmp"
DIST = ROOT / "release"
NAME = "Papan Kerja"
SHARED = ROOT.parent / "shared" / "pembaruan"
VERSIONS = json.loads((ROOT.parent / "versions.json").read_text(encoding="utf-8"))
VERSION = next(s["version"] for s in VERSIONS["skins"] if s["id"] == "papankerja")
OUT = DIST / f"PapanKerja_{VERSION}.rmskin"

PANEL_FILES = ("Pembaruan.ini", "pembaruan.lua", "UnduhPembaruan.ps1")
PANEL_FONTS = (
    "Fredoka-Regular.ttf",
    "Fredoka-SemiBold.ttf",
    "Fredoka-Bold.ttf",
    "Chewy-Regular.ttf",
    "Lisensi-Font.txt",
)

REQUIRED = [
    SRC / "PapanKerja.ini",
    SRC / "Kucing" / "Kucing.ini",
    SRC / "Pengaturan" / "Pengaturan.ini",
    SRC / "Jurnal" / "Jurnal.ini",
    SRC / "AturFoto" / "AturFoto.ini",
    SRC / "@Resources" / "Images" / "board.png",
    SRC / "@Resources" / "Images" / "kosong.png",
    SRC / "@Resources" / "Images" / "spotify_mask.png",
    SRC / "@Resources" / "Images" / "spotify_logo.png",
    SRC / "@Resources" / "Images" / "langit_pagi.png",
    SRC / "@Resources" / "Images" / "langit_siang.png",
    SRC / "@Resources" / "Images" / "langit_sore.png",
    SRC / "@Resources" / "Images" / "langit_malam.png",
    SRC / "@Resources" / "Images" / "Foto" / "kosong.png",
    SRC / "@Resources" / "Lua" / "board.lua",
    SRC / "@Resources" / "Lua" / "layar.lua",
    SRC / "@Resources" / "Lua" / "kucing.lua",
    SRC / "@Resources" / "Lua" / "papan.lua",
    SRC / "@Resources" / "Lua" / "catatan.lua",
    SRC / "@Resources" / "Lua" / "jurnal.lua",
    SRC / "@Resources" / "Lua" / "pengaturan.lua",
    SRC / "@Resources" / "Lua" / "foto.lua",
    SRC / "@Resources" / "Scripts" / "FotoPolaroid.ps1",
    SRC / "@Resources" / "Scripts" / "KalenderGoogle.ps1",
    SRC / "@Resources" / "Scripts" / "AturTaskbar.ps1",
    SRC / "@Resources" / "Scripts" / "BukaPanduan.ps1",
    SRC / "@Resources" / "Panduan.txt",
    SRC / "@Resources" / "Lisensi.txt",
    SRC / "@Resources" / "Fonts" / "Lisensi-Font.txt",
]

# Semua sprite hewan (3 hewan x 3 pose x 4 frame x 2 arah) wajib ikut paket.
REQUIRED += [
    SRC / "@Resources" / "Images" / "Cat"
    / f"{pet}-{action}-{frame}-{side}.png"
    for pet in ("kucing", "rubah", "bebek")
    for action in ("idle", "walk", "run")
    for frame in range(1, 5)
    for side in ("kanan", "kiri")
]

REQUIRED += [SHARED / name for name in PANEL_FILES]
REQUIRED += [SRC / "@Resources" / "Fonts" / name for name in PANEL_FONTS]


def _is_test_render(path: Path) -> bool:
    rel = path.relative_to(SRC).as_posix()
    return rel.startswith("@Resources/Images/Foto/") and path.name != "kosong.png"


def build_options() -> bytes:
    text = (
        "[rmskin]\n"
        f"Name={NAME}\n"
        "Author=Latief Ahmad\n"
        f"Version={VERSION}\n"
        "LoadType=Skin\n"
        "Load=PapanKerja\\PapanKerja.ini\n"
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
    files = [p for p in files if "__pycache__" not in p.parts and not p.name.startswith(".")]
    # Hasil render uji tidak boleh ikut terbawa; paket hanya membawa kosong.png.
    files = [p for p in files if not _is_test_render(p)]

    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        z.writestr("RMSKIN.ini", build_options())
        z.write(BANNER, "RMSKIN.bmp")
        for p in files:
            rel = p.relative_to(SRC).as_posix()
            z.write(p, "Skins/PapanKerja/" + rel)
        panel_ini = (SHARED / "Pembaruan.ini").read_text(encoding="utf-8")
        panel_ini = panel_ini.replace("\r\n", "\n").replace("\r", "\n")
        z.writestr(
            "Skins/Pegboard/Pembaruan/Pembaruan.ini",
            b"\xff\xfe" + panel_ini.encode("utf-16-le"),
        )
        for name in PANEL_FILES[1:]:
            z.write(SHARED / name, f"Skins/Pegboard/Pembaruan/{name}")
        for name in PANEL_FONTS:
            z.write(
                SRC / "@Resources" / "Fonts" / name,
                f"Skins/Pegboard/@Resources/Fonts/{name}",
            )

    zip_size = tmp.stat().st_size
    with tmp.open("ab") as f:
        f.write(struct.pack("<qB7s", zip_size, 0, b"RMSKIN"))

    if OUT.exists():
        OUT.unlink()
    tmp.replace(OUT)

    total = OUT.stat().st_size
    # Verifikasi footer dan isi arsip.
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
        if not any(n.startswith("Skins/PapanKerja/") for n in names):
            raise SystemExit("Folder skin tidak ada di arsip")
        if "Skins/Pegboard/Pembaruan/Pembaruan.ini" not in names:
            raise SystemExit("Panel pembaruan tidak ada di arsip")
        if "Skins/Pegboard/Pembaruan/pembaruan.lua" not in names:
            raise SystemExit("Lua panel pembaruan tidak ada di arsip")
        if "Skins/Pegboard/@Resources/Fonts/Fredoka-Regular.ttf" not in names:
            raise SystemExit("Font panel pembaruan tidak ada di arsip")

    digest = hashlib.sha256(OUT.read_bytes()).hexdigest()
    (DIST / (OUT.name + ".sha256")).write_text(
        f"{digest}  {OUT.name}\n", encoding="ascii"
    )

    # Salinan dokumentasi di samping paket.
    shutil.copy2(SRC / "@Resources" / "Panduan.txt", DIST / "Panduan.txt")
    readme = DIST / "README.md"
    if not readme.exists():
        print("catatan: README.md belum ada di folder dist")

    print(f"paket   : {OUT}")
    print(f"zip     : {zip_size} byte")
    print(f"total   : {total} byte ({total / 1024 / 1024:.2f} MB)")
    print(f"berkas  : {len(files)} berkas skin + RMSKIN.ini + RMSKIN.bmp")
    print(f"sha256  : {digest}")


if __name__ == "__main__":
    main()
