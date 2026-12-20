import sys, math
from PIL import Image, ImageDraw, ImageFilter
OUT = sys.argv[1]
M = 1024  # master size

def hexc(h, a=255): h=h.lstrip('#'); return tuple(int(h[i:i+2],16) for i in (0,2,4))+(a,)

def bg(size):
    top, bot = hexc('#3f3f46'), hexc('#111113')
    im = Image.new('RGBA', (size, size))
    px = im.load()
    for y in range(size):
        for x in range(size):
            t = (x + y) / (2*size - 2)
            px[x, y] = tuple(int(top[i] + (bot[i]-top[i])*t) for i in range(3)) + (255,)
    # soft top glow
    g = Image.new('RGBA', (size, size), (0,0,0,0)); d = ImageDraw.Draw(g)
    d.ellipse((-size*.2, -size*.55, size*1.2, size*.45), fill=(168,85,247,46))
    g = g.filter(ImageFilter.GaussianBlur(size*.08))
    return Image.alpha_composite(im, g)

def die(s, face, border, pips, pip_r, radius):
    L = Image.new('RGBA', (s, s), (0,0,0,0)); d = ImageDraw.Draw(L)
    d.rounded_rectangle((0, 0, s-1, s-1), radius=radius, fill=face, outline=border, width=max(2, s//60))
    for (u, v, col) in pips:
        cx, cy = u*s, v*s
        d.ellipse((cx-pip_r, cy-pip_r, cx+pip_r, cy+pip_r), fill=col)
    return L

def place(canvas, layer, cx, cy, angle, shadow=True):
    r = layer.rotate(angle, resample=Image.BICUBIC, expand=True)
    x, y = int(cx - r.width/2), int(cy - r.height/2)
    if shadow:
        pad = int(r.width*0.25)
        sh = Image.new('RGBA', (r.width+2*pad, r.height+2*pad), (0,0,0,0))
        a = Image.new('L', sh.size, 0); a.paste(r.getchannel('A').point(lambda v: int(v*0.55)), (pad, pad))
        sh.putalpha(a)
        sh = sh.filter(ImageFilter.GaussianBlur(r.width*0.06))
        canvas.alpha_composite(sh, (x-pad, y-pad + int(r.width*0.05)))
    canvas.alpha_composite(r, (x, y))

def sparkle(canvas, cx, cy, R, col):
    d = ImageDraw.Draw(canvas); k = R*0.28
    d.polygon([(cx, cy-R), (cx+k, cy-k), (cx+R, cy), (cx+k, cy+k), (cx, cy+R), (cx-k, cy+k), (cx-R, cy), (cx-k, cy-k)], fill=col)

def art(scale=1.0, simple=False):
    """Dice artwork on a transparent canvas; scale shrinks it toward the centre."""
    c = Image.new('RGBA', (M, M), (0,0,0,0))
    o = lambda v: M/2 + (v - M/2)*scale
    if not simple:
        back = die(int(360*scale), hexc('#27272a'), hexc('#52525b'),
                   [(.3,.3,hexc('#fafafa')), (.7,.7,hexc('#fafafa'))], int(30*scale), int(78*scale))
        place(c, back, o(640), o(372), -16)
    s = int((470 if not simple else 640)*scale)
    pips = [(.27,.27,hexc('#ef4444')), (.73,.27,hexc('#3b82f6')), (.5,.5,hexc('#f59e0b')), (.27,.73,hexc('#22c55e')), (.73,.73,hexc('#a855f7'))]
    front = die(s, hexc('#fafafa'), hexc('#e4e4e7'), pips, int(s*0.085), int(s*0.2))
    place(c, front, o(430) if not simple else M/2, o(590) if not simple else M/2, 12)
    if not simple:
        sparkle(c, o(808), o(735), 70*scale, hexc('#fde047'))
        sparkle(c, o(225), o(235), 38*scale, hexc('#fde68a', 220))
    return c

def compose(size, scale=1.0, simple=False, rounded=False):
    im = bg(M); im.alpha_composite(art(scale, simple))
    if rounded:
        mask = Image.new('L', (M, M), 0); ImageDraw.Draw(mask).rounded_rectangle((0,0,M-1,M-1), radius=int(M*0.225), fill=255)
        im.putalpha(mask)
    return im.resize((size, size), Image.LANCZOS)

compose(180).convert('RGB').save(f'{OUT}/apple-touch-icon.png', optimize=True)
compose(192).save(f'{OUT}/icon-192.png', optimize=True)
compose(512).save(f'{OUT}/icon-512.png', optimize=True)
compose(512, scale=0.78).save(f'{OUT}/icon-maskable-512.png', optimize=True)
compose(256, rounded=True).save(f'{OUT}/logo.png', optimize=True)
compose(32, simple=True, rounded=True).save(f'{OUT}/favicon-32.png', optimize=True)
compose(1024, rounded=True).save(f'{OUT}/preview.png')
print('done')
