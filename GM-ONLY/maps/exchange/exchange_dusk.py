import sys, random
sys.path.insert(0, '/home/user/game-RangerMagePsion/maps')
from mapkit import Map, save_preview, ellipse

O = 140  # northward extension: every old y + O
def P(x, y): return (x, y + O)
def L(pts): return [P(x, y) for x, y in pts]

m = Map(420, 340 + O, units="ft", ppu=4, grid=10,
        title="The old exchange at dusk",
        subtitle="~18:40, 12 Thaumast. What Savia sees from under the watch-tree. 10-ft grid. North up. Light air from the W.",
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
m.marker(P(276, 126), "Dry cistern, waist-high rim: the bowman sits on it, facing the trees")
m.marker(P(212, 236), "Ramp: crossbowman on top; two people chained to the ring")
m.marker(P(170, -40), "The watch-fanna: halfling 15 ft up in the fork; you at its foot")

# people
m.point(P(170, -32), symbol="star", name="Savia (tembo)", size=9)
m.point(P(176, -30), symbol="triangle", name="halfling (up the tree)", size=7)
m.point(P(268, 134), symbol="triangle", name="bowman", size=7)
m.point(P(200, 210), symbol="triangle", name="crossbowman", size=7)
m.point(P(194, 216), symbol="dot", name="chained", size=6)
m.point(P(206, 216), symbol="dot", name="chained", size=6)
m.point(P(226, 154), symbol="triangle", name="the salt man (hide coat)", size=8)
m.point(P(180, 182), symbol="triangle", name="half-giant", size=10)
for i, p in enumerate([(188, 160), (212, 160), (186, 175), (214, 176), (200, 184), (206, 154)]):
    m.point(P(*p), symbol="triangle", name="man at the fire" if i == 0 else None, label=(i == 0), size=6)
for p in [(192, 196), (200, 198), (208, 196), (200, 190)]:
    m.point(P(*p), symbol="cross", name=None, label=False, size=6)
m.marker(P(200, 197), "Four pack kanks, hobbled inside the S gap")

out = '/home/user/game-RangerMagePsion/GM-ONLY/maps/exchange'
m.build(out, 'exchange-dusk', reveals={"all": []})
img = m.render_player([], sheet=True, fog=False)
img.save(out + '/exchange-dusk-open.png')
save_preview(out + '/exchange-dusk-open.png', '/home/user/game-RangerMagePsion/PLAYER/maps/old-exchange-dusk.jpg', max_side=1800, quality=85)
print('ok')
