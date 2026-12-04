"""Pasang badge dan tautan pembaruan ke semua skin BoardLand.

Skrip ini dijalankan setelah generator INI dan sebelum pembuatan
.rmskin. Semua INI tetap UTF-16LE; blok yang ditulis memakai penanda
agar aman dijalankan berulang kali.

Pemakaian:
    py tools/patch_skins.py
"""

from __future__ import annotations

import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SHARED = ROOT / "shared" / "pembaruan"
VERSIONS = json.loads((ROOT / "versions.json").read_text(encoding="utf-8"))
SITE = VERSIONS["site"]

VAR_START = "; ---- VARIABEL PEMBARUAN ----"
VAR_END = "; ---- AKHIR VARIABEL PEMBARUAN ----"
BADGE_START = "; ---- PEGBOARD PEMBARUAN (otomatis) ----"
BADGE_END = "; ---- AKHIR PEGBOARD PEMBARUAN ----"
LINK_START = "; ---- PEGBOARD TAUTAN PEMBARUAN (otomatis) ----"
LINK_END = "; ---- AKHIR PEGBOARD TAUTAN PEMBARUAN ----"

SKINS = {
    "bluepastel": {
        "name": "BluePastel",
        "dir": "BluePastel",
        "main": "BluePastel.ini",
        "settings": "Pengaturan/Pengaturan.ini",
        "accent": "124,92,224",
        "update_rate": 7200,
        "script_divider": 5,
        "badge": {
            "x": 60, "y": 995, "w": 300, "h": 38, "r": 19,
            "fill": "255,253,250,242", "stroke": "196,178,240,255",
            "stroke_w": 2, "shadow": "",
            "dot_x": 76, "dot_y": 1007, "dot_color": "124,92,224,255",
            "text_x": 100, "text_y": 1014,
            "font": "Fredoka SemiBold", "size": 10.2,
            "color": "58,42,92,255",
        },
        "link_meter": "MeterSubtitle",
        "link_text": "BluePastel {version}  |  periksa pembaruan",
        "link_hit": (34, 56, 330, 26),
    },
    "papankerja": {
        "name": "Papan Kerja",
        "dir": "PapanKerja",
        "main": "PapanKerja.ini",
        "settings": "Pengaturan/Pengaturan.ini",
        "accent": "224,67,58",
        "update_rate": 7200,
        "script_divider": 5,
        "badge": {
            "x": 54, "y": 985, "w": 310, "h": 42, "r": 10,
            "fill": "255,250,240,255", "stroke": "42,29,20,255",
            "stroke_w": 3, "shadow": "42,29,20,70",
            "dot_x": 72, "dot_y": 999, "dot_color": "224,67,58,255",
            "text_x": 96, "text_y": 1006,
            "font": "Fredoka Bold", "size": 11.0,
            "color": "42,29,20,255",
        },
        "link_meter": "MeterSub",
        "link_text": "Papan Kerja  |  v{version}  |  periksa pembaruan",
        "link_hit": (32, 70, 420, 32),
    },
    "pojokkerja": {
        "name": "Pojok Kerja",
        "dir": "PojokKerja",
        "main": "PojokKerja.ini",
        "settings": "Pengaturan/Pengaturan.ini",
        "accent": "217,107,95",
        "update_rate": 72000,
        "script_divider": 50,
        "badge": {
            "x": 608, "y": 840, "w": 384, "h": 42, "r": 12,
            "fill": "255,250,240,245", "stroke": "229,205,180,255",
            "stroke_w": 2.5, "shadow": "42,29,20,35",
            "dot_x": 626, "dot_y": 854, "dot_color": "217,107,95,255",
            "text_x": 650, "text_y": 861,
            "font": "Fredoka SemiBold", "size": 10.4,
            "color": "42,29,20,255",
        },
        "link_meter": "MeterVersi",
        "link_text": "Pojok Kerja {version}  |  periksa pembaruan",
        "link_hit": (280, 660, 250, 30),
    },
}


def baca_ini(path: Path) -> str:
    return path.read_text(encoding="utf-16")


def tulis_ini(path: Path, text: str) -> None:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    path.write_bytes(b"\xff\xfe" + text.encode("utf-16-le"))


def hapus_blok(text: str, start: str, end: str) -> str:
    pattern = re.compile(
        r"(?ms)^" + re.escape(start) + r"\n.*?^" + re.escape(end) + r"\n?"
    )
    return pattern.sub("", text)


def section_span(text: str, section: str) -> tuple[int, int]:
    match = re.search(r"(?m)^\[" + re.escape(section) + r"\][ \t]*\n", text)
    if not match:
        raise SystemExit(f"Seksi [{section}] tidak ditemukan")
    start = match.end()
    berikut = re.search(r"(?m)^\[", text[start:])
    end = start + berikut.start() if berikut else len(text)
    return start, end


def set_variables(text: str, values: dict[str, str]) -> str:
    text = hapus_blok(text, VAR_START, VAR_END)
    match = re.search(r"(?m)^\[Variables\][ \t]*\n", text)
    if not match:
        raise SystemExit("Seksi [Variables] tidak ditemukan")
    baris = [VAR_START]
    for key, value in values.items():
        baris.append(f"{key}={value}")
    baris.append(VAR_END)
    blok = "\n".join(baris) + "\n"
    return text[:match.end()] + blok + text[match.end():]


def patch_metadata(text: str, version: str) -> str:
    match = re.search(
        r"(?ms)^\[Metadata\][ \t]*\n(.*?)(?=^\[|\Z)", text
    )
    if not match:
        raise SystemExit("Seksi [Metadata] tidak ditemukan")
    body = re.sub(r"(?m)^Version=.*$", f"Version={version}", match.group(1), count=1)
    if not re.search(r"(?m)^License=", body):
        body = re.sub(
            r"(?m)^(Author=.*)$",
            r"\1\nLicense=CC BY-NC 4.0",
            body,
            count=1,
        )
    return text[:match.start(1)] + body + text[match.end(1):]


def set_section_key(text: str, section: str, key: str, value: str) -> str:
    start, end = section_span(text, section)
    body = text[start:end]
    body = re.sub(r"(?m)^" + re.escape(key) + r"=.*\n?", "", body)
    body = body.rstrip("\n") + f"\n{key}={value}\n"
    if not body.endswith("\n\n"):
        body += "\n"
    return text[:start] + body + text[end:]


def badge_block(skin: dict, version: str, site: dict) -> str:
    b = skin["badge"]
    shadow = ""
    if b["shadow"]:
        shadow = f"""[MeterPembaruanBayang]
Meter=Shape
Shape=Rectangle 0,0,{b['w']},{b['h']},{b['r']} | Fill Color {b['shadow']} | StrokeWidth 0
X={b['x'] + 4}
Y={b['y'] + 4}
AntiAlias=1
Group=PembaruanBadge
Hidden=1
UpdateDivider=-1

"""
    return f"""{BADGE_START}
; Label kecil di bawah papan. Hanya tampil saat manifest memuat versi
; yang lebih baru dari versi terpasang.
[ScriptPembaruan]
Measure=Script
ScriptFile=#@#Lua\\pembaruan_badge.lua
UpdateDivider={skin['script_divider']}

[MeasurePembaruanManifest]
Measure=WebParser
URL=#PembaruanManifest#
RegExp=(?s)(.*)
UpdateRate={skin['update_rate']}
UpdateDivider=1
FinishAction=[!CommandMeasure ScriptPembaruan "CekSelesai()"]
OnConnectErrorAction=[!CommandMeasure ScriptPembaruan "CekGagal()"]
OnRegExpErrorAction=[!CommandMeasure ScriptPembaruan "CekGagal()"]

{shadow}[MeterPembaruanBg]
Meter=Shape
Shape=Rectangle 0,0,{b['w']},{b['h']},{b['r']} | Fill Color {b['fill']} | StrokeWidth {b['stroke_w']} | Stroke Color {b['stroke']}
X={b['x']}
Y={b['y']}
AntiAlias=1
Group=PembaruanBadge
Hidden=1
UpdateDivider=-1

[MeterPembaruanTitik]
Meter=Shape
Shape=Ellipse 7,7,7 | Fill Color {b['dot_color']} | StrokeWidth 0
X={b['dot_x']}
Y={b['dot_y']}
AntiAlias=1
Group=PembaruanBadge
Hidden=1
UpdateDivider=-1

[MeterPembaruanTeks]
Meter=String
X={b['text_x']}
Y={b['text_y']}
StringAlign=LeftCenter
FontFace={b['font']}
FontSize={b['size']}
FontColor={b['color']}
AntiAlias=1
Text=Pembaruan
Group=PembaruanBadge
Hidden=1
UpdateDivider=-1
ToolTipText=Lihat pembaruan yang tersedia
LeftMouseUpAction=[!CommandMeasure ScriptPembaruan "Buka()"]

[MeterPembaruanHit]
Meter=Shape
Shape=Rectangle 0,0,{b['w']},{b['h']},{b['r']} | Fill Color 0,0,0,1 | StrokeWidth 0
X={b['x']}
Y={b['y']}
AntiAlias=1
SolidColor=0,0,0,1
Group=PembaruanBadge
Hidden=1
UpdateDivider=-1
ToolTipText=Lihat pembaruan yang tersedia
LeftMouseUpAction=[!CommandMeasure ScriptPembaruan "Buka()"]
{BADGE_END}
"""


def link_block(skin: dict) -> str:
    x, y, w, h = skin["link_hit"]
    return f"""{LINK_START}
[ScriptPembaruan]
Measure=Script
ScriptFile=#@#Lua\\pembaruan_pemicu.lua
UpdateDivider=-1

[MeterTautanPembaruan]
Meter=Shape
Shape=Rectangle 0,0,{w},{h},0 | Fill Color 0,0,0,1 | StrokeWidth 0
X={x}
Y={y}
AntiAlias=1
SolidColor=0,0,0,1
UpdateDivider=-1
ToolTipText=Periksa pembaruan
LeftMouseUpAction=[!CommandMeasure ScriptPembaruan "Buka()"]
{LINK_END}
"""


def patch_skin(skin_id: str, meta: dict) -> None:
    dir_skin = ROOT / meta["dir"] / "skin"
    version = next(
        s["version"] for s in VERSIONS["skins"] if s["id"] == skin_id
    )
    manifest = f"{SITE['baseUrl']}/updates/{skin_id}.txt"
    values = {
        "PembaruanId": skin_id,
        "PembaruanName": meta["name"],
        "PembaruanVersion": version,
        "PembaruanManifest": manifest,
        "PembaruanAccent": meta["accent"],
    }

    main_path = dir_skin / meta["main"]
    main = baca_ini(main_path)
    main = patch_metadata(main, version)
    main = set_variables(main, values)
    main = hapus_blok(main, BADGE_START, BADGE_END)
    main = main.rstrip("\n") + "\n\n" + badge_block(meta, version, SITE)
    tulis_ini(main_path, main)

    settings_path = dir_skin / meta["settings"]
    settings = baca_ini(settings_path)
    settings = patch_metadata(settings, version)
    settings = set_variables(settings, values)
    settings = set_section_key(
        settings, meta["link_meter"], "Text",
        meta["link_text"].format(version=version),
    )
    settings = set_section_key(
        settings, meta["link_meter"], "LeftMouseUpAction",
        '[!CommandMeasure ScriptPembaruan "Buka()"]',
    )
    settings = set_section_key(
        settings, meta["link_meter"], "ToolTipText", "Periksa pembaruan"
    )
    settings = hapus_blok(settings, LINK_START, LINK_END)
    settings = settings.rstrip("\n") + "\n\n" + link_block(meta)
    tulis_ini(settings_path, settings)

    for nama in ("pembaruan_badge.lua", "pembaruan_pemicu.lua"):
        shutil.copy2(SHARED / nama, dir_skin / "@Resources" / "Lua" / nama)

    # Lisensi skin dan font dipasang ulang setiap build agar semua paket
    # membawa teks yang sama, termasuk setelah generator menimpa aset.
    shutil.copy2(ROOT / "shared" / "Lisensi-Skin.txt", dir_skin / "@Resources" / "Lisensi.txt")
    shutil.copy2(
        ROOT / "shared" / "Lisensi-Font.txt",
        dir_skin / "@Resources" / "Fonts" / "Lisensi-Font.txt",
    )

    print(f"{meta['name']}: {version}, badge di {meta['badge']['x']},{meta['badge']['y']}")


def main() -> None:
    for skin_id, meta in SKINS.items():
        patch_skin(skin_id, meta)


if __name__ == "__main__":
    main()
