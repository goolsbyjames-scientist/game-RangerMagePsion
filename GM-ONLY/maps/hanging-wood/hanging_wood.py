# Player map (s10, 27 Th): the Hanging Wood, Gulg, the Split-Fig and the slate's mark for Losthome.
# The render's ruin symbols (GM only) and lettering are filtered out; only the ground stays.
from PIL import Image, ImageFilter, ImageDraw, ImageFont
SRC = '/home/user/game-RangerMagePsion/GM-ONLY/maps/nibenay-region-five-day.png'
OUT = '/home/user/game-RangerMagePsion/PLAYER/maps/gulg-losthome.jpg'
W, E, N, S = -33.0, -13.0, 2.5, -18.5
K = 3.6                                   # upscale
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
cls = np.where(cls == 0, np.where(N - rows > -6, 2, 7), cls)   # no salt flats in this crop: lettering and the render's bands
lum = np.asarray(im.convert('L').filter(ImageFilter.GaussianBlur(3)), float)
base = PAL[cls]
shade = (lum / (base.mean(-1) + 1e-6)).clip(0.6, 1.25)
shade = np.where(cls == 5, shade, 0.5 * shade + 0.5)       # relief mostly on the mountains
out = (base * shade[..., None]).clip(0, 255).astype(np.uint8)
im = Image.fromarray(out).filter(ImageFilter.GaussianBlur(0.8))
im = im.resize((int(im.width * K), int(im.height * K)), Image.LANCZOS)
pad = 520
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

import math
# the Nibenay-Gulg road (as on her earlier map)
line([(-13.4,-0.4),(-15.2,-1.7),(-17.6,-3.5),(-21,-7),(-24.2,-9.8),(-26,-11.4)], (250,244,230), 6)
# last night's walk: the Split-Fig S then SW down the strip to the Hanging Wood
line([(-23.4,-7.0),(-24.6,-8.6),(-26.4,-9.9),(-27.7,-10.9),(-28.4,-11.8)], (120,40,30), 5, dash=9)
# Tiila's road on: the Hanging Wood to the Broken Trunk
arrow((-28.4,-12.2), (-28.05,-16.3))
# the slate's line from the fig and its mark
line([(-23.4,-7.0),(-18.5,-2.0)], (30,30,90), 4, dash=7)
cx, cy = P(-18.5,-2.0); rx = 3.6*20*K; ry = 3.6*20*K
for i in range(0, 360, 12):
    a0, a1 = math.radians(i), math.radians(i+6)
    d.line([(cx+rx*math.cos(a0), cy+ry*math.sin(a0)), (cx+rx*math.cos(a1), cy+ry*math.sin(a1))], fill=(30,30,90), width=4)
d.text((cx, cy), '?', font=F(54, True), fill=(30,30,90), anchor='mm', stroke_width=3, stroke_fill=(238,226,198))
pts = [(1,(-28.4,-11.8),'The Hanging Wood: you are here (27 Th, afternoon)'),
       (2,(-23.4,-7.0),'The Split-Fig: the walk left here at dusk, 26 Th'),
       (3,(-26.3,-11.6),"Gulg, inside its Mopti Wall"),
       (4,(-28.0,-16.8),"The Broken Trunk: the forest ends on the Belt (Tsik and Bru)"),
       (5,(-20.0,-1.25),"Ketha's pool"),
       (6,(-13.65,-0.05),"Forest-edge depot (Earth's timber)")]
for n, at, _ in pts:
    x, y = P(*at); r = 17
    d.ellipse((x-r, y-r, x+r, y+r), fill=(255, 250, 238), outline=(60, 30, 20), width=3)
    d.text((x, y), str(n), font=F(18, True), fill=(60, 30, 20), anchor='mm')
text('GULG', (-25.4, -12.5), 30, True)
text("the oba's groves", (-27.0, -13.6), 18, True, fill=(240,250,230), halo=(30,60,30))
text('THE WINDBREAK', (-31.0, -1.5), 26, True, fill=(250, 240, 220), halo=(70, 45, 30))
text('badland foot', (-31.2, -10.5), 18, True, fill=(250, 240, 220), halo=(70, 45, 30))
text("the slate's mark:", (-24.4, 1.4), 19, True, fill=(30,30,90))
text("'their trees? a day beyond the fig'", (-24.4, 0.8), 17, fill=(30,30,90))
text("Tsik: 'a day north-east, under the mountain'", (-23.2, -4.3), 16, fill=(30,30,90))
text("last night's walk", (-25.0, -10.2), 16, fill=(120,40,30))
text("Tiila's road on", (-29.9, -14.6), 16)
# key
x0 = im.width + 40; y = 110
d.text((20, 20), "Gulg, the Hanging Wood and the slate's mark", font=F(34, True), fill=(40, 28, 18))
d.text((20, 62), "As Savia knows it, 27 Thaumast. Roads and lines by hand, rough.", font=F(18), fill=(70, 50, 35))
for n, _, name in pts:
    d.ellipse((x0, y, x0+28, y+28), fill=(255, 250, 238), outline=(60, 30, 20), width=2)
    d.text((x0+14, y+14), str(n), font=F(14, True), fill=(60, 30, 20), anchor='mm')
    words, ln, lines = name.split(), '', []
    for w in words:
        if len(ln + ' ' + w) > 38: lines.append(ln); ln = w
        else: ln = (ln + ' ' + w).strip()
    lines.append(ln)
    for i, l in enumerate(lines):
        d.text((x0+38, y+3+i*22), l, font=F(17), fill=(40, 28, 18))
    y += 22 * len(lines) + 14
y += 6
notes = ["Blue dashed ring: where the slate's sketch puts Losthome's trees (a line north-east from the fig), drawn about as wide as a clan's hunting range. The sketch is a templar's scratch.",
         "On 22 Th you reached Tsik in Losthome's camp from the Split-Fig with a near (under 10 miles) Contact.",
         "Hanging Wood to the ring's middle: ~14 mi north-east as the crow flies, ~10 to its near edge, up the forest under the mountain.",
         "Gulg's wall: ~2 mi east of you, through the groves."]
for s in notes:
    words, ln, lines = s.split(), '', []
    for w in words:
        if len(ln + ' ' + w) > 44: lines.append(ln); ln = w
        else: ln = (ln + ' ' + w).strip()
    lines.append(ln)
    for i, l in enumerate(lines):
        d.text((x0, y+i*21), l, font=F(16), fill=(40, 28, 18))
    y += 21 * len(lines) + 12
y += 6
for c, s in [((52, 84, 40), 'forest'), ((120, 95, 75), 'mountains'), ((170, 175, 120), 'Verdant Belt'), ((200, 160, 110), 'scrub, barrens, badlands')]:
    d.rectangle((x0, y, x0+26, y+20), fill=c, outline=(60, 30, 20)); d.text((x0+36, y), s, font=F(17), fill=(40, 28, 18)); y += 30
d.line((x0, y+10, x0+26, y+10), fill=(250,244,230), width=6); d.text((x0+36, y), 'the Nibenay-Gulg road', font=F(17), fill=(40, 28, 18)); y += 30
d.text((x0, y+6), 'N is up.', font=F(16), fill=(40, 28, 18))
sx, sy = 40, sheet.height - 50
d.line((sx, sy, sx + 2*20*K, sy), fill=(40, 28, 18), width=5)
d.text((sx + 1*20*K, sy - 18), '2 miles', font=F(16), fill=(40, 28, 18), anchor='mm')
sheet.save(OUT, quality=85)
print(sheet.size)
