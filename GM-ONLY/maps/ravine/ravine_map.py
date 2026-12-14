import sys
sys.path.insert(0, '/home/user/game-RangerMagePsion/maps')
from mapkit import Map, save_preview

m = Map(600, 720, units="ft", ppu=1.6,
        title="The ravine by night",
        subtitle="What Savia saw and heard from the east rim, 23:00-23:40 on 6 Thaumast. Distances paced; the west bank only glimpsed.",
        north=0, panel=380)
m.ground("grass")
m.forest([(0, 0), (600, 0), (600, 720), (0, 720)], density=0.55)
# mountain wall at the north end
m.zone([(0, 0), (600, 0), (600, 18), (0, 18)], "#9c8a74", name="mountain wall")
m.cliff([(0, 18), (600, 18)], side="right")
# ravine floor
west = [(225, 18), (220, 150), (212, 300), (202, 450), (205, 600), (210, 720)]
east = [(285, 18), (290, 150), (312, 300), (332, 450), (318, 600), (315, 720)]
m.zone(west + east[::-1], "dirt", name="ravine floor (gravel shelves at low water)")
m.cliff(west, side="left")
m.cliff(east, side="right")
m.water([(232, 30), (278, 30), (280, 62), (236, 66)], name="pools")
m.building((240, 20, 34, 12), roof="ruin", name="old masonry at the pools")
m.river([(256, 66), (250, 150), (262, 250), (252, 350), (268, 450), (258, 560), (262, 720)], width=12, name="seep channel")
# platforms
m.building((198, 96, 14, 10), roof="flat", name="tree platform (empty)")
m.building((292, 104, 14, 10), roof="flat", name="tree platform (sentry)")
# crossings
m.building([(196, 196), (300, 190), (300, 196), (196, 202)], roof="flat", name="high crossing: fallen trunk, ~17 ft up")
m.building([(196, 446), (338, 440), (338, 446), (196, 452)], roof="flat", name="low crossing: fallen trunk, just above the water marks")
# the ruin on its terrace
m.zone((318, 300, 60, 56), "paved", name="stone terrace")
m.building((322, 304, 16, 16), roof="ruin")
m.building((339, 304, 16, 16), roof="ruin")
m.building((356, 304, 18, 16), roof="ruin")
m.stairs((308, 330, 12, 14), direction=0)
m.stairs((376, 334, 14, 12), direction=0)
m.point((348, 338), symbol="star", name="fire pit", label=False)
m.building((352, 340, 20, 10), roof="slum", name="hide awning")
# the pen
m.cage((396, 396, 22, 16), name="stone pen, palisade gate")
# east trail
m.road([(418, 404), (470, 402), (555, 396), (600, 380)], width=4, name="the path in")
m.road([(555, 396), (600, 420)], width=3, name="hunting path")
m.road([(555, 396), (600, 350)], width=3, name="hunting path")
m.road([(376, 340), (396, 400)], width=3, name="steps path to pen")
# west bank terraces, glimpsed
for i in range(5):
    m.zone([(150, 560 + i * 16), (205, 560 + i * 16), (205, 572 + i * 16), (150, 572 + i * 16)], "#8fa36b")

m.marker((256, 40), "Pools under the mountain wall; old fitted masonry")
m.marker((299, 109), "Sentry on a tree platform, ~30 ft up, awake (one man)")
m.marker((205, 101), "Second platform, west bank: empty tonight")
m.marker((248, 196), "High crossing: a great fallen trunk ~17 ft above the floor")
m.marker((330, 312), "Ruin, west room: many sleepers, six or more by the breathing")
m.marker((347, 312), "Ruin, middle room: one sleeper")
m.marker((365, 312), "Ruin, east room: one sleeper; smell of ash and dried herbs")
m.marker((348, 332), "Fire pit: one man awake, half-elf, bow across his knees", label_at=(400, 300))
m.marker((362, 345), "Hide awning: five sleepers, one child-sized", label_at=(410, 340))
m.marker((407, 404), "Stone pen, roofless; barred gate outside; three inside, alive")
m.marker((332, 452), "East end of the low crossing: one guard behind roots, spear and shield", label_at=(380, 470))
m.marker((178, 600), "Stepped stone terraces on the west bank (glimpsed)")
m.marker((555, 396), "Where the path in splits into hunting paths")
m.marker((470, 402), "Path's hidden mouth in the trees, ~140 ft from the pen")
m.label("ridge overlook ~250 yd E >", (520, 260), style="small")
m.label("water marks 3-4 ft up the stones: it runs high, then drops", (255, 520), style="small", angle=90)

out = '/home/user/game-RangerMagePsion/GM-ONLY/maps/ravine'
m.build(out, 'ravine', reveals={"all": []})
img = m.render_player([], sheet=True, fog=False)
img.save(out + '/ravine-player-open.png')
save_preview(out + '/ravine-player-open.png', '/home/user/game-RangerMagePsion/PLAYER/maps/ravine-night.jpg', max_side=1800, quality=85)
print('ok')
