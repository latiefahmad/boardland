"""Membuat jendela langit dinamis dan memotong bukaan arch di board.png.

Sumber board selalu board_original.png supaya skrip aman dijalankan ulang.
Hasil:
  @Resources/Images/board.png          (arch dibuat transparan)
  @Resources/Images/langit_pagi.png
  @Resources/Images/langit_siang.png
  @Resources/Images/langit_sore.png
  @Resources/Images/langit_malam.png
"""

from __future__ import annotations

import random
import shutil
from collections import deque
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "source"
IMAGES = ROOT / "skin" / "@Resources" / "Images"
ORIGINAL = SRC / "assets" / "board_original.png"
BOARD = IMAGES / "board.png"

# Jendela arch di board 1920x1080. Bentuk bukaan diambil dari warna langit
# asli supaya tepinya pas dengan garis bingkai.
WIN_CX = 1832
WIN_LEFT, WIN_RIGHT = 1772, 1892
WIN_TOP, WIN_BOTTOM = 648, 900
PLANT_BOX = (1835, 840, 1895, 905)
CROP_BOX = (1765, 640, 1900, 905)

# Gambar langit ditempatkan di belakang board.
SKY_W, SKY_H = 140, 260
SKY_X, SKY_Y = 1760, 648
HORIZON = 175
SS = 4  # supersampling


def _mix(a, b, t):
    t = max(0.0, min(1.0, t))
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(3))


def _plant_mask(crop: Image.Image, origin):
    """Mask tanaman: daun hijau, pot merah, dan garis gelapnya."""
    w, h = crop.size
    mask = Image.new("L", (w, h), 0)
    px = crop.load()
    out = mask.load()
    ox, oy = origin
    x0, y0, x1, y1 = PLANT_BOX
    for y in range(h):
        sy = oy + y
        if sy < y0 or sy > y1:
            continue
        for x in range(w):
            sx = ox + x
            if sx < x0 or sx > x1:
                continue
            r, g, b = px[x, y][:3]
            green = g > b + 8 and g > r + 8
            red = r > g + 25 and r > b + 25
            dark = max(r, g, b) < 85
            if green or red or dark:
                out[x, y] = 255
    # Sedikit dilebarkan agar tepi anti-alias tanaman tidak ikut bolong.
    return mask.filter(ImageFilter.MaxFilter(3))


def _is_sky(rgb):
    """Pisahkan langit asli dari bingkai, tanaman, dan dinding."""
    r, g, b = rgb
    if max(r, g, b) < 90:
        return False
    if g > b + 8 and g > r + 8:
        return False
    # Pot tanaman merah; langit sore yang oranye punya g jauh lebih tinggi.
    if r > g + 25 and r > b + 25 and g < 120:
        return False
    if abs(r - 232) < 14 and abs(g - 178) < 14 and abs(b - 44) < 14:
        return False
    return True


def _window_mask(crop: Image.Image, origin):
    """Banjiri warna langit dari tengah arch sampai garis bingkai."""
    w, h = crop.size
    px = crop.load()
    mask = Image.new("L", (w, h), 0)
    out = mask.load()
    sx, sy = WIN_CX - origin[0], 700 - origin[1]
    queue = deque([(sx, sy)])
    out[sx, sy] = 255
    while queue:
        x, y = queue.popleft()
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if nx < 0 or ny < 0 or nx >= w or ny >= h or out[nx, ny]:
                continue
            if _is_sky(px[nx, ny]):
                out[nx, ny] = 255
                queue.append((nx, ny))
    return mask


def cut_window():
    """Buat arch transparan di board, tanaman dan sill tetap opak."""
    if not ORIGINAL.is_file():
        shutil.copy2(BOARD, ORIGINAL)
    board = Image.open(ORIGINAL).convert("RGBA")

    x0, y0, x1, y1 = CROP_BOX
    cw, ch = x1 - x0, y1 - y0

    crop = board.crop(CROP_BOX).convert("RGB")
    plant = _plant_mask(crop, (x0, y0))
    hole = _window_mask(crop, (x0, y0))
    # Tanaman dan pot tetap opak walau ada daun yang mirip warna langit.
    hole = Image.composite(Image.new("L", (cw, ch), 0), hole, plant)
    # Sedikit dilembutkan supaya tepi arch tidak bergerigi.
    hole = hole.filter(ImageFilter.GaussianBlur(0.45))

    alpha = board.getchannel("A")
    alpha_crop = alpha.crop(CROP_BOX)
    new_alpha = Image.composite(Image.new("L", (cw, ch), 0), alpha_crop, hole)
    alpha.paste(new_alpha, (x0, y0))
    board.putalpha(alpha)
    board.save(BOARD)
    return board


def _gradient(size, top, mid, horizon, sea_top, sea_bottom):
    w, h = size
    img = Image.new("RGBA", size, (0, 0, 0, 255))
    px = img.load()
    for y in range(h):
        if y < HORIZON:
            if y < HORIZON * 0.58:
                t = y / (HORIZON * 0.58)
                c = _mix(top, mid, t)
            else:
                t = (y - HORIZON * 0.58) / (HORIZON * 0.42)
                c = _mix(mid, horizon, t)
        else:
            t = (y - HORIZON) / max(1, h - HORIZON)
            c = _mix(sea_top, sea_bottom, t)
        for x in range(w):
            px[x, y] = (*c, 255)
    return img


def _soft_layer(size, draw_fn, blur=0):
    layer = Image.new("RGBA", (size[0] * SS, size[1] * SS), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    draw_fn(d, SS)
    if blur:
        layer = layer.filter(ImageFilter.GaussianBlur(blur * SS))
    return layer.resize(size, Image.LANCZOS)


def _sun(layer, cx, cy, r, color, glow, glow_alpha=55):
    def draw(d, s):
        d.ellipse(
            ((cx - r * 2.0) * s, (cy - r * 2.0) * s,
             (cx + r * 2.0) * s, (cy + r * 2.0) * s),
            fill=(*glow, glow_alpha),
        )
        d.ellipse(
            ((cx - r) * s, (cy - r) * s, (cx + r) * s, (cy + r) * s),
            fill=(*color, 255),
        )
    return Image.alpha_composite(layer, _soft_layer(layer.size, draw, blur=2))


def _clouds(size, spots, color, blur=2):
    def draw(d, s):
        for (cx, cy, rx, ry) in spots:
            d.ellipse(
                ((cx - rx) * s, (cy - ry) * s, (cx + rx) * s, (cy + ry) * s),
                fill=(*color, 150),
            )
            d.ellipse(
                ((cx - rx * 0.55) * s, (cy - ry * 0.9) * s,
                 (cx + rx * 0.55) * s, (cy + ry * 0.9) * s),
                fill=(*color, 120),
            )
    return _soft_layer(size, draw, blur=blur)


def _stars(size, count=28):
    rnd = random.Random(20261202)
    def draw(d, s):
        for _ in range(count):
            x = rnd.uniform(8, SKY_W - 8) * s
            y = rnd.uniform(4, HORIZON - 16) * s
            r = rnd.uniform(0.5, 1.25) * s
            a = rnd.randint(90, 220)
            d.ellipse((x - r, y - r, x + r, y + r), fill=(255, 250, 230, a))
    return _soft_layer(size, draw)


def _waves(size, color, reflection_x=None):
    def draw(d, s):
        for i, (y, x0, x1, a) in enumerate([
            (188, 22, 58, 105),
            (201, 84, 120, 80),
            (214, 28, 70, 95),
            (228, 92, 126, 70),
            (241, 18, 54, 80),
        ]):
            d.rectangle((x0 * s, y * s, x1 * s, (y + 1.1) * s),
                        fill=(*color, a))
        if reflection_x is not None:
            for i in range(7):
                y = HORIZON + 6 + i * 7
                half = max(4, 18 - i * 2)
                a = max(20, 105 - i * 13)
                d.rectangle(((reflection_x - half) * s, y * s,
                             (reflection_x + half) * s, (y + 1.2) * s),
                            fill=(*color, a))
    return _soft_layer(size, draw)


def render(period: str) -> Image.Image:
    size = (SKY_W, SKY_H)
    if period == "pagi":
        base = _gradient(size, (43, 39, 92), (130, 75, 142),
                         (255, 156, 121), (63, 111, 148), (28, 54, 92))
        sun = _sun(Image.new("RGBA", size, (0, 0, 0, 0)),
                   96, 168, 22, (255, 224, 128), (255, 185, 110), 60)
        clouds = _clouds(size, [(34, 92, 22, 5), (105, 118, 27, 4)],
                         (255, 218, 198), 2)
        waves = _waves(size, (188, 222, 245), 96)
    elif period == "siang":
        base = _gradient(size, (55, 145, 226), (118, 198, 244),
                         (196, 235, 255), (54, 139, 198), (20, 75, 133))
        sun = _sun(Image.new("RGBA", size, (0, 0, 0, 0)),
                   72, 46, 20, (255, 246, 190), (255, 245, 190), 50)
        clouds = _clouds(size, [(38, 78, 25, 6), (108, 102, 30, 5),
                                (78, 132, 18, 4)], (255, 255, 255), 2)
        waves = _waves(size, (226, 247, 255), 72)
    elif period == "sore":
        base = _gradient(size, (55, 37, 93), (146, 62, 118),
                         (255, 154, 86), (102, 77, 126), (36, 36, 76))
        sun = _sun(Image.new("RGBA", size, (0, 0, 0, 0)),
                   46, 166, 24, (255, 190, 100), (255, 135, 90), 60)
        clouds = _clouds(size, [(33, 96, 24, 5), (103, 84, 28, 4)],
                         (255, 185, 165), 2)
        waves = _waves(size, (245, 196, 190), 46)
    else:
        base = _gradient(size, (5, 8, 24), (16, 27, 58),
                         (33, 51, 88), (13, 28, 56), (5, 11, 27))
        sun = _sun(Image.new("RGBA", size, (0, 0, 0, 0)),
                   92, 48, 16, (238, 242, 255), (190, 210, 255), 38)
        clouds = _clouds(size, [(38, 100, 25, 4), (108, 126, 28, 4)],
                         (90, 112, 168), 3)
        stars = _stars(size)
        waves = _waves(size, (150, 176, 225), 92)

    img = Image.new("RGBA", size, (0, 0, 0, 0))
    img = Image.alpha_composite(img, base)
    if period == "malam":
        img = Image.alpha_composite(img, stars)
    img = Image.alpha_composite(img, clouds)
    img = Image.alpha_composite(img, sun)
    img = Image.alpha_composite(img, waves)
    return img.convert("RGB")


def preview(board: Image.Image):
    out = Path(r"C:/Users/USER/AppData/Local/Temp/opencode")
    out.mkdir(parents=True, exist_ok=True)
    for period in ("pagi", "siang", "sore", "malam"):
        sky = render(period)
        comp = Image.new("RGBA", board.size, (0, 0, 0, 0))
        comp.alpha_composite(sky.convert("RGBA"), (SKY_X, SKY_Y))
        comp.alpha_composite(board, (0, 0))
        comp.crop((1715, 630, 1920, 940)).save(out / f"preview_{period}.png")
    # Hole check with magenta behind the board.
    hole = Image.new("RGBA", board.size, (255, 0, 255, 255))
    hole.alpha_composite(board, (0, 0))
    hole.crop((1715, 630, 1920, 940)).save(out / "preview_hole.png")


def main():
    board = cut_window()
    for period in ("pagi", "siang", "sore", "malam"):
        render(period).save(IMAGES / f"langit_{period}.png")
    preview(board)
    print("board:", BOARD)
    for period in ("pagi", "siang", "sore", "malam"):
        print("sky:", IMAGES / f"langit_{period}.png")


if __name__ == "__main__":
    main()
