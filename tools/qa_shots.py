"""Tangkap layar QA di beberapa ukuran layar.

Jalankan dari akar repo setelah server lokal hidup di port 8765:
    py tools/qa_shots.py
"""

from __future__ import annotations

from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "site" / "qa"
URL = "http://localhost:8765/"

SIZES = {
    "desktop": (1440, 900),
    "tablet": (834, 1112),
    "mobile": (390, 844),
    "mobile-small": (360, 780),
}


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch(channel="chrome", headless=True)
        for name, (width, height) in SIZES.items():
            page = browser.new_page(viewport={"width": width, "height": height}, device_scale_factor=1)
            page.goto(URL, wait_until="networkidle")
            page.screenshot(path=str(OUT / f"{name}-top.png"))

            # Potongan bagian penting.
            for section in ("skin", "detail", "pasang", "pembaruan", "tanya"):
                page.locator(f"#{section}").scroll_into_view_if_needed()
                page.wait_for_timeout(350)
                page.screenshot(path=str(OUT / f"{name}-{section}.png"))

            page.locator(".site-foot").scroll_into_view_if_needed()
            page.wait_for_timeout(350)
            page.screenshot(path=str(OUT / f"{name}-foot.png"))
            page.close()
        browser.close()
    print(f"QA shots: {OUT}")


if __name__ == "__main__":
    main()
