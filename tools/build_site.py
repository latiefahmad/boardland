"""Bangun situs statis Pegboard dari versions.json.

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


def version_key(value: str) -> tuple[int, ...]:
    parts = re.findall(r"\d+", value)
    return tuple(int(part) for part in parts) or (0,)


def latest_version(skins: list[dict]) -> str:
    return max((skin["version"] for skin in skins), key=version_key)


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
    first = skins[0]
    tabs = []
    for skin in skins:
        active = skin["id"] == first["id"]
        tabs.append(
            f'<button class="preview__tab preview__tab--{esc(skin["id"])}" type="button" '
            f'role="tab" id="preview-tab-{esc(skin["id"])}" aria-selected="{str(active).lower()}" '
            f'aria-controls="preview-stage" tabindex="{0 if active else -1}" '
            f'data-preview-tab="{esc(skin["id"])}" data-accent="{esc(skin["accent"])}" '
            f'data-name="{esc(skin["name"])}" '
            f'data-meta="v{esc(skin["version"])} · {format_size(skin["size"])}">'
            f'{esc(skin["name"])}</button>'
        )

    images = []
    for skin in skins:
        active = skin["id"] == first["id"]
        loading = "eager" if active else "lazy"
        priority = "high" if active else "low"
        hidden = "" if active else " hidden"
        images.append(
            f'<img class="preview__img{" is-active" if active else ""}" '
            f'src="{esc(skin["image"]["full"])}" '
            f'width="{skin["image"]["fullWidth"]}" height="{skin["image"]["fullHeight"]}" '
            f'alt="{esc(skin["image"]["alt"])}" loading="{loading}" fetchpriority="{priority}" '
            f'data-preview-img="{esc(skin["id"])}"{hidden}>'
        )

    return f"""<div class="preview" data-preview style="--preview-accent: {esc(first['accent'])}">
  <span class="preview__pin" aria-hidden="true"></span>
  <div class="preview__tabs" role="tablist" aria-label="Pratinjau skin">
    {''.join(tabs)}
  </div>
  <figure class="preview__print">
    <div class="preview__stage" id="preview-stage" role="tabpanel" aria-labelledby="preview-tab-{esc(first['id'])}">
      {''.join(images)}
    </div>
    <figcaption class="preview__caption">
      <span class="preview__dot" aria-hidden="true"></span>
      <span class="preview__name" data-preview-name>{esc(first['name'])}</span>
      <span class="preview__meta" data-preview-meta>v{esc(first['version'])} · {format_size(first['size'])}</span>
    </figcaption>
  </figure>
</div>"""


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
  <summary><span>{esc(skin['name'])} {esc(skin['version'])}</span><span>{format_size(skin['size'])}</span></summary>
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
        "name": "Pegboard",
        "description": "Tiga skin Rainmeter untuk desktop Windows.",
        "url": site["baseUrl"],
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

    if sync_packages(data):
        VERSIONS.write_text(
            json.dumps(data, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
            newline="\n",
        )

    template = TEMPLATE.read_text(encoding="utf-8")
    replacements = {
        "<!-- BUILD:HERO_PREVIEW -->": hero_preview(skins, site),
        "<!-- BUILD:SKIN_CARDS -->": skin_cards(skins, site),
        "<!-- BUILD:SKIN_DETAILS -->": skin_details(skins, site),
        "<!-- BUILD:CHECKSUMS -->": checksums(skins, site),
        "<!-- BUILD:LATEST -->": latest_version(skins),
        "<!-- BUILD:JSONLD -->": jsonld(skins, site),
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
