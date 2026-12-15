import sys
sys.path.insert(0, '/home/user/game-RangerMagePsion/maps')
from mapkit import Map, save_preview

m = Map(340, 280, units="ft", ppu=4, grid=10,
        title="The garden above the ravine: end of round 4",
        subtitle="~08:08, 11 Thaumast. 10-ft grid. North up; the slope rises north to the lip.",
        north=0, panel=380)
m.ground("rock")
# fern slope rising to the lip
m.zone([(0, 180), (0, 0), (340, 0), (340, 185), (170, 185), (160, 180)], "grass", name="fern slope (difficult ground), rising north")
m.forest([(0, 0), (340, 0), (340, 30), (120, 60), (60, 110), (0, 170)], density=0.55, tree_r=6)
m.road([(0, 170), (60, 110), (120, 60), (340, 30)], width=2, name="the lip of the cleft")
# terraces, lowest (1) to highest (5)
for i, (y0, y1) in enumerate([(225, 235), (215, 225), (205, 215), (195, 205), (185, 195)], start=1):
    m.zone([(170 + i*4, y0), (300, y0), (300, y1), (170 + i*4, y1)], "#b8a27a", name=f"terrace {i}")
m.zone([(170, 236), (300, 236), (300, 240), (170, 240)], "rock", name="ravine wall below the garden")
m.road([(300, 230), (315, 245), (330, 262), (340, 275)], width=5, name="E steps down to the camp, round the bend")
for p in [(214, 198), (222, 196), (230, 199)]:
    m.tree(p, r=3, name="glassleaf")
m.marker((222, 192), "Glassleaf, three shrubs, step 4 (Gardener's Touch, 15-ft ring)")
m.marker((120, 62), "The lip: trunks, roots, deep fern")
m.marker((330, 262), "To the camp (out of sight round the bend)")
m.marker((90, 225), "Cleft wall: sheer rock, the ravine floor below")

m.point((212, 55), symbol="star", name="Savia (invisible, razorwing)", size=9)
m.point((226, 204), symbol="star", name="Ketha", size=8)
m.point((265, 192), symbol="star", name="Khelvash (spear)", size=8)
m.point((290, 214), symbol="star", name="Lio", size=8)
m.point((305, 232), symbol="star", name="archer", size=8)
m.point((294, 228), symbol="star", name="archer", size=8)
m.point((85, 55), symbol="triangle", name="halfling on the lip (back in the trunks)", size=8)
m.point((40, 150), symbol="triangle", name="halfling, W", size=8)
m.point((152, 48), symbol="triangle", name="halfling (hit, at the lip)", size=8)
m.point((180, 36), symbol="triangle", name="halfling (hit, at the lip)", size=8)
m.point((208, 31), symbol="triangle", name="halfling (nearest, at the lip)", size=8)

out = '/home/user/game-RangerMagePsion/GM-ONLY/maps/garden'
m.build(out, 'garden-r4', reveals={"all": []})
img = m.render_player([], sheet=True, fog=False)
img.save(out + '/garden-r4-open.png')
save_preview(out + '/garden-r4-open.png', '/home/user/game-RangerMagePsion/PLAYER/maps/garden-fight-r4.jpg', max_side=1800, quality=85)
print('ok')
