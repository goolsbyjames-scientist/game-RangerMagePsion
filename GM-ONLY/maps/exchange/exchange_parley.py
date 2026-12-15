import sys, random
sys.path.insert(0, '/home/user/game-RangerMagePsion/maps')
from mapkit import Map, save_preview, ellipse

O = 140  # northward extension: every old y + O
def P(x, y): return (x, y + O)
def L(pts): return [P(x, y) for x, y in pts]

m = Map(420, 340 + O, units="ft", ppu=4, grid=10,
        title="The old exchange: the parley",
        subtitle="~18:48, 12 Thaumast. What Savia sees from the fork, 15 ft up. 10-ft grid. North up. Light air from the W.",
        north=0, panel=380)
m.ground("dirt")
m.forest(L([(0, -O), (420, -O), (420, 80), (300, 95), (200, 88), (100, 96), (0, 84)]), density=0.55, tree_r=7)
m.zone(L([(0, 84), (100, 96), (200, 88), (300, 95), (420, 80), (420, 262), (0, 262)]), "sand", name="old cutting ground: stumps, scrub, blown sand")
m.road(L([(0, 290), (140, 287), (280, 292), (420, 289)]), width=22, name="the old haul road")
rng = random.Random(7)
for _ in range(46):
    x, y = rng.uniform(15, 405), rng.uniform(105, 255)
    if (x - 200) ** 2 + (y - 170) ** 2 < 55 ** 2:
        continue
    m.point(P(x, y), symbol="ring", name="stump", label=False, size=4)
m.wall([P(x, y) for x, y in ellipse(200, 170, 40, 34, n=28)], thickness=3, closed=True, gates=[(200, 204 + O, 14)], name="stockade")
m.pit(P(200, 166), r=5, name="fire")
m.pit(P(262, 138), r=7, name="dry cistern")
m.zone(L([(193, 206), (207, 206), (209, 262), (191, 262)]), "#8a6a42", name="ramp")
m.marker(P(200, 120), "Stockade: split trunks ~8 ft, leaning; one gap S onto the ramp")
m.marker(P(300, 118), "Dry cistern (parley spot): Hadesh, the half-giant, two crossbowmen, the bowman")
m.marker(P(170, -40), "The watch-fanna: you on the bough 15 ft up; the dead halfling in the fork")
m.point(P(170, -32), symbol="star", name="Savia (tembo, 15 ft up)", size=9)
m.point(P(255, 133), symbol="triangle", name="Hadesh", size=7)
m.point(P(249, 142), symbol="triangle", name="half-giant", size=9)
m.point(P(264, 127), symbol="triangle", name="crossbow", size=7)
m.point(P(271, 145), symbol="triangle", name="crossbow", size=7)
m.point(P(268, 134), symbol="triangle", name="bowman", size=7)
for i,(x,y) in enumerate([(191,160),(209,160),(193,174),(208,173)]):
    m.point(P(x,y), symbol="triangle", name="man at fire" if i==0 else "", label=(i==0), size=7)
m.point(P(200, 205), symbol="triangle", name="crossbow (ramp top)", size=7)
for i,(x,y) in enumerate([(184,192),(194,196),(208,195),(217,190)]):
    m.point(P(x,y), symbol="dot", name="kank" if i==0 else "", label=(i==0), size=6)
m.marker(P(200, 240), "Ramp and road beyond the gap: the wall and dusk hide most of it")
out = '/home/user/game-RangerMagePsion/GM-ONLY/maps/exchange'
m.build(out, 'exchange-parley', reveals={"all": []})
img = m.render_player([], sheet=True, fog=False)
img.save(out + '/exchange-parley-open.png')
save_preview(out + '/exchange-parley-open.png', '/home/user/game-RangerMagePsion/PLAYER/maps/old-exchange-parley.jpg', max_side=1800, quality=85)
print('ok')
