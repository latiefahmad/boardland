"""Programmatic calico cat for Rainmeter: Pillow, no external images."""
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageOps

GRID = (48, 33)
SCALE = 2
BLACK = (25, 20, 18, 255)
WHITE = (255, 250, 242, 255)
ORANGE = (239, 133, 40, 255)

# Each pose: body bob, tail tip lift, four (dx, dy) foot offsets, blink.
# Leg order from left to right in the base sprite: front near, front far,
# rear far, rear near. Negative dy lifts the foot off the ground.
POSES = {
    'idle': (
        (0, 0, ((0,0),(0,0),(0,0),(0,0)), False),
        (0, 1, ((0,0),(0,0),(0,0),(0,0)), False),
        (0, 1, ((0,0),(0,0),(0,0),(0,0)), True),
        (0, 0, ((0,0),(0,0),(0,0),(0,0)), False),
    ),
    'walk': (
        (0, 0, ((-1,0),(1,-2),(1,0),(-1,-2)), False),
        (-1, 1, ((0,0),(0,-1),(0,0),(0,-1)), False),
        (0, 0, ((1,-2),(-1,0),(-1,-2),(1,0)), False),
        (-1, 1, ((0,-1),(0,0),(0,-1),(0,0)), False),
    ),
    'run': (
        (-1, 1, ((-2,0),(0,-2),(0,-2),(2,0)), False),
        (-2, 2, ((0,-2),(1,-3),(-1,-3),(0,-2)), False),
        (-1, 1, ((1,-2),(-1,0),(1,0),(-1,-2)), False),
        (0, 0, ((0,0),(1,-1),(-1,-1),(0,0)), False),
    ),
}


def auto_outline(fill, radius=1):
    """Dilate the alpha mask, then subtract the original silhouette."""
    alpha = fill.getchannel('A')
    expanded = alpha.filter(ImageFilter.MaxFilter(radius * 2 + 1))
    ring = ImageChops.subtract(expanded, alpha)
    outline = Image.new('RGBA', fill.size, BLACK)
    outline.putalpha(ring)
    return Image.alpha_composite(outline, fill)


def draw_cat(frame=0, action='walk', direction='right', scale=SCALE):
    if action not in POSES:
        raise ValueError(f'Unknown action: {action}')
    if direction not in ('left', 'right'):
        raise ValueError('direction must be left or right')
    if not isinstance(scale, int) or scale < 1:
        raise ValueError('scale must be a positive integer')
    bob, lift, legs, blink = POSES[action][frame % 4]
    fill = Image.new('RGBA', GRID)
    d = ImageDraw.Draw(fill)

    def rect(box, color):
        x0, y0, x1, y1 = box
        d.rectangle((x0, y0+bob, x1, y1+bob), fill=color)

    def poly(points, color):
        d.polygon([(x,y+bob) for x,y in points], fill=color)

    # Four short legs. Feet move independently; bob only shifts the hip.
    for x, (dx,dy), color in zip((8,15,25,32), legs,
                                (WHITE, ORANGE, WHITE, BLACK)):
        y = 28 + dy
        d.polygon([(x,23+bob),(x+2,23+bob),
                   (x+2+dx,y),(x+dx,y)], fill=color)
        # All paws have a tiny flat white tip.
        d.rectangle((x+dx,y,x+dx+2,y), fill=WHITE)

    # Raised, stepped tail, like the reference. Orange base and black tip.
    for i in range(7):
        x = 35+i
        y = 17-i-round(lift*i/6)
        rect((x,y,x+2,y+1), ORANGE if i < 4 else BLACK)

    # Long, low rectangular body with a white belly.
    poly([(14,16),(35,16),(35,23),(34,24),(9,24),
          (7,22),(7,19)], WHITE)
    # Irregular calico patches on the back, never covering the whole belly.
    poly([(17,16),(23,16),(23,18),(26,18),(26,20),
          (23,20),(23,19),(20,19),(20,18),(17,18)], BLACK)
    poly([(29,16),(35,16),(35,22),(33,22),(33,21),
          (30,21),(30,19),(28,19),(28,17)], ORANGE)

    # Large square head with little stepped ears; faces slightly forward.
    poly([(5,11),(7,11),(7,8),(9,8),(9,9),(10,9),
          (10,11),(15,11),(15,9),(16,9),(16,8),(18,8),
          (18,11),(20,11),(20,19),(18,21),(7,21),(5,19)], WHITE)
    poly([(7,8),(9,8),(9,10),(10,10),(10,12),(12,12),
          (12,14),(10,14),(10,15),(7,15),(7,16),(5,16),
          (5,11),(7,11)], ORANGE)
    poly([(16,8),(18,8),(18,11),(20,11),(20,16),(18,16),
          (18,15),(16,15),(16,14),(14,14),(14,12),(15,12),
          (15,9),(16,9)], BLACK)
    # White inner-ear blocks and a white blaze down the forehead.
    rect((8,10,9,11), WHITE)
    rect((16,10,17,11), WHITE)
    rect((12,11,13,14), WHITE)

    # White eye surrounds keep both eyes readable against the dark patch.
    rect((9,15,10,16), WHITE)
    rect((15,15,16,16), WHITE)

    # Draw one automatic outline around the entire silhouette.
    sprite = auto_outline(fill)
    detail = ImageDraw.Draw(sprite)
    if blink:
        detail.line([(9,16+bob),(10,16+bob)], fill=BLACK)
        detail.line([(15,16+bob),(16,16+bob)], fill=BLACK)
    else:
        detail.ellipse((9,15+bob,10,16+bob), fill=BLACK)
        detail.ellipse((15,15+bob,16,16+bob), fill=BLACK)
    # Tiny nose and mouth, in the same blocky style as the reference.
    detail.rectangle((12,17+bob,13,17+bob), fill=BLACK)
    detail.line([(12,18+bob),(11,19+bob)], fill=BLACK)
    detail.line([(13,18+bob),(14,19+bob)], fill=BLACK)

    # Base geometry faces LEFT; the right-facing output is its mirror.
    if direction == 'right':
        sprite = ImageOps.mirror(sprite)
    if scale != 1:
        sprite = sprite.resize((GRID[0]*scale,GRID[1]*scale), Image.Resampling.NEAREST)
    return sprite


if __name__ == '__main__':
    draw_cat().show()
