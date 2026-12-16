import sys
sys.path.insert(0, '/home/user/game-RangerMagePsion/maps')
from mapkit import Map, save_preview, ellipse

m = Map(400, 320, units="ft", ppu=5, grid=10,
        title="The Rain Steps",
        subtitle="East edge of the Forest Ridge, as Savia sees it at dusk, 23 Thaumast. 10-ft grid. Downhill is west.",
        north=0, panel=400)
m.ground("grass")
# the green: fir, birch, rhododendron, bamboo everywhere below the rock
m.zone([(0, 0), (310, 0), (310, 320), (0, 320)], "#4f6b3a", name="jungle floor, moss on black soil")
m.forest([(0, 0), (310, 0), (310, 320), (0, 320)], density=2.6, tree_r=4.5,
         name="fir and birch jungle, rhododendron and bamboo under it")
# north: the ravine
m.zone([(96, 44), (140, 38), (220, 34), (300, 30), (300, 96), (240, 98), (170, 95), (110, 96), (98, 74)], "#3d4636",
       name="the ravine: wet rock and fern ~60 ft below the edge")
m.zone([(110, 96), (300, 96), (300, 116), (240, 119), (180, 121), (120, 118)], "#7d9b4e",
       name="mountain bamboo and rhododendron, hiding the ravine edge")
m.forest([(110, 96), (300, 96), (300, 116), (240, 119), (180, 121), (120, 118)], density=3.0, tree_r=2.5,
         name="mountain bamboo and rhododendron, hiding the ravine edge")
m.cliff([(110, 96), (200, 97), (300, 96)], side="left", depth=7, name="ravine edge, sheer")
m.river([(400, 46), (330, 52), (260, 60), (200, 68), (152, 76)], width=6, name="stream off the summit")
m.river([(152, 76), (110, 92), (60, 116), (0, 140)], width=6, name="the stream below the falls")
m.cliff([(146, 62), (156, 90)], side="right", depth=9, name="the falls")
# east: bare rock to the summit
m.zone([(300, 0), (400, 0), (400, 320), (300, 320)], "rock", name="bare rock climbing to the summit ridge")
m.cliff([(300, 112), (300, 150), (300, 194)], side="right", depth=8, name="the lip: rock face ~30 ft")
# the six shelves, mossed rock, stepping down west
shelves = [(270, 300, 118, 188), (252, 270, 122, 186), (234, 252, 126, 184),
           (216, 234, 130, 182), (198, 216, 132, 180), (180, 198, 134, 178)]
for i, (x0, x1, y0, y1) in enumerate(shelves):
    m.zone([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], "#7f9466", name=f"shelf {i+1}, mossed rock")
    m.cliff([(x0, y0), (x0, y1)], side="right", depth=4, name=f"drop {4 + (i % 3) * 2} ft")
# the spring and its pool
m.water(ellipse(289, 152, 7, 5), name="spring pool")
m.river([(300, 150), (292, 151)], width=2, name="the spring falling in threads")
m.river([(283, 153), (262, 156), (240, 158), (218, 159), (200, 161), (182, 163),
         (166, 150), (158, 128), (152, 104), (150, 80)], width=2.5, name="the rill")
# the split boulder
m.zone([(282, 122), (290, 120), (292, 130), (284, 132)], "#8C8478", name="split boulder, W half")
m.zone([(292, 120), (298, 121), (298, 131), (293, 130)], "#8C8478", name="split boulder, E half")
# the earth-speakers' path down
m.road([(180, 160), (168, 172), (148, 184), (128, 196), (150, 210), (120, 224), (140, 238),
        (106, 250), (98, 262), (90, 274), (70, 288), (50, 304), (30, 320)],
       width=3, material="dirt", name="earth-speakers' path down")
m.cliff([(84, 262), (110, 262)], side="right", depth=6, name="ladder rock, ~10 ft")
m.label("THE GREEN falls away west like a sea; mist rising", (70, 170), style="district")
m.label("two days down to the clans (Tiila's song)", (70, 186), style="small")
m.label("to the summit ridge, ~600 ft up", (352, 250), style="small")
m.label("BARE ROCK", (352, 150), style="district")
m.label("RAVINE, ~60 ft down: wet rock and fern", (230, 80), style="district")
m.label("bamboo screen: the edge is hidden", (230, 109), style="small")
m.label("THE RAIN STEPS", (240, 196), style="district")

m.marker((282, 165), "You: arrived 18:27, invisible, on the top step")
m.marker((290, 126), "Split boulder: spiral and open hand under moss; old woven offerings rotted to grey (months old). No feet in the moss for months")
m.marker((289, 152), "Spring: falls in threads off the lip into a knee-deep pool; cold and sweet")
m.marker((240, 175), "The Steps: six mossed shelves, drops of 4-8 ft with old cut toe-holds; slick")
m.marker((225, 140), "A bright green tree-snake coiled in the moss of shelf 4")
m.marker((200, 106), "The bamboo hides the ravine edge: a sheer drop ~60 ft. You can step off it before you see it")
m.marker((150, 72), "The falls: the stream goes over ~150 ft into the green")
m.marker((150, 200), "Earth-speakers' path: halfling-wide, steep switchbacks on black soil and moss, roots for hands")
m.marker((97, 262), "Ladder rock: a 10-ft face with cut holds, wet")

out = '/home/user/game-RangerMagePsion/GM-ONLY/maps/rain-steps'
m.build(out, 'rain-steps', reveals={"all": []})
img = m.render_player([], sheet=True, fog=False)
img.save(out + '/rain-steps-player-open.png')
save_preview(out + '/rain-steps-player-open.png', '/home/user/game-RangerMagePsion/PLAYER/maps/rain-steps.jpg', max_side=2000, quality=86)
print('ok')
