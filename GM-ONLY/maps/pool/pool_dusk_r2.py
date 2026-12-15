import sys
sys.path.insert(0, '/home/user/game-RangerMagePsion/maps')
from mapkit import Map, save_preview

m = Map(450, 420, units="ft", ppu=3, grid=10,
        title="Ketha's pool at dusk: end of round 2",
        subtitle="~18:36, 14 Thaumast. 10-ft grid. North up. Dim under the canopy; In the dusk you see shapes now, not faces.",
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

m.point((216, 180), symbol="star", name="Savia (tembo, accelerated, unseen), 5 ft behind the bowman", size=9)
m.point((265, 104), symbol="cross", name="The kirre, down in the fern, not moving", size=9)
m.point((268, 96), symbol="star", name="Ketha, kneeling at the kirre", size=8)
m.point((224, 174), symbol="triangle", name="Bowman (back to you, nocking)", size=8)
m.point((223, 100), symbol="triangle", name="Bowman, bow broken, knife out", size=8)
m.point((252, 116), symbol="triangle", name="Rearguard spear, 12 ft from Ketha", size=8)
m.point((250, 92), symbol="cross", name="Spearman, dead", size=7)
m.point((240, 104), symbol="cross", name="Spearman, dead", size=7)

out = '/home/user/game-RangerMagePsion/GM-ONLY/maps/pool'
m.build(out, 'pool-dusk-r2', reveals={"all": []})
img = m.render_player([], sheet=True, fog=False)
img.save(out + '/pool-dusk-r2-open.png')
save_preview(out + '/pool-dusk-r2-open.png', '/home/user/game-RangerMagePsion/PLAYER/maps/pool-dusk-r2.jpg', max_side=1800, quality=85)
print('ok')
