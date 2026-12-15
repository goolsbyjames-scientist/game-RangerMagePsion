import sys, math
sys.path.insert(0, '/home/user/game-RangerMagePsion/maps')
from mapkit import Map, save_preview, ellipse

m = Map(420, 340, units="ft", ppu=4, grid=10,
        title="The old exchange",
        subtitle="As Savia saw it on 10 Thaumast; ~14:20, 12 Thaumast, after the storm. 10-ft grid. North up.",
        north=0, panel=380)
m.ground("dirt")
m.forest([(0, 0), (420, 0), (420, 80), (300, 95), (200, 88), (100, 96), (0, 84)], density=0.55, tree_r=7)
m.zone([(0, 84), (100, 96), (200, 88), (300, 95), (420, 80), (420, 262), (0, 262)], "sand", name="old cutting ground: stumps, scrub, blown sand")
m.road([(0, 290), (140, 287), (280, 292), (420, 289)], width=22, name="the old haul road (W to the Gulg road, E to the depot)")
# stump field
import random
rng = random.Random(7)
for _ in range(46):
    x, y = rng.uniform(15, 405), rng.uniform(105, 255)
    if (x - 200) ** 2 + (y - 170) ** 2 < 55 ** 2:
        continue
    m.point((x, y), symbol="ring", name="stump", label=False, size=4)
# stockade of split trunks round the fire pit, gap S to the ramp
pts = ellipse(200, 170, 40, 34, n=28)
m.wall(pts, thickness=3, closed=True, gates=[(200, 204, 14)], name="sagging stockade of split trunks, ~8 ft, leaning")
m.pit((200, 166), r=5, name="fire pit")
m.pit((262, 138), r=7, name="dry stone cistern")
m.zone([(193, 206), (207, 206), (209, 262), (191, 262)], "#8a6a42", name="log loading ramp")
m.point((200, 214), symbol="cross", name="chain-ring", size=6)
m.point((203, 210), symbol="dot", name="stacked stones and feather", size=5)
m.marker((200, 166), "Fire pit inside the stockade")
m.marker((262, 138), "Dry stone cistern, waist-high rim")
m.marker((200, 236), "Log loading ramp down to the road; iron chain-ring bolted at the top; three stacked stones and a feather by the post")
m.marker((60, 290), "Haul road west: where the salt man comes from")
m.marker((380, 290), "Haul road east: to the depot, ~4.5 mi")
m.marker((200, 40), "The main Crescent Forest, N: where the halfling came from and went back")
m.marker((40, 320), "SW across the road and open ground: the forest lobe and Ketha's pool, ~2 mi (the way you came)")
m.point((270, 140), symbol="star", name="Savia (invisible)", size=9)
m.point((90, 92), symbol="triangle", name="halfling left the trees here and went back", size=7)

out = '/home/user/game-RangerMagePsion/GM-ONLY/maps/exchange'
m.build(out, 'exchange', reveals={"all": []})
img = m.render_player([], sheet=True, fog=False)
img.save(out + '/exchange-open.png')
save_preview(out + '/exchange-open.png', '/home/user/game-RangerMagePsion/PLAYER/maps/old-exchange.jpg', max_side=1800, quality=85)
print('ok')
