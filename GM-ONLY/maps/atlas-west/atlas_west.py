# Player map of the forest's south end on the atlas's five-day render.
# The render's ruin symbols (GM only) and lettering are filtered out; only the ground stays.
from PIL import Image, ImageFilter, ImageDraw, ImageFont
SRC = '/home/user/game-RangerMagePsion/GM-ONLY/maps/nibenay-region-five-day.png'
OUT = '/home/user/game-RangerMagePsion/PLAYER/maps/forest-south-end.jpg'
W, E, N, S = -34.0, 4.0, 9.0, -16.0
K = 2.5                                   # upscale
X = lambda e: 1201 + 20 * e
Y = lambda n: 1307 - 20 * n
import numpy as np
im = Image.open(SRC).convert('RGB').crop((int(X(W)), int(Y(N)), int(X(E)), int(Y(S))))
PAL = np.array([(236,230,214),(214,187,132),(196,154,106),(224,174,106),(168,116,78),(138,106,88),(65,96,47),(169,173,106)], float)
a = np.asarray(im, float)
def feat(c):
    s = c.sum(-1, keepdims=True) + 1e-6
    return np.concatenate([c[..., :2] / s * 3.0, c.mean(-1, keepdims=True) / 255 * 0.8], -1)
fa, fp = feat(a), feat(PAL)
cls = np.argmin(((fa[:, :, None, :] - fp[None, None]) ** 2).sum(-1), -1).astype(np.uint8)
lab = Image.fromarray(cls * 30).filter(ImageFilter.ModeFilter(15)).filter(ImageFilter.ModeFilter(9))
cls = (np.asarray(lab) // 30).clip(0, len(PAL) - 1)
rows = np.arange(cls.shape[0])[:, None] / 20.0
cls = np.where((cls == 0) & (N - rows > -6), 2, cls)   # lettering left in the hills is not salt
lum = np.asarray(im.convert('L').filter(ImageFilter.GaussianBlur(3)), float)
base = PAL[cls]
shade = (lum / (base.mean(-1) + 1e-6)).clip(0.6, 1.25)
shade = np.where(cls == 5, shade, 0.5 * shade + 0.5)       # relief mostly on the mountains
out = (base * shade[..., None]).clip(0, 255).astype(np.uint8)
im = Image.fromarray(out).filter(ImageFilter.GaussianBlur(0.8))
im = im.resize((int(im.width * K), int(im.height * K)), Image.LANCZOS)
pad = 470
sheet = Image.new('RGB', (im.width + pad, im.height + 120), (238, 226, 198))
sheet.paste(im, (20, 100))
d = ImageDraw.Draw(sheet)
def F(sz, bold=False):
    for p in (['/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'] if bold else []) + ['/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf']:
        try: return ImageFont.truetype(p, sz)
        except OSError: pass
    return ImageFont.load_default()
def P(e, n): return (20 + (X(e) - X(W)) * K, 100 + (Y(n) - Y(N)) * K)
def text(s, at, sz=20, bold=False, fill=(40, 28, 18), halo=(238, 226, 198), anchor='mm'):
    d.text(P(*at), s, font=F(sz, bold), fill=fill, anchor=anchor, stroke_width=3, stroke_fill=halo)
def line(pts, fill, w, dash=None):
    q = [P(*p) for p in pts]
    if not dash:
        d.line(q, fill=fill, width=w, joint='curve'); return
    for a, b in zip(q, q[1:]):
        L = ((b[0]-a[0])**2 + (b[1]-a[1])**2) ** .5; n = max(1, int(L // (dash*2)))
        for i in range(n):
            t0, t1 = i / n, (i + .5) / n
            d.line([(a[0]+(b[0]-a[0])*t0, a[1]+(b[1]-a[1])*t0), (a[0]+(b[0]-a[0])*t1, a[1]+(b[1]-a[1])*t1)], fill=fill, width=w)
def arrow(p1, p2, fill=(60, 30, 20)):
    line([p1, p2], fill, 4, dash=10)
    a, b = P(*p1), P(*p2); import math
    ang = math.atan2(b[1]-a[1], b[0]-a[0])
    d.polygon([b, (b[0]-22*math.cos(ang-0.4), b[1]-22*math.sin(ang-0.4)), (b[0]-22*math.cos(ang+0.4), b[1]-22*math.sin(ang+0.4))], fill=fill)
# roads Savia knows (redrawn; rough)
line([(-0.6,-0.2),(-4,1.0),(-8,2.0),(-9.5,2.2),(-10.8,2.0),(-11.4,1.0),(-12,0.7),(-12.7,0.25),(-13.4,-0.4),(-15.2,-1.7),(-17.6,-3.5),(-21,-7),(-24.2,-9.8),(-26,-11.4)], (250,244,230), 6)
line([(-0.6,-0.2),(-2.8,-1.2),(-5,-2.1),(-7.15,-1.9),(-8.95,-2.7)], (250,244,230), 4)
line([(-7.15,-1.9),(-8.8,-1.15),(-10.5,-0.6),(-12.2,-0.3),(-13.65,-0.05)], (250,244,230), 4)
pts = [(1,(-0.6,-0.2),'West Gate'),(2,(-11.8,1.4),'Chamkar Varreth: home'),(3,(-12.9,0.6),'Red Furrow (Khem)'),
       (4,(-13.65,-0.05),"Forest-edge depot (Earth's timber; a Fire post): the kirre broke out here"),
       (5,(-10.5,-0.6),"Tesh's Rest"),(6,(-7.15,-1.9),'Chamkar Loeu (Chhay)'),(7,(-8.95,-2.7),'Phum Chong: last walled Nibenese village'),
       (8,(-15.0,0.25),'Thornwell free camp: the last Nibenese in the forest'),(9,(-13.65,4.05),"Rootfall Ravine (Khelvash's company)"),
       (10,(-18.0,-0.5),'The old exchange'),(11,(-18.0,0.5),"Rock spur (Hroo-ka's band; Thornwell's stakes)"),
       (12,(-20.0,-1.25),"Ketha's pool (the kirre's grave; five judaga dead)"),
       (13,(-23.4,-7.0),'The Split-Fig (peace sworn; the road leaves here dusk 26 Th)'),(14,(-26.3,-11.6),'Gulg')]
for n, at, _ in pts:
    x, y = P(*at); r = 15
    d.ellipse((x-r, y-r, x+r, y+r), fill=(255, 250, 238), outline=(60, 30, 20), width=3)
    d.text((x, y), str(n), font=F(16, True), fill=(60, 30, 20), anchor='mm')
text('NIBENAY', (1.6, 2.2), 30, True)
text('THE WINDBREAK MOUNTAINS', (-21.5, 6.6), 26, True, fill=(250, 240, 220), halo=(70, 45, 30))
text('CRESCENT FOREST', (-17.5, 2.8), 26, True, fill=(240, 250, 230), halo=(30, 60, 30))
text('THE VERDANT BELT', (-3.5, -7.5), 24, True)
text('disputed strip', (-13.0, -6.5), 20)
text("GULG'S SIDE: the oba's hunting ground", (-24.5, -2.6), 22, True, fill=(250, 240, 220), halo=(40, 50, 30))
text('GULG', (-26.3, -13.0), 28, True)
text("Nibenay's reach ends about here", (-14.6, 1.6), 17)
text('pool to the Split-Fig: ~7 mi as the crow flies, ~16 mi walked', (-17.5, -9.6), 16)
text("Tsik: 'the others, a day west' (up the Windbreak's slopes)", (-27.5, -5.2), 16)
arrow((-24.0, -6.8), (-28.6, -5.6))
text("Tiila's road: SW, past Gulg's groves on their west", (-30.0, -14.6), 16)
arrow((-23.8, -7.8), (-28.6, -13.6))
# key
x0 = im.width + 40; y = 110
d.text((20, 20), "The forest's south end: Nibenay to Gulg", font=F(34, True), fill=(40, 28, 18))
d.text((20, 62), "The atlas's ground, as Savia knows it on 21 Thaumast. Roads redrawn by hand, rough.", font=F(18), fill=(70, 50, 35))
for n, _, name in pts:
    d.ellipse((x0, y, x0+26, y+26), fill=(255, 250, 238), outline=(60, 30, 20), width=2)
    d.text((x0+13, y+13), str(n), font=F(13, True), fill=(60, 30, 20), anchor='mm')
    words, ln, lines = name.split(), '', []
    for w in words:
        if len(ln + ' ' + w) > 36: lines.append(ln); ln = w
        else: ln = (ln + ' ' + w).strip()
    lines.append(ln)
    for i, l in enumerate(lines):
        d.text((x0+36, y+2+i*22), l, font=F(17), fill=(40, 28, 18))
    y += 22 * len(lines) + 14
y += 10
for c, s in [((52, 84, 40), 'forest'), ((120, 95, 75), 'mountains'), ((170, 175, 120), 'Verdant Belt'), ((225, 222, 212), 'salt flats'), ((200, 160, 110), 'scrub, barrens, badlands')]:
    d.rectangle((x0, y, x0+26, y+20), fill=c, outline=(60, 30, 20)); d.text((x0+36, y), s, font=F(17), fill=(40, 28, 18)); y += 30
# scale bar: 5 miles
sx, sy = 40, sheet.height - 50
d.line((sx, sy, sx + 5*20*K, sy), fill=(40, 28, 18), width=5)
d.text((sx + 5*10*K, sy - 18), '5 miles', font=F(16), fill=(40, 28, 18), anchor='mm')
sheet.save(OUT, quality=85)
print(sheet.size)
