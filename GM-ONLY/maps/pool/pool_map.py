import sys
sys.path.insert(0, '/home/user/game-RangerMagePsion/maps')
from mapkit import Map, save_preview

m = Map(150, 120, units="ft", ppu=8, grid=10,
        title="The kirre's drinking pool",
        subtitle="As Savia sees it, frozen in the time shift, 10 Thaumast ~11:42. 10-ft grid.",
        north=0, panel=380)
m.ground("grass")
m.forest([(0, 0), (45, 0), (45, 38), (0, 40)], density=0.6, tree_r=4)
m.forest([(102, 0), (150, 0), (150, 40), (102, 38)], density=0.6, tree_r=4)
m.forest([(0, 78), (48, 78), (48, 120), (0, 120)], density=0.6, tree_r=4)
m.forest([(100, 78), (150, 78), (150, 120), (100, 120)], density=0.6, tree_r=4)
m.zone([(50, 4), (100, 4), (100, 20), (50, 20)], "#8a9a6a", name="low ridge, 5 ft up, ferns")
m.zone([(45, 40), (100, 40), (100, 75), (45, 75)], "#6b5a3e", name="muddy rim")
m.water([(54, 45), (92, 45), (96, 52), (95, 66), (90, 70), (54, 70), (50, 62), (50, 50)], name="pool, 1-4 ft deep")
m.road([(150, 58), (128, 58), (100, 57)], width=4, name="animal trail from the east")
m.road([(48, 55), (25, 56), (0, 57)], width=4, name="the kirre's trail west")
m.road([(72, 75), (73, 100), (74, 120)], width=3, name="foot trail south")
m.marker((46, 52), "Ward-sign tree: grass-and-feather ring over three cuts")
m.marker((90, 70), "The kirre's prints: in from the east, out to the west, under an hour old")
m.marker((72, 73), "Where you vanished: a rasclinn's prints that stop")
m.marker((72, 12), "The druid, half-risen from the ferns, staff across her knees")
m.marker((96, 12), "You, time-shifted: unseen, untouchable")
m.marker((125, 58), "East: the animal trail (where it came in)")
m.marker((10, 57), "West: toward a fold in the forest (where it went)")
m.marker((74, 112), "South: the gravel bench and its seep, 3/4 mi")
out = '/home/user/game-RangerMagePsion/GM-ONLY/maps/pool'
m.build(out, 'pool', reveals={"all": []})
img = m.render_player([], sheet=True, fog=False)
img.save(out + '/pool-player-open.png')
save_preview(out + '/pool-player-open.png', '/home/user/game-RangerMagePsion/PLAYER/maps/kirre-pool.jpg', max_side=1800, quality=85)
print('ok')
