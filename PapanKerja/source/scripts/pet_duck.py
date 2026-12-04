"""Programmatic pixel duck for Rainmeter. Requires Pillow. No source image needed."""
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageOps

GRID = (48, 33)
SCALE = 2
BLACK = (0, 0, 0, 255)
WHITE = (255, 255, 255, 255)
ORANGE = (224, 112, 36, 255)
WING = (240, 240, 240, 255)

# Four frames per animation. Each tuple is:
# (body_y, (far_foot_x, far_foot_y), (near_foot_x, near_foot_y), blink)
POSES = {
    "walk": (
        (0, (-1, 0), (1, -2), False),
        (-1, (0, 0), (0, -1), False),
        (0, (1, -2), (-1, 0), False),
        (-1, (0, -1), (0, 0), False),
    ),
    "idle": (
        (0, (0, 0), (0, 0), False),
        (0, (0, 0), (0, 0), False),
        (0, (0, 0), (0, 0), True),
        (0, (0, 0), (0, 0), False),
    ),
    "run": (
        (-1, (-2, 0), (2, -3), False),
        (-1, (0, -1), (0, -1), False),
        (-1, (2, -3), (-2, 0), False),
        (0, (0, 0), (0, 0), False),
    ),
}


def auto_outline(fill, radius=1):
    """Add a square pixel outline outside the complete silhouette."""
    alpha = fill.getchannel("A")
    expanded = alpha.filter(ImageFilter.MaxFilter(2 * radius + 1))
    ring = ImageChops.subtract(expanded, alpha)
    outline = Image.new("RGBA", fill.size, BLACK)
    outline.putalpha(ring)
    return Image.alpha_composite(outline, fill)


def draw_duck(frame=0, action="walk", direction="right", scale=SCALE):
    """Return a transparent duck sprite (48x33 logical, 96x66 at default 2x)."""
    if action not in POSES:
        raise ValueError(f"Unknown action: {action}")
    if direction not in ("right", "left"):
        raise ValueError("direction must be 'right' or 'left'")
    if not isinstance(scale, int) or scale < 1:
        raise ValueError("scale must be a positive integer")

    bob, far, near, blink = POSES[action][frame % 4]
    fill = Image.new("RGBA", GRID, (0, 0, 0, 0))
    d = ImageDraw.Draw(fill)

    # All geometry is on the logical grid; the original faces right.
    def rect(box, color):
        x0, y0, x1, y1 = box
        d.rectangle((x0, y0 + bob, x1, y1 + bob), fill=color)

    def poly(points, color):
        d.polygon([(x, y + bob) for x, y in points], fill=color)

    def foot(x, offset):
        dx, dy = offset
        # Narrow leg with a small, flattened webbed toe pointing right.
        # Feet are anchored independently of the body bob.
        top = 24 + bob
        bottom = 29 + dy
        d.polygon([
            (x, top), (x + 2, top),
            (x + dx + 2, bottom - 2), (x + dx + 3, bottom - 2),
            (x + dx + 3, bottom), (x + dx, bottom),
            (x + dx, bottom - 2),
        ], fill=ORANGE)

    foot(17, far)
    foot(27, near)

    # Broad body and stepped, slightly pointed tail, like the reference.
    poly([(12, 15), (25, 15), (25, 12), (31, 12),
          (31, 23), (30, 25), (28, 26), (16, 26),
          (14, 25), (12, 23), (11, 21), (11, 19),
          (10, 19), (10, 17), (12, 17)], WHITE)
    # Upright neck and stepped head.
    rect((25, 5, 31, 19), WHITE)
    rect((24, 7, 25, 13), WHITE)
    rect((25, 4, 29, 5), WHITE)
    rect((30, 5, 31, 8), WHITE)

    # Flat orange bill: two horizontal tiers.
    rect((28, 9, 36, 10), ORANGE)
    rect((28, 11, 34, 12), ORANGE)

    # Outline the combined fill ONCE, so joins don't have internal borders.
    sprite = auto_outline(fill, radius=2)
    detail = ImageDraw.Draw(sprite)

    # Square pixel eye (a tiny ellipse covers exactly 2x2 pixels).
    if blink:
        detail.line([(29, 8 + bob), (30, 8 + bob)], fill=BLACK, width=1)
    else:
        detail.ellipse((29, 7 + bob, 30, 8 + bob), fill=BLACK)

    # Subtle stepped wing, kept inside the white body.
    detail.line([(24, 17 + bob), (24, 20 + bob)], fill=WING, width=2)
    detail.line([(12, 21 + bob), (24, 21 + bob)], fill=WING, width=2)
    for x in (15, 18, 21):
        detail.rectangle((x, 19 + bob, x + 1, 20 + bob), fill=WING)

    if scale != 1:
        sprite = sprite.resize((GRID[0] * scale, GRID[1] * scale),
                               resample=Image.Resampling.NEAREST)
    # Mirror only the complete sprite, including both feet and wing.
    if direction == "left":
        sprite = ImageOps.mirror(sprite)
    return sprite


if __name__ == "__main__":
    draw_duck().show()
