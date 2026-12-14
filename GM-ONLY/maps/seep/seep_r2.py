import sys
sys.path.insert(0, '/home/user/game-RangerMagePsion/maps')
from mapkit import Map, save_preview

m = Map(220, 220, units="ft", ppu=5, grid=10,
        title="The seep pool: end of round 2",
        subtitle="Positions at 07:42, 7 Thaumast. 10-ft grid.",
        north=0, panel=380)
m.ground("grass")
m.forest([(0, 0), (220, 0), (220, 220), (0, 220)], density=0.5, tree_r=6)
m.zone([(70, 70), (150, 66), (158, 140), (80, 150), (62, 120)], "dirt", name="open ground under the three hardwoods")
m.water([(96, 92), (114, 89), (122, 100), (118, 110), (102, 112), (94, 102)], name="seep pool, waist-deep")
m.tree((84, 84), r=11, name="big hardwood")
m.tree((132, 82), r=12, name="big hardwood (E perch)")
m.tree((90, 128), r=10, name="big hardwood")
m.tree((60, 96), r=8, name="tree (W perch)")
m.road([(110, 220), (108, 170), (106, 125)], width=4, name="hunters' path from the depot")
m.road([(108, 88), (112, 50), (104, 0)], width=3, name="raiders' path N")
m.furniture("bench", (118, 124), w=12, h=2.5) if hasattr(m, 'furniture') else None
m.point((112, 120), symbol="ring", name="fire ring", label=False)
m.point((124, 128), symbol="cross", name="pulled-down meat rack", label=False)
m.zone([(108, 72), (116, 72), (116, 78), (108, 78)], "#9a9a92", name="ash ring")
m.zone([(150, 168), (170, 162), (176, 176), (156, 182)], "#7a6a4a", name="root plate")
m.marker((106, 101), "Seep pool, ~15 ft across, waist-deep, clear")
m.marker((112, 75), "Ash ring, a yard across: where the witch stood")
m.marker((132, 82), "E perch: bark scuffs in the fork 15-20 ft up")
m.marker((60, 96), "W perch: the same, 15-20 ft up")
m.marker((112, 52), "N firing spot in the brush")
m.marker((106, 150), "S firing spot in the brush")
m.marker((116, 122), "Fire ring, log seat, torn mat, smashed pot")
m.marker((104, 40), "Raiders' path north (to the ash clearing, 2 mi)")
m.marker((109, 200), "Hunters' path south (to the depot, 3 mi)")
m.marker((162, 172), "The hide: fallen hardwood's root plate, bracken screen; Savia and Rhiv")

m.point((158, 178), symbol="star", name="Savia", size=9)
m.point((170, 180), symbol="star", name="Rhiv", size=8)
m.point((147, 152), symbol="triangle", name="tracker", size=8)
m.point((155, 146), symbol="triangle", name="spear 1", size=8)
m.point((139, 158), symbol="triangle", name="spear 2", size=8)
m.point((150, 126), symbol="triangle", name="E archer", size=8)
m.point((66, 100), symbol="triangle", name="W archer", size=8)

out = '/home/user/game-RangerMagePsion/GM-ONLY/maps/seep'
m.build(out, 'seep-r2', reveals={"all": []})
img = m.render_player([], sheet=True, fog=False)
img.save(out + '/seep-r2-open.png')
save_preview(out + '/seep-r2-open.png', '/home/user/game-RangerMagePsion/PLAYER/maps/seep-fight-r2.jpg', max_side=1800, quality=85)
print('ok')
