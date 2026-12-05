"""Render pratinjau Black Board 1920x1080 untuk situs dan pemeriksaan tata letak.

Skrip ini menggambar ulang tata letak yang sama dengan INI memakai PIL,
jadi hasilnya tidak bergantung pada sesi desktop yang sedang aktif.

Jalankan dari akar repo:
    py BlackBoard/source/scripts/make_preview.py
"""

from __future__ import annotations

import calendar
import math
from datetime import date, datetime
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = Path(__file__).resolve().parents[2]
REF = ROOT / "source" / "reference"
FONTS = ROOT / "source" / "assets" / "fonts"
IMAGES = ROOT / "skin" / "@Resources" / "Images"
SITE_IMG = ROOT.parent / "docs" / "assets" / "img"

BASE_W, BASE_H = 1920, 1080
SCALE = 1.0

INK = (42, 33, 64)
TEXT = (245, 241, 255)
MUTED = (160, 154, 173)
DIM = (116, 110, 128)
PANEL = (30, 31, 36)
ACCENT = (182, 156, 255)
ACCENT_DARK = (124, 86, 225)
PINK = (247, 179, 200)
STICKY = [(249, 218, 185), (246, 227, 160), (198, 235, 200), (247, 196, 214)]

HARI = ["Sen", "Sel", "Rab", "Kam", "Jum", "Sab", "Min"]
BULAN = ["Januari", "Februari", "Maret", "April", "Mei", "Juni",
         "Juli", "Agustus", "September", "Oktober", "November", "Desember"]
BLN = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun",
       "Jul", "Agu", "Sep", "Okt", "Nov", "Des"]
HIJRI = ["Muharram", "Safar", "Rabiulawal", "Rabiulakhir", "Jumadilawal",
         "Jumadilakhir", "Rajab", "Sya'ban", "Ramadan", "Syawal",
         "Zulkaidah", "Zulhijah"]

# Isi contoh, sama dengan data awal skin.
TASKS = [
    ("Rapikan meja dan buka jendela", True),
    ("Tulis tiga hal yang harus selesai", False),
    ("Matikan notifikasi selama fokus", False),
]
NOTES = [
    "SHALAT, SEBELUM DI SHALATKAN",
    "REBUS - REBUSAN SUBUH JANGAN LUPA",
    "BAWA PAYUNG DAN TUMBLER",
]
TODAY = date(2026, 12, 1)
SELECTED = TODAY
PRAYERS = [
    ("Subuh", "04:06"),
    ("Dzuhur", "11:45"),
    ("Ashar", "15:10"),
    ("Maghrib", "17:58"),
    ("Isya", "19:13"),
]
NEXT_PRAYER = 2
COUNTDOWN = "01:59:21"


def font(name: str, pt: float) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(FONTS / name), round(pt * 96 / 72))


def rounded(draw: ImageDraw.ImageDraw, box, radius, fill, outline=None, width=1):
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def text(draw, xy, body, f, fill, anchor="la"):
    draw.text(xy, body, font=f, fill=fill, anchor=anchor)


def icon(draw, kind, cx, cy, r, color, width):
    if kind == "play":
        draw.polygon([(cx - r * 0.5, cy - r * 0.75), (cx + r * 0.75, cy),
                      (cx - r * 0.5, cy + r * 0.75)], fill=color)
    elif kind == "pause":
        bar = r * 0.26
        draw.rounded_rectangle((cx - r * 0.42 - bar / 2, cy - r * 0.62,
                                cx - r * 0.42 + bar / 2, cy + r * 0.62),
                               radius=bar / 3, fill=color)
        draw.rounded_rectangle((cx + r * 0.42 - bar / 2, cy - r * 0.62,
                                cx + r * 0.42 + bar / 2, cy + r * 0.62),
                               radius=bar / 3, fill=color)
    elif kind == "prev":
        draw.rounded_rectangle((cx - r * 0.62, cy - r * 0.55,
                                cx - r * 0.62 + width * 0.8, cy + r * 0.55),
                               radius=width * 0.4, fill=color)
        draw.polygon([(cx + r * 0.52, cy - r * 0.55), (cx - r * 0.3, cy),
                      (cx + r * 0.52, cy + r * 0.55)], fill=color)
    elif kind == "next":
        draw.rounded_rectangle((cx + r * 0.62 - width * 0.8, cy - r * 0.55,
                                cx + r * 0.62, cy + r * 0.55),
                               radius=width * 0.4, fill=color)
        draw.polygon([(cx - r * 0.52, cy - r * 0.55), (cx + r * 0.3, cy),
                      (cx - r * 0.52, cy + r * 0.55)], fill=color)
    elif kind == "sun":
        draw.ellipse((cx - r * 0.32, cy - r * 0.32, cx + r * 0.32, cy + r * 0.32), fill=color)
        for i in range(8):
            a = math.radians(i * 45)
            draw.line((cx + math.cos(a) * r * 0.5, cy + math.sin(a) * r * 0.5,
                       cx + math.cos(a) * r * 0.86, cy + math.sin(a) * r * 0.86),
                      fill=color, width=width)
    elif kind == "volume":
        draw.polygon([(cx - r * 0.75, cy - r * 0.3), (cx - r * 0.35, cy - r * 0.3),
                      (cx + r * 0.15, cy - r * 0.72), (cx + r * 0.15, cy + r * 0.72),
                      (cx - r * 0.35, cy + r * 0.3), (cx - r * 0.75, cy + r * 0.3)],
                     fill=color)
        draw.arc((cx - r * 0.25, cy - r * 0.6, cx + r * 1.1, cy + r * 0.6),
                 start=-55, end=55, fill=color, width=width)
        draw.arc((cx - r * 0.25, cy - r * 0.95, cx + r * 1.55, cy + r * 0.95),
                 start=-50, end=50, fill=color, width=width)
    elif kind == "music":
        draw.ellipse((cx - r * 0.55, cy + r * 0.3, cx - r * 0.02, cy + r * 0.85), fill=color)
        draw.rounded_rectangle((cx - r * 0.1, cy - r * 0.75, cx - r * 0.1 + width,
                                cy + r * 0.6), radius=width / 2, fill=color)
        draw.polygon([(cx - r * 0.1, cy - r * 0.75), (cx + r * 0.55, cy - r * 0.58),
                      (cx + r * 0.55, cy - r * 0.22), (cx - r * 0.1, cy - r * 0.4)],
                     fill=color)
    elif kind == "reset":
        draw.arc((cx - r * 0.6, cy - r * 0.6, cx + r * 0.6, cy + r * 0.6),
                 start=35, end=325, fill=color, width=width)
        draw.polygon([(cx + r * 0.3, cy - r * 0.75), (cx + r * 0.8, cy - r * 0.5),
                      (cx + r * 0.22, cy - r * 0.18)], fill=color)
    elif kind == "skip":
        draw.polygon([(cx - r * 0.5, cy - r * 0.55), (cx + r * 0.3, cy),
                      (cx - r * 0.5, cy + r * 0.55)], fill=color)
        draw.rounded_rectangle((cx + r * 0.42, cy - r * 0.55,
                                cx + r * 0.42 + width, cy + r * 0.55),
                               radius=width / 2, fill=color)


def hijri_of(d: date) -> tuple[int, int, int]:
    # Tanggal acuan dari hijridate: 1 Desember 2026 = 21 Jumadilakhir 1448.
    anchor_g = date(2026, 12, 1).toordinal()
    anchor_h = (1448, 6, 21)
    lengths = _hijri_lengths()
    # Hitung mundur dari acuan memakai daftar panjang bulan 1448.
    y, m, day = anchor_h
    delta = d.toordinal() - anchor_g
    idx = (y - 1440) * 12 + (m - 1)
    while delta < 0:
        idx -= 1
        if idx < 0:
            idx = 0
        y, m = 1440 + idx // 12, idx % 12 + 1
        delta += lengths[idx]
        day = lengths[idx]
    while delta > 0:
        left = lengths[idx] - day
        if delta <= left:
            day += delta
            delta = 0
        else:
            delta -= left + 1
            idx += 1
            y, m = 1440 + idx // 12, idx % 12 + 1
            day = 1
    return y, m, day


_HIJRI_CACHE = None


def _hijri_lengths():
    global _HIJRI_CACHE
    if _HIJRI_CACHE is None:
        from hijridate import Hijri
        out = []
        for yy in range(1440, 1466):
            for mm in range(1, 13):
                g1 = Hijri(yy, mm, 1).to_gregorian()
                if mm == 12:
                    g2 = Hijri(yy + 1, 1, 1).to_gregorian()
                else:
                    g2 = Hijri(yy, mm + 1, 1).to_gregorian()
                out.append((date(g2.year, g2.month, g2.day).toordinal()
                            - date(g1.year, g1.month, g1.day).toordinal()))
        _HIJRI_CACHE = out
    return _HIJRI_CACHE


def draw_clock(draw):
    text(draw, (217, 327), "13:09", font("Fredoka-SemiBold.ttf", 22),
         (166, 240, 208), "mm")


def draw_gallery(base):
    for i in range(3):
        photo = Image.open(IMAGES / f"foto{i + 1}.png").convert("RGBA")
        photo = photo.resize((80, 106), Image.LANCZOS)
        base.alpha_composite(photo, (162 + i * 99, 400))


def draw_target(draw):
    text(draw, (140, 598), "Target hari ini", font("Fredoka-Bold.ttf", 21), TEXT)
    done = sum(1 for _, d in TASKS if d)
    text(draw, (141, 633), f"{done} dari {len(TASKS)} selesai",
         font("Fredoka-Regular.ttf", 11.5), MUTED)
    rounded(draw, (140, 657, 466, 665), 4, (54, 55, 63))
    if TASKS:
        w = round(326 * done / len(TASKS))
        if w > 0:
            rounded(draw, (140, 657, 140 + w, 665), 4, ACCENT)
    for i, (body, is_done) in enumerate(TASKS):
        cy = 724 + i * 53.5
        if is_done:
            rounded(draw, (140, cy - 15, 170, cy + 15), 8, ACCENT)
            draw.line([(148, cy + 1), (154, cy + 7), (163, cy - 5)],
                      fill=INK, width=3, joint="curve")
        else:
            rounded(draw, (140, cy - 15, 170, cy + 15), 8, (38, 39, 45),
                    (61, 62, 71), 1)
        text(draw, (184, cy), body, font("Fredoka-SemiBold.ttf", 13),
             MUTED if is_done else TEXT, "lm")
        text(draw, (463, cy), "×", font("Fredoka-Regular.ttf", 17), DIM, "mm")
    rounded(draw, (138, 872, 475, 920), 24, (37, 38, 45), (54, 55, 64), 1)
    text(draw, (158, 896), "tambah target, lalu Enter",
         font("Fredoka-Regular.ttf", 12), MUTED, "lm")
    text(draw, (468, 941), "hapus yang sudah selesai",
         font("Fredoka-Regular.ttf", 10.5), MUTED, "rm")
    draw.line((316, 947, 468, 947), fill=MUTED, width=1)


def make_cover(size: int = 56) -> Image.Image:
    cover = Image.new("RGBA", (size * 4, size * 4))
    d = ImageDraw.Draw(cover)
    for y in range(size * 4):
        t = y / (size * 4 - 1)
        color = (round(108 + (202 - 108) * t),
                 round(68 + (172 - 68) * t),
                 round(190 + (255 - 190) * t), 255)
        d.line((0, y, size * 4, y), fill=color)
    icon(d, "music", size * 2, size * 2, size * 1.15, (48, 34, 76, 235), 14)
    return cover.resize((size, size), Image.LANCZOS)


def draw_media(base, draw):
    pill = Image.open(IMAGES / "media.png").convert("RGBA").resize((683, 76), Image.LANCZOS)
    base.alpha_composite(pill, (549, 658))

    cover = make_cover(56)
    mask = Image.new("L", (56 * 4, 56 * 4), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, 56 * 4 - 1, 56 * 4 - 1), fill=255)
    mask = mask.resize((56, 56), Image.LANCZOS)
    base.alpha_composite(Image.composite(cover, Image.new("RGBA", (56, 56)), mask), (562, 668))
    draw.ellipse((560, 666, 620, 726), outline=(255, 255, 255, 230), width=2)

    text(draw, (632, 676), "Malam yang Tenang", font("Fredoka-SemiBold.ttf", 14),
         (48, 37, 72))
    text(draw, (632, 704), "Playlist Santai", font("Fredoka-Regular.ttf", 10.5),
         (79, 63, 108))

    # Equalizer kecil.
    bars = [(996, 698, 8), (1004, 691, 15), (1012, 695, 11), (1020, 700, 6)]
    for x, top, h in bars:
        rounded(draw, (x, top, x + 5, top + h), 2, (54, 40, 82))

    for cx, kind in ((1072, "prev"), (1132, "pause"), (1192, "next")):
        draw.ellipse((cx - 21, 675, cx + 21, 717), fill=(235, 226, 255, 235))
        icon(draw, kind, cx, 696, 13, (54, 40, 82), 3)


def draw_notes(draw):
    text(draw, (590, 785), "Catatan", font("Fredoka-Bold.ttf", 18), TEXT)
    for i, cx in enumerate((1054, 1104)):
        draw.ellipse((cx - 16, 784, cx + 16, 816), fill=(64, 57, 92))
        if i == 0:
            tri = [(cx, 794), (cx - 6, 803), (cx + 6, 803)]
        else:
            tri = [(cx, 803), (cx - 6, 794), (cx + 6, 794)]
        draw.polygon(tri, fill=(221, 210, 255))
    rounded(draw, (1124, 784, 1220, 816), 16, ACCENT)
    text(draw, (1172, 800), "+ catatan", font("Fredoka-SemiBold.ttf", 11.5), INK, "mm")

    for i, body in enumerate(NOTES[:3]):
        x = 576 + i * 208
        rounded(draw, (x, 836, x + 193, 958), 14, STICKY[i])
        lines = wrap(draw, body, font("Fredoka-Regular.ttf", 12.5), 166)
        for j, line in enumerate(lines[:4]):
            text(draw, (x + 13, 851 + j * 23), line,
                 font("Fredoka-Regular.ttf", 12.5), (62, 42, 30))

    rounded(draw, (1204, 836, 1212, 958), 4, (46, 47, 54))
    rounded(draw, (1204, 836, 1212, 910), 4, ACCENT)


def wrap(draw, body, f, max_w):
    words = body.split(" ")
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=f) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_calendar(draw):
    # Header.
    text(draw, (1548, 430), "Desember 2026", font("Fredoka-Bold.ttf", 24), TEXT, "mm")
    text(draw, (1548, 458), "21 Jumadilakhir 1448 H",
         font("Fredoka-Regular.ttf", 10.5), MUTED, "mm")
    for cx, direction in ((1320, "prev"), (1776, "next")):
        draw.ellipse((cx - 19, 411, cx + 19, 449), fill=ACCENT)
        sign = "<" if direction == "prev" else ">"
        text(draw, (cx, 430), sign, font("Fredoka-Bold.ttf", 14), INK, "mm")

    xs = [1347 + i * 67.2 for i in range(7)]
    for i, (label, x) in enumerate(zip(HARI, xs)):
        color = (244, 160, 190) if i == 6 else (183, 178, 196)
        text(draw, (x, 490), label, font("Fredoka-SemiBold.ttf", 10.5), color, "mm")

    y0, gap = 522, 40
    cal = calendar.Calendar(firstweekday=0)
    weeks = cal.monthdayscalendar(TODAY.year, TODAY.month)
    rows = len(weeks)
    selected_index = None
    for r, week in enumerate(weeks):
        for c, day in enumerate(week):
            if day == SELECTED.day:
                selected_index = (xs[c], y0 + r * gap)
    if selected_index:
        cx, cy = selected_index
        rounded(draw, (cx - 31, cy - 16, cx + 31, cy + 16), 16, PINK, ACCENT, 2)
    for r, week in enumerate(weeks):
        for c, day in enumerate(week):
            if day == 0:
                continue
            cx, cy = xs[c], y0 + r * gap
            color = INK if day == SELECTED.day else TEXT
            text(draw, (cx, cy), str(day), font("Fredoka-SemiBold.ttf", 14), color, "mm")

    draw.line((1310, 700, 1788, 700), fill=(51, 52, 60), width=1)
    # Sepotong garis putus-putus di atas input.
    text(draw, (1312, 713), f"{HARI[SELECTED.weekday()]}, {SELECTED.day} {BLN[SELECTED.month-1]}  ·  Rapat komunitas 19.00",
         font("Fredoka-Regular.ttf", 11), MUTED, "lm")
    text(draw, (1320, 757), "tambah agenda, lalu Enter",
         font("Fredoka-Regular.ttf", 11.5), MUTED, "lm")


def draw_timer(draw):
    # Tab.
    tabs = ("Fokus", "Rehat", "Panjang")
    for i, label in enumerate(tabs):
        x = 1436 + i * 76
        active = i == 0
        if active:
            rounded(draw, (x, 106, x + 70, 142), 18, ACCENT)
            text(draw, (x + 35, 124), label, font("Fredoka-Bold.ttf", 12), INK, "mm")
        else:
            text(draw, (x + 35, 124), label, font("Fredoka-SemiBold.ttf", 11.5), MUTED, "mm")

    text(draw, (1546, 195), "25:00", font("Fredoka-Bold.ttf", 50), TEXT, "mm")
    for i in range(4):
        cx = 1438 + i * 24
        draw.ellipse((cx - 4, 252, cx + 4, 260), fill=(64, 58, 88))
    text(draw, (1556, 256), "0 hari ini", font("Fredoka-Regular.ttf", 10.5), MUTED, "lm")

    for cx, name in ((1470, "tombol-reset.png"), (1546, "tombol-play.png"), (1618, "tombol-skip.png")):
        button = Image.open(IMAGES / name).convert("RGBA")
        display = button.width // 2
        button = button.resize((display, display), Image.LANCZOS)
        base_pos = (int(cx - display / 2), int(313 - display / 2))
        # alpha_composite pada draw tidak tersedia; dikerjakan di pemanggil.
        _TIMER_BUTTONS.append((button, base_pos))


_TIMER_BUTTONS = []


def draw_prayer(draw):
    text(draw, (1310, 872), "Menuju Ashar", font("Fredoka-SemiBold.ttf", 13), TEXT, "lm")
    text(draw, (1310, 887), "Kemenag - Jakarta", font("Fredoka-Regular.ttf", 8.5), MUTED, "lm")
    text(draw, (1791, 872), COUNTDOWN, font("Fredoka-Bold.ttf", 17), TEXT, "rm")
    for i, (name, time) in enumerate(PRAYERS):
        x = 1303 + i * 100
        active = i == NEXT_PRAYER
        if active:
            rounded(draw, (x, 903, x + 88, 963), 16, ACCENT)
            color = INK
        else:
            rounded(draw, (x, 903, x + 88, 963), 16, (33, 34, 40))
            color = TEXT
        text(draw, (x + 44, 919), name, font("Fredoka-Regular.ttf", 10),
             (72, 54, 96) if active else MUTED, "mm")
        text(draw, (x + 44, 942), time, font("Fredoka-SemiBold.ttf", 14.5), color, "mm")


def draw_quick(draw):
    specs = ((30, "sun", (68, 59, 99), (221, 210, 255)),
             (78, "volume", (68, 59, 99), (221, 210, 255)),
             (126, "music", ACCENT, INK))
    for cy, kind, fill, color in specs:
        if kind == "music":
            draw.ellipse((1847, cy - 21, 1889, cy + 21), fill=fill,
                         outline=(255, 255, 255, 230), width=2)
        else:
            draw.ellipse((1848, cy - 20, 1888, cy + 20), fill=fill)
        icon(draw, kind, 1868, cy, 11, color, 2)


def render(wallpaper: Image.Image) -> Image.Image:
    base = wallpaper.convert("RGBA")
    draw_gallery(base)
    draw = ImageDraw.Draw(base)
    draw_clock(draw)
    draw_quick(draw)
    draw_media(base, draw)
    draw = ImageDraw.Draw(base)
    draw_notes(draw)
    draw_target(draw)
    draw = ImageDraw.Draw(base)
    draw_calendar(draw)
    draw_timer(draw)
    draw_prayer(draw)
    for button, pos in _TIMER_BUTTONS:
        base.alpha_composite(button, pos)
    return base


def main() -> None:
    wallpaper = Image.open(IMAGES / "wallpaper.jpg")
    full = render(wallpaper)
    full.convert("RGB").save(ROOT / "source" / "assets" / "preview.jpg", quality=93, subsampling=1)

    SITE_IMG.mkdir(parents=True, exist_ok=True)
    for name, width in (("blackboard", 1600), ("blackboard-800", 800)):
        height = round(full.height * width / full.width)
        out = full.resize((width, height), Image.LANCZOS).convert("RGB")
        out.save(SITE_IMG / f"{name}.webp", quality=88, method=6)
        print(f"{name}.webp", out.size, (SITE_IMG / f'{name}.webp').stat().st_size)

    print("preview.jpg", full.size)


if __name__ == "__main__":
    main()
