import sys
sys.path.insert(0, '/home/user/game-RangerMagePsion/maps')
from mapkit import Map, save_preview

m = Map(240, 200, units="ft", ppu=6, grid=10,
        title="The rock spur: what Savia can see",
        subtitle="~17:25, 12 Thaumast, from the fern 60 ft S. 10-ft grid. North up. Light air from the W.",
        north=0, panel=380)
m.ground("grass")
m.forest([(0, 0), (240, 0), (240, 200), (0, 200)], density=0.35, tree_r=6)
# the outcrop: main mass N, a shoulder running SE
rock = [(60, 30), (110, 18), (150, 35), (165, 70), (178, 100), (172, 128), (150, 120), (138, 92), (120, 86), (80, 88), (58, 70)]
m.zone(rock, "rock", name="granite outcrop, ~30 ft high")
m.zone([(78, 88), (122, 87), (118, 98), (82, 99)], "#6f675c", name="overhang (shade, rock roof)")
m.pit((100, 102), r=3, name="small fire")
m.zone([(175, 60), (215, 55), (225, 120), (190, 140), (172, 128), (178, 100)], "#c9c2a0", name="behind the E shoulder: can't see from the S")
m.road([(100, 106), (102, 150), (98, 200)], width=3, name="the watcher's trail S (to the exchange, ~1 mi)")
m.marker((112, 52), "The outcrop: sheer on the S and W, broken and climbable on the N")
m.marker((100, 94), "Overhang and fire: three halflings, Hroo-ka among them")
m.marker((160, 108), "The E shoulder: a rib of rock running SE, ~15 ft high")
m.marker((200, 95), "Behind the shoulder: voices, more than one (unseen)")
m.marker((98, 190), "Trail S to the exchange")
for p in [(94, 104), (104, 106), (99, 97)]:
    m.point(p, symbol="triangle", name="halfling", label=False, size=7)
m.point((96, 162), symbol="star", name="Savia (tembo, invisible)", size=9)
m.arrow((15, 150), (55, 150), name="wind from the W")

out = '/home/user/game-RangerMagePsion/GM-ONLY/maps/spur'
m.build(out, 'spur', reveals={"all": []})
img = m.render_player([], sheet=True, fog=False)
img.save(out + '/spur-open.png')
save_preview(out + '/spur-open.png', '/home/user/game-RangerMagePsion/PLAYER/maps/rock-spur.jpg', max_side=1800, quality=85)
print('ok')
