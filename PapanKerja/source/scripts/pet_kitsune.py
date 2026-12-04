"""Four-legged pixel kitsune drawn on a 48 x 33 grid using Pillow."""
from PIL import Image, ImageDraw, ImageFilter, ImageChops, ImageOps

GRID = (48, 33)
SCALE = 2
BLACK = '#080707'
ORANGE = '#ffa000'
WHITE = '#ffffff'
PAW = '#76502d'
FAR = '#d97b00'
# (body bob, tail lift, offsets for far front, near front, far rear, near rear, blink)
POSES = {
    'idle': [(0,0,[(0,0)]*4,b) for b in (False,False,True,False)],
    'walk': [
        (0,0,[(-1,-2),(1,0),(1,-2),(-1,0)],False),
        (-1,1,[(0,-1),(0,0),(0,-1),(0,0)],False),
        (0,0,[(1,0),(-1,-2),(-1,0),(1,-2)],False),
        (-1,1,[(0,0),(0,-1),(0,0),(0,-1)],False),
    ],
    'run': [
        (-1,1,[(-2,-2),(1,0),(-1,0),(2,-2)],False),
        (-2,2,[(1,-2),(-1,-3),(2,-3),(-1,-2)],False),
        (-1,1,[(1,0),(-2,-2),(2,-2),(-1,0)],False),
        (0,0,[(0,-1),(0,0),(0,0),(0,-1)],False),
    ],
}

def auto_outline(fill, radius=1):
    alpha = fill.getchannel('A')
    expanded = alpha.filter(ImageFilter.MaxFilter(radius*2+1))
    ring = ImageChops.subtract(expanded, alpha)
    outline = Image.new('RGBA', fill.size, BLACK)
    outline.putalpha(ring)
    return Image.alpha_composite(outline, fill)

def draw_kitsune(frame=0, action='walk', direction='right', scale=SCALE):
    if action not in POSES: raise ValueError('Unknown action: '+str(action))
    if direction not in ('right','left'): raise ValueError('Invalid direction')
    if not isinstance(scale,int) or scale < 1: raise ValueError('Invalid scale')
    bob, tail, offsets, blink = POSES[action][frame % 4]
    img = Image.new('RGBA', GRID)
    d = ImageDraw.Draw(img)
    # Native pose faces left, matching the reference: large head at left, curled tail at right.
    def poly(pts, color, lift=0):
        d.polygon([(x,y+bob-lift) for x,y in pts],fill=color)
    def rect(box,color):
        x,y,X,Y=box; d.rectangle((x,y+bob,X,Y+bob),fill=color)
    # Four articulated paws. They are drawn directly on the body layer and
    # outlined once together with the rest of the sprite; outlining each paw
    # separately made the near/far pairs merge into two thick black legs.
    def leg(x, offset, far=False):
        dx,dy=offset
        y=29+dy
        d.polygon([(x,22+bob),(x+2,22+bob),(x+2+dx,y),(x+dx,y)],fill=FAR if far else ORANGE)
        # Paw sengaja 2 px supaya kaki jauh dan dekat tetap terpisah.
        d.rectangle((x+dx,y-1,x+dx+1,y),fill=PAW)
    # Curving bushy tail, in front of no legs.
    poly([(28,22),(31,17),(34,14),(35,8),(36,8),(39,11),(42,14),(43,18),(42,22),(39,25),(34,26),(30,25)],ORANGE,tail)
    poly([(35,8),(36,8),(39,11),(42,14),(43,18),(40,18),(40,17),(37,17),(37,15),(34,15)],WHITE,tail)
    # Black line separates the tail from the torso (not the external outline).
    poly([(29,21),(31,19),(31,22),(33,25),(30,25)],BLACK,tail)
    # Far legs, then torso, then near legs. Foot centers are spaced to keep all four readable.
    leg(16,offsets[0],True)
    leg(30,offsets[2],True)
    poly([(11,17),(18,16),(25,17),(29,20),(32,23),(31,26),(27,27),(15,27),(11,24)],ORANGE)
    leg(10,offsets[1])
    leg(24,offsets[3])
    # Oversized fox head with stepped cheek tufts and two upright ears.
    poly([(5,10),(5,4),(6,3),(7,3),(10,6),(11,7),(17,7),(20,3),(21,2),(22,3),(25,6),(25,12),(24,15),(26,17),(25,19),(22,22),(18,23),(11,23),(7,20),(4,17),(5,14)],ORANGE)
    poly([(6,4),(7,4),(10,7),(10,8),(8,9),(6,9)],WHITE)
    poly([(21,3),(22,4),(24,6),(24,9),(21,9),(19,7)],WHITE)
    # Pale cheeks and tapered chest ruff.
    poly([(5,17),(7,15),(12,15),(14,17),(16,17),(18,15),(23,15),(25,17),(23,19),(20,21),(18,21),(18,24),(16,27),(14,26),(12,24),(11,21),(8,20)],WHITE)
    sprite = auto_outline(img,1)
    detail=ImageDraw.Draw(sprite)
    if blink:
        for x in (10,19): detail.line((x,13+bob,x+2,13+bob),fill=BLACK)
    else:
        for x in (10,19):
            detail.rectangle((x,11+bob,x+2,14+bob),fill=BLACK)
            detail.point((x+1,12+bob),fill=WHITE)
    detail.ellipse((14,15+bob,15,16+bob),fill=BLACK)
    detail.line([(13,18+bob),(14,19+bob),(15,18+bob)],fill=BLACK)
    if direction=='right': sprite=ImageOps.mirror(sprite)
    return sprite.resize((GRID[0]*scale,GRID[1]*scale),Image.Resampling.NEAREST)

if __name__=='__main__':
    draw_kitsune().show()
