"""Membuat paket .rmskin untuk Pojok Kerja.

Format baru .rmskin adalah berkas ZIP biasa yang diakhiri footer 16 byte:
  int64 ukuran ZIP, uint8 flag, char[7] "RMSKIN".

Isi arsip:
  RMSKIN.ini
  RMSKIN.bmp
  Skins/PojokKerja/...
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
DOCS = ROOT / "source" / "docs"
DIST = ROOT / "release"
NAME = "Pojok Kerja"
SHARED = ROOT.parent / "shared" / "pembaruan"
VERSIONS = json.loads((ROOT.parent / "versions.json").read_text(encoding="utf-8"))
VERSION = next(s["version"] for s in VERSIONS["skins"] if s["id"] == "pojokkerja")
OUT = DIST / f"PojokKerja_{VERSION}.rmskin"

PANEL_FILES = ("Pembaruan.ini", "pembaruan.lua", "UnduhPembaruan.ps1")
PANEL_FONTS = (
    "Fredoka-Regular.ttf",
    "Fredoka-SemiBold.ttf",
    "Fredoka-Bold.ttf",
    "Chewy-Regular.ttf",
    "Lisensi-Font.txt",
)

REQUIRED = [
    SRC / "PojokKerja.ini",
    SRC / "Pengaturan" / "Pengaturan.ini",
    SRC / "@Resources" / "Variables.inc",
    SRC / "@Resources" / "Fonts" / "Chewy-Regular.ttf",
    SRC / "@Resources" / "Fonts" / "Fredoka-Regular.ttf",
    SRC / "@Resources" / "Fonts" / "Fredoka-SemiBold.ttf",
    SRC / "@Resources" / "Fonts" / "Fredoka-Bold.ttf",
    SRC / "@Resources" / "Fonts" / "VT323-Regular.ttf",
    SRC / "@Resources" / "Lisensi.txt",
    SRC / "@Resources" / "Fonts" / "Lisensi-Font.txt",
    SRC / "@Resources" / "Lua" / "datapojok.lua",
    SRC / "@Resources" / "Lua" / "layar.lua",
    SRC / "@Resources" / "Lua" / "pojok.lua",
    SRC / "@Resources" / "Lua" / "pengaturan_pojok.lua",
    SRC / "@Resources" / "Scripts" / "Pilih.ps1",
    SRC / "@Resources" / "Scripts" / "PilihWaktu.ps1",
    SRC / "@Resources" / "Scripts" / "AturTaskbar.ps1",
    SRC / "@Resources" / "Scripts" / "Ikon.ps1",
    SRC / "@Resources" / "Images" / "Latar" / "pagi.jpg",
    SRC / "@Resources" / "Images" / "Latar" / "siang.jpg",
    SRC / "@Resources" / "Images" / "Latar" / "sore.jpg",
    SRC / "@Resources" / "Images" / "Latar" / "malam.jpg",
    SRC / "@Resources" / "Images" / "Latar" / "lampu.png",
    SRC / "@Resources" / "Images" / "Akuarium" / "akuarium.png",
    SRC / "@Resources" / "Images" / "Akuarium" / "akuarium_cahaya.png",
    SRC / "@Resources" / "Images" / "Akuarium" / "gelembung.png",
    SRC / "@Resources" / "Images" / "Akuarium" / "pelet.png",
    SRC / "@Resources" / "Images" / "Ikon" / "ikon_gear.png",
]

REQUIRED += [
    SRC / "@Resources" / "Images" / "Akuarium" / f"ikan_{nama}_{arah}.png"
    for nama in ("coral", "kuning", "biru", "lavender")
    for arah in ("kanan", "kiri")
]

REQUIRED += [SHARED / name for name in PANEL_FILES]
REQUIRED += [SRC / "@Resources" / "Fonts" / name for name in PANEL_FONTS]

DOC_FILES = ("README.md", "Panduan.txt", "CARA-INSTALL.txt")


def build_options() -> bytes:
    text = (
        "[rmskin]\n"
        f"Name={NAME}\n"
        "Author=Latief Ahmad\n"
        f"Version={VERSION}\n"
        "LoadType=Skin\n"
        "Load=PojokKerja\\PojokKerja.ini\n"
        "MinimumRainmeter=4.5.28\n"
    )
    return b"\xff\xfe" + text.encode("utf-16-le")


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    missing = [str(p) for p in REQUIRED if not p.is_file()]
    if missing:
        raise SystemExit("Berkas wajib tidak ditemukan:\n" + "\n".join(missing))
    for name in DOC_FILES:
        path = DOCS / name
        if not path.is_file():
            raise SystemExit(f"Dokumen tidak ditemukan: {path}")
    if not BANNER.is_file():
        raise SystemExit(f"Banner tidak ditemukan: {BANNER}")

    DIST.mkdir(parents=True, exist_ok=True)
    # Folder ini khusus paket Pojok Kerja; bersihkan sisa paket lama.
    for old in DIST.iterdir():
        if old.is_file():
            old.unlink()

    tmp = DIST / f".{OUT.name}.tmp"
    if tmp.exists():
        tmp.unlink()

    files = sorted(p for p in SRC.rglob("*") if p.is_file())
    files = [
        p for p in files
        if "__pycache__" not in p.parts
        and not p.name.startswith(".")
        and p.suffix.lower() != ".pyc"
    ]

    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        z.writestr("RMSKIN.ini", build_options())
        z.write(BANNER, "RMSKIN.bmp")
        for p in files:
            rel = p.relative_to(SRC).as_posix()
            z.write(p, "Skins/PojokKerja/" + rel)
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
    with OUT.open("rb") as f:
        f.seek(-16, 2)
        size, flags, key = struct.unpack("<qB7s", f.read(16))
    if size != zip_size or flags != 0 or key.rstrip(b"\0") != b"RMSKIN":
        raise SystemExit("Footer .rmskin tidak valid")
    if total != zip_size + 16:
        raise SystemExit("Ukuran berkas tidak cocok dengan footer")

    with zipfile.ZipFile(OUT) as z:
        names = z.namelist()
        if "RMSKIN.ini" not in names or "RMSKIN.bmp" not in names:
            raise SystemExit("RMSKIN.ini atau RMSKIN.bmp tidak ada di akar arsip")
        if "Skins/PojokKerja/PojokKerja.ini" not in names:
            raise SystemExit("INI utama tidak ada di arsip")
        if "Skins/PojokKerja/@Resources/Lua/pojok.lua" not in names:
            raise SystemExit("Lua pojok.lua tidak ada di arsip")
        if any("PojokKerja.data.lua" in n for n in names):
            raise SystemExit("Berkas data pengguna tidak boleh ikut paket")
        expected = {"RMSKIN.ini", "RMSKIN.bmp"}
        expected |= {"Skins/PojokKerja/" + p.relative_to(SRC).as_posix() for p in files}
        expected |= {f"Skins/Pegboard/Pembaruan/{n}" for n in PANEL_FILES}
        expected |= {f"Skins/Pegboard/@Resources/Fonts/{n}" for n in PANEL_FONTS}
        if set(names) != expected:
            extra = sorted(set(names) - expected)
            kurang = sorted(expected - set(names))
            raise SystemExit(f"Isi arsip tidak cocok. Extra={extra} Kurang={kurang}")

        # Paritas isi: setiap berkas skin harus sama persis dengan sumbernya.
        for p in files:
            rel = p.relative_to(SRC).as_posix()
            if z.read("Skins/PojokKerja/" + rel) != p.read_bytes():
                raise SystemExit(f"Paritas gagal: {rel}")
        for name in PANEL_FILES[1:]:
            if z.read(f"Skins/Pegboard/Pembaruan/{name}") != (SHARED / name).read_bytes():
                raise SystemExit(f"Paritas panel gagal: {name}")
        for name in PANEL_FONTS:
            if z.read(f"Skins/Pegboard/@Resources/Fonts/{name}") != (SRC / "@Resources" / "Fonts" / name).read_bytes():
                raise SystemExit(f"Paritas font panel gagal: {name}")

        opts = z.read("RMSKIN.ini")
        if not opts.startswith(b"\xff\xfe"):
            raise SystemExit("RMSKIN.ini bukan UTF-16LE dengan BOM")
        text = opts[2:].decode("utf-16-le")
        if "Load=PojokKerja\\PojokKerja.ini" not in text:
            raise SystemExit("Load di RMSKIN.ini tidak sesuai")
        if "MinimumRainmeter=4.5.28" not in text:
            raise SystemExit("MinimumRainmeter di RMSKIN.ini tidak sesuai")

    digest = sha256(OUT)
    (DIST / (OUT.name + ".sha256")).write_text(
        f"{digest}  {OUT.name}\n", encoding="ascii"
    )

    for name in DOC_FILES:
        shutil.copy2(DOCS / name, DIST / name)

    print(f"paket   : {OUT}")
    print(f"zip     : {zip_size} byte")
    print(f"total   : {total} byte ({total / 1024 / 1024:.2f} MB)")
    print(f"berkas  : {len(files)} berkas skin + RMSKIN.ini + RMSKIN.bmp")
    print(f"sha256  : {digest}")


if __name__ == "__main__":
    main()
