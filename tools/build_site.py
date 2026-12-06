"""Bangun situs statis BoardLand dari versions.json.

Jalankan dari akar repo:
    py tools/build_site.py

Keluaran:
    docs/index.html
    docs/data/skins.json
    docs/updates/<id>.txt
    docs/.nojekyll
    docs/robots.txt
    docs/sitemap.xml

Berkas .rmskin harus sudah ada di <skin>/release/ agar ukuran dan SHA-256
yang tampil di situs benar. Skrip ini juga menulis balik ukuran dan hash
ke versions.json supaya metadata tetap sinkron.
"""

from __future__ import annotations

import hashlib
import html
import json
import math
import re
import sys
from datetime import date
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
VERSIONS = ROOT / "versions.json"
TEMPLATE = ROOT / "site" / "index.html"
DOCS = ROOT / "docs"
UPDATES = DOCS / "updates"
DATA = DOCS / "data"

MONTHS = {
    1: "Januari",
    2: "Februari",
    3: "Maret",
    4: "April",
    5: "Mei",
    6: "Juni",
    7: "Juli",
    8: "Agustus",
    9: "September",
    10: "Oktober",
    11: "November",
    12: "Desember",
}


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def format_date(value: str) -> str:
    parsed = date.fromisoformat(value)
    return f"{parsed.day} {MONTHS[parsed.month]} {parsed.year}"


def format_size(size: int) -> str:
    if size >= 1024 * 1024:
        return f"{size / (1024 * 1024):.1f}".replace(".", ",") + " MB"
    return f"{math.ceil(size / 1024)} KB"


def asset_version(path: Path) -> str:
    """Hash isi aset agar URL berubah saat berkas berubah."""
    if not path.exists():
        raise SystemExit(f"Aset tidak ditemukan: {path}")
    data = path.read_bytes().replace(b"\r\n", b"\n")
    return hashlib.sha256(data).hexdigest()[:10]


def version_key(value: str) -> tuple[int, ...]:
    parts = re.findall(r"\d+", value)
    return tuple(int(part) for part in parts) or (0,)


def latest_version(skins: list[dict]) -> str:
    return max((skin["version"] for skin in skins), key=version_key)


ANGKA = {
    1: "satu",
    2: "dua",
    3: "tiga",
    4: "empat",
    5: "lima",
    6: "enam",
    7: "tujuh",
    8: "delapan",
    9: "sembilan",
    10: "sepuluh",
    11: "sebelas",
    12: "dua belas",
}


def jumlah_kata(value: int) -> str:
    return ANGKA.get(value, str(value))


def jumlah_kapital(value: int) -> str:
    return jumlah_kata(value).capitalize()


def download_url(site: dict, skin: dict) -> str:
    return f"{site['repoUrl']}/releases/download/{skin['tag']}/{quote(skin['file'])}"


def release_url(site: dict, skin: dict) -> str:
    return f"{site['repoUrl']}/releases/tag/{skin['tag']}"


def manifest_url(site: dict, skin: dict) -> str:
    return f"{site['baseUrl']}/updates/{skin['id']}.txt"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def sync_packages(data: dict) -> bool:
    changed = False
    for skin in data["skins"]:
        package = ROOT / skin["config"] / "release" / skin["file"]
        if not package.is_file():
            raise SystemExit(
                f"Paket belum ada: {package}\n"
                "Bangun paket .rmskin dulu, lalu jalankan ulang skrip ini."
            )
        size = package.stat().st_size
        digest = sha256(package)
        if skin.get("size") != size:
            print(f"size  {skin['id']}: {skin.get('size')} -> {size}")
            skin["size"] = size
            changed = True
        if skin.get("sha256") != digest:
            print(f"hash  {skin['id']}: {skin.get('sha256')} -> {digest}")
            skin["sha256"] = digest
            changed = True
    return changed


def hero_preview(skins: list[dict], site: dict) -> str:
    """Papan koleksi: semua skin tampil setara, bukan satu skin utama."""
    cards = []
    for skin in skins:
        cards.append(
            f"""<a class="preview__card" href="#detail-{esc(skin['id'])}" data-tab-link="{esc(skin['id'])}" style="--card-accent: {esc(skin['accent'])}" aria-label="Lihat {esc(skin['name'])}">
  <img src="{esc(skin['image']['thumb'])}" width="{skin['image']['thumbWidth']}" height="{skin['image']['thumbHeight']}" alt="{esc(skin['image']['alt'])}" loading="lazy">
  <span class="preview__card-top"><span class="preview__card-dot" aria-hidden="true"></span><span>{esc(skin['name'])}</span><span class="preview__card-meta">v{esc(skin['version'])} · {format_size(skin['size'])}</span></span>
</a>"""
        )

    return f"""<div class="preview preview--collection">
  <span class="preview__pin" aria-hidden="true"></span>
  <div class="preview__deck">
    {''.join(cards)}
    <div class="preview__note" aria-hidden="true">
      <strong>{len(skins)}</strong>
      <span>papan dalam koleksi</span>
    </div>
  </div>
  <p class="preview__hint">Klik papan untuk melihat isi dan catatan rilis.</p>
</div>"""


def detail_tabs(skins: list[dict]) -> str:
    buttons = []
    for index, skin in enumerate(skins):
        active = index == 0
        buttons.append(
            f'<button class="tab tab--{esc(skin["id"])}" id="tab-{esc(skin["id"])}" '
            f'role="tab" aria-selected="{str(active).lower()}" '
            f'aria-controls="detail-{esc(skin["id"])}" data-tab="{esc(skin["id"])}" '
            f'tabindex="{0 if active else -1}">{esc(skin["name"])}</button>'
        )
    return "\n          ".join(buttons)


def faq_data_list(skins: list[dict]) -> str:
    rows = []
    for skin in skins:
        names = [f"<code>{esc(name)}</code>" for name in skin["data"]]
        if len(names) < 2:
            files = "".join(names)
        elif len(names) == 2:
            files = " dan ".join(names)
        else:
            files = ", ".join(names[:-1]) + ", dan " + names[-1]
        rows.append(f"<li>{esc(skin['name'])}: {files}</li>")
    return "\n                ".join(rows)


def skin_cards(skins: list[dict], site: dict) -> str:
    cards = []
    for skin in skins:
        features = "".join(f"<li>{esc(item)}</li>" for item in skin["cardFeatures"])
        cards.append(
            f"""<article class="skin-card skin-card--{esc(skin['id'])}" id="skin-{esc(skin['id'])}">
  <span class="skin-card__tape" aria-hidden="true"></span>
  <figure class="skin-card__shot">
    <img src="{esc(skin['image']['thumb'])}" width="{skin['image']['thumbWidth']}" height="{skin['image']['thumbHeight']}" alt="{esc(skin['image']['alt'])}" loading="lazy">
  </figure>
  <div class="skin-card__body">
    <div class="skin-card__top">
      <h3>{esc(skin['name'])}</h3>
      <span class="tag">v{esc(skin['version'])}</span>
    </div>
    <p class="skin-card__tagline">{esc(skin['tagline'])}</p>
    <ul class="checklist">{features}</ul>
    <p class="skin-card__meta"><span>{format_size(skin['size'])}</span><span>Rainmeter {esc(skin['minRainmeter'])}+</span></p>
    <div class="skin-card__actions">
      <a class="btn btn--small btn--primary" href="{esc(download_url(site, skin))}" aria-label="Unduh {esc(skin['name'])} {esc(skin['version'])}">Unduh</a>
      <a class="text-link" href="#detail-{esc(skin['id'])}" data-tab-link="{esc(skin['id'])}">Lihat isi</a>
    </div>
  </div>
</article>"""
        )
    return f'<div class="skin-grid">\n{"".join(cards)}\n</div>'


def skin_details(skins: list[dict], site: dict) -> str:
    panels = []
    for skin in skins:
        features = "".join(f"<li>{esc(item)}</li>" for item in skin["features"])
        releases = []
        for release in skin["changelog"]:
            notes = "".join(f"<li>{esc(note)}</li>" for note in release["notes"])
            releases.append(
                f"""<li>
  <div class="changelog__head"><strong>v{esc(release['version'])}</strong><time datetime="{esc(release['date'])}">{format_date(release['date'])}</time></div>
  <ul>{notes}</ul>
</li>"""
            )
        panels.append(
            f"""<section class="skin-detail skin-detail--{esc(skin['id'])}" id="detail-{esc(skin['id'])}" data-panel="{esc(skin['id'])}" role="tabpanel" aria-labelledby="tab-{esc(skin['id'])}" tabindex="0">
  <figure class="skin-detail__shot">
    <img src="{esc(skin['image']['full'])}" width="{skin['image']['fullWidth']}" height="{skin['image']['fullHeight']}" alt="{esc(skin['image']['alt'])}" loading="lazy">
    <figcaption>Contoh tampilan {esc(skin['name'])} saat dipakai.</figcaption>
  </figure>
  <div class="skin-detail__copy">
    <p class="skin-detail__fit">{esc(skin['fit'])}</p>
    <h3>Yang ada di papan</h3>
    <ul class="checklist checklist--two">{features}</ul>
    <h3>Catatan rilis</h3>
    <ol class="changelog">{''.join(releases)}</ol>
    <div class="skin-detail__actions">
      <a class="btn btn--primary" href="{esc(download_url(site, skin))}">Unduh {esc(skin['name'])} {esc(skin['version'])}</a>
      <a class="text-link" href="{esc(release_url(site, skin))}" rel="noopener">Halaman rilis</a>
    </div>
  </div>
</section>"""
        )
    return "\n".join(panels)


def checksums(skins: list[dict], site: dict) -> str:
    rows = []
    for skin in skins:
        rows.append(
            f"""<details class="sum">
  <summary><span>{esc(skin['name'])} {esc(skin['version'])}</span><span class="sum__meta"><span class="sum__size">{format_size(skin['size'])}</span><span class="sum__sign" aria-hidden="true"></span></span></summary>
  <div class="sum__body">
    <code>{esc(skin['sha256'])}</code>
    <button class="copy" type="button" data-copy="{esc(skin['sha256'])}" aria-label="Salin SHA-256 {esc(skin['name'])} {esc(skin['version'])}">Salin</button>
  </div>
</details>"""
        )
    return "\n".join(rows)


def jsonld(skins: list[dict], site: dict) -> str:
    items = []
    for index, skin in enumerate(skins, start=1):
        items.append(
            {
                "@type": "ListItem",
                "position": index,
                "item": {
                    "@type": "SoftwareApplication",
                    "name": skin["name"],
                    "applicationCategory": "DesktopEnhancementApplication",
                    "operatingSystem": "Windows 10, Windows 11",
                    "softwareVersion": skin["version"],
                    "softwareRequirements": f"Rainmeter {skin['minRainmeter']} or newer",
                    "downloadUrl": download_url(site, skin),
                    "url": f"{site['baseUrl']}/#detail-{skin['id']}",
                    "offers": {
                        "@type": "Offer",
                        "price": "0",
                        "priceCurrency": "IDR",
                    },
                },
            }
        )
    payload = {
        "@context": "https://schema.org",
        "@type": "ItemList",
        "name": site["title"],
        "description": "Koleksi skin Rainmeter untuk desktop Windows.",
        "url": site["baseUrl"],
        "license": site.get("licenseUrl"),
        "itemListElement": items,
    }
    return '<script type="application/ld+json">' + json.dumps(payload, ensure_ascii=False, separators=(",", ":")) + "</script>"


def write_manifests(skins: list[dict], site: dict) -> None:
    UPDATES.mkdir(parents=True, exist_ok=True)
    for skin in skins:
        highlight = skin.get("highlight") or skin["description"]
        body = "\n".join(
            [
                f"version={skin['version']}",
                f"url={download_url(site, skin)}",
                f"sha256={skin['sha256']}",
                f"size={skin['size']}",
                f"notes={release_url(site, skin)}",
                f"highlight={highlight}",
                "",
            ]
        )
        (UPDATES / f"{skin['id']}.txt").write_text(body, encoding="utf-8", newline="\n")


def write_data(data: dict, site: dict) -> None:
    DATA.mkdir(parents=True, exist_ok=True)
    skins = []
    for skin in data["skins"]:
        skins.append(
            {
                "id": skin["id"],
                "name": skin["name"],
                "config": skin["config"],
                "version": skin["version"],
                "released": skin["released"],
                "size": skin["size"],
                "sha256": skin["sha256"],
                "downloadUrl": download_url(site, skin),
                "releaseUrl": release_url(site, skin),
                "manifestUrl": manifest_url(site, skin),
                "minRainmeter": skin["minRainmeter"],
                "changelog": skin["changelog"],
            }
        )
    payload = {
        "schema": 1,
        "generated": data["site"]["updated"],
        "site": data["site"]["baseUrl"],
        "title": data["site"]["title"],
        "license": data["site"].get("license"),
        "licenseUrl": data["site"].get("licenseUrl"),
        "skins": skins,
    }
    (DATA / "skins.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
        newline="\n",
    )


def write_extras(site: dict) -> None:
    (DOCS / ".nojekyll").write_text("", encoding="utf-8", newline="\n")
    (DOCS / "robots.txt").write_text(
        "User-agent: *\nAllow: /\nSitemap: " + site["baseUrl"] + "/sitemap.xml\n",
        encoding="utf-8",
        newline="\n",
    )
    (DOCS / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"  <url><loc>{esc(site['baseUrl'])}/</loc><lastmod>{esc(site['updated'])}</lastmod></url>\n"
        "</urlset>\n",
        encoding="utf-8",
        newline="\n",
    )


def build() -> None:
    data = json.loads(VERSIONS.read_text(encoding="utf-8"))
    site = data["site"]
    skins = data["skins"]
    jumlah = len(skins)

    if sync_packages(data):
        VERSIONS.write_text(
            json.dumps(data, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
            newline="\n",
        )

    pojok = next((skin for skin in skins if skin["id"] == "pojokkerja"), None)
    pojok_size = format_size(pojok["size"]) if pojok else "lebih kecil"

    template = TEMPLATE.read_text(encoding="utf-8")
    css_version = asset_version(DOCS / "assets" / "css" / "site.css")
    js_version = asset_version(DOCS / "assets" / "js" / "site.js")
    replacements = {
        "<!-- BUILD:CSS_VER -->": css_version,
        "<!-- BUILD:JS_VER -->": js_version,
        "<!-- BUILD:HERO_PREVIEW -->": hero_preview(skins, site),
        "<!-- BUILD:SKIN_CARDS -->": skin_cards(skins, site),
        "<!-- BUILD:SKIN_DETAILS -->": skin_details(skins, site),
        "<!-- BUILD:TABS -->": detail_tabs(skins),
        "<!-- BUILD:CHECKSUMS -->": checksums(skins, site),
        "<!-- BUILD:LATEST -->": latest_version(skins),
        "<!-- BUILD:JSONLD -->": jsonld(skins, site),
        "<!-- BUILD:KICKER -->": f"{jumlah_kapital(jumlah)} skin Rainmeter untuk Windows",
        "<!-- BUILD:HERO_LEDE -->": (
            f"BoardLand mengumpulkan {jumlah_kata(jumlah)} papan untuk desktop Windows, "
            "dari yang tenang sampai yang hangat. Pilih satu, pasang, lalu biarkan "
            "desktop terasa seperti tempat sendiri."
        ),
        "<!-- BUILD:SECTION_TITLE -->": f"{jumlah_kapital(jumlah)} papan, banyak suasana.",
        "<!-- BUILD:DATA_LIST -->": faq_data_list(skins),
        "<!-- BUILD:POJOK_SIZE -->": pojok_size,
    }

    output = template
    for marker, value in replacements.items():
        if marker not in output:
            raise SystemExit(f"Penanda tidak ditemukan di template: {marker}")
        output = output.replace(marker, value)

    if "\u2014" in output:
        raise SystemExit("Teks mengandung em dash. Ganti dengan koma atau titik.")
    if "—" in output:
        raise SystemExit("Teks mengandung em dash. Ganti dengan koma atau titik.")

    output = "\n".join(line.rstrip() for line in output.splitlines()) + "\n"

    DOCS.mkdir(parents=True, exist_ok=True)
    (DOCS / "index.html").write_text(output, encoding="utf-8", newline="\n")
    write_manifests(skins, site)
    write_data(data, site)
    write_extras(site)

    print(f"situs   : {DOCS / 'index.html'}")
    print(f"versi   : {latest_version(skins)}")
    for skin in skins:
        print(
            f"  {skin['id']:<12} v{skin['version']:<6} "
            f"{format_size(skin['size']):>7}  {skin['sha256'][:12]}…"
        )
    print(f"data    : {DATA / 'skins.json'}")
    print(f"update  : {UPDATES}")


if __name__ == "__main__":
    try:
        build()
    except KeyboardInterrupt:
        sys.exit(130)
