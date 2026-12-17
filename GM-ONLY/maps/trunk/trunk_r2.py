import sys
sys.path.insert(0, '/home/user/game-RangerMagePsion/maps')
from mapkit import Map, save_preview

m = Map(240, 170, units="ft", ppu=6, grid=10,
        title="The Broken Trunk at sunrise: start of round 2",
        subtitle="05:43, 28 Thaumast. 10-ft grid, north up. Triangles: hunting wasps. Rings: calmed wasps. Stars: you and yours. Dots: hunters in the trees.",
        north=0, panel=420)
m.ground("grass")
m.zone([(185, 0), (240, 0), (240, 170), (185, 170)], "#b9ad78", name="the Verdant Belt: open grass and scrub")
m.forest([(0, 0), (185, 0), (185, 170), (0, 170)], density=0.3, tree_r=5)
m.zone([(158, 72), (182, 72), (182, 98), (158, 98)], "#8b8578", name="the Broken Trunk (split agafari giant)")
m.zone([(165, 80), (175, 80), (175, 90), (165, 90)], "#3e352c", name="the dry hollow at its foot")
m.zone([(98, 73), (122, 73), (122, 97), (98, 97)], "#3f6a34", name="the fig (fork 15 ft up)")
m.road([(112, 170), (113, 130), (110, 98)], width=3, name="path to the spring, 200 yd S")

m.marker((170, 103), "Broken Trunk (hollow at its foot)", show_name=True)
m.marker((97, 101), "the fig", show_name=True)
m.marker((212, 12), "the Belt: open", show_name=True)
m.point((110, 93), symbol="star", name="Savia 21/29", size=10)
m.point((110, 80), symbol="star", name="Fork: Grelzen 21, Peru 3, Ama-sel dead", size=9)
m.point((110, 25), symbol="star", name="Tsik 5/10", size=8)
m.point((20, 85), symbol="star", name="Hunter 1 hp", size=8)
for at in [(80, 45), (55, 110), (45, 60), (145, 40), (80, 140)]:
    m.point(at, symbol="dot", name=None, label=False, size=7)
for at in [(103, 77), (118, 77), (115, 86), (102, 99)]:      # hunting, round the fig
    m.point(at, symbol="triangle", name=None, label=False, size=10)
for at in [(126, 70), (95, 70), (130, 60), (90, 58)]:        # calmed
    m.point(at, symbol="ring", name=None, label=False, size=10)
m.point((118, 22), symbol="triangle", name=None, label=False, size=10)   # on Tsik
m.point((28, 80), symbol="triangle", name=None, label=False, size=10)    # on the hurt hunter

out = '/home/user/game-RangerMagePsion/GM-ONLY/maps/trunk'
m.build(out, 'trunk-r2', reveals={"all": []})
img = m.render_player([], sheet=True, fog=False)
img.save(out + '/trunk-r2-open.png')
save_preview(out + '/trunk-r2-open.png', '/home/user/game-RangerMagePsion/PLAYER/maps/trunk-r2.jpg', max_side=1800, quality=85)
print('ok')
