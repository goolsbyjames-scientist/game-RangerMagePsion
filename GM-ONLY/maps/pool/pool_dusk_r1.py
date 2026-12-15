import sys
sys.path.insert(0, '/home/user/game-RangerMagePsion/maps')
from mapkit import Map, save_preview

m = Map(450, 420, units="ft", ppu=3, grid=10,
        title="Ketha's pool at dusk: end of round 1",
        subtitle="~18:35, 14 Thaumast. 10-ft grid. North up. Dim under the canopy; enemy places are where you heard them.",
        north=0, panel=380)
m.ground("grass")
m.forest([(0, 0), (450, 0), (450, 420), (0, 420)], density=0.45, tree_r=5)
m.zone([(300, 44), (350, 44), (350, 60), (300, 60)], "#8a9a6a", name="low ridge, 5 ft up, ferns")
m.zone([(295, 80), (350, 80), (350, 115), (295, 115)], "#6b5a3e", name="muddy rim")
m.zone([(195, 60), (290, 60), (290, 130), (195, 130)], "#7f9560", name="fern, waist-high")
m.water([(304, 85), (342, 85), (346, 92), (345, 106), (340, 110), (304, 110), (300, 102), (300, 90)],
        name="pool, 1-4 ft deep")
m.road([(0, 410), (43, 352), (100, 300), (150, 245), (195, 205), (230, 175), (262, 140), (285, 112)],
       width=12, material="#c8b98f", name="the dry wash: pale stones, dead leaves")
m.road([(322, 112), (323, 160), (325, 230)], width=3, name="foot trail south")
m.road([(298, 97), (260, 98), (200, 100), (0, 104)], width=3, name="the kirre's trail west")
m.marker((298, 97), "The drinking edge (W rim)")
m.marker((224, 171), "Wash mouth: solid cover (root plate?) on the N bank")
m.marker((223, 97), "Low rock in the fern")
m.marker((150, 245), "Boulder in the wash (the rearguard's post)")

m.point((43, 352), symbol="star", name="Savia (tembo, accelerated, unseen)", size=9)
m.point((255, 100), symbol="star", name="The kirre (heard: snarling, fighting)", size=9)
m.point((320, 118), symbol="star", name="Ketha (S rim; placed by her voice)", size=8)
m.point((224, 174), symbol="triangle", name="Bow (heard, still shooting)", size=8)
m.point((223, 100), symbol="triangle", name="Bow (heard: a crack, a curse)", size=8)
m.point((262, 92), symbol="triangle", name="Spear (heard, at the kirre)", size=8)
m.point((250, 108), symbol="cross", name="A man's scream, cut off", size=8)
m.point((235, 190), symbol="triangle", name="Rearguard (ran off the trail toward the water)", size=8)

out = '/home/user/game-RangerMagePsion/GM-ONLY/maps/pool'
m.build(out, 'pool-dusk-r1', reveals={"all": []})
img = m.render_player([], sheet=True, fog=False)
img.save(out + '/pool-dusk-r1-open.png')
save_preview(out + '/pool-dusk-r1-open.png', '/home/user/game-RangerMagePsion/PLAYER/maps/pool-dusk-r1.jpg', max_side=1800, quality=85)
print('ok')
