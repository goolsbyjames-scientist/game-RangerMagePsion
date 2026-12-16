import sys
sys.path.insert(0, '/home/user/game-RangerMagePsion/maps')
from mapkit import Map, save_preview, ellipse

OUT = '/home/user/game-RangerMagePsion/GM-ONLY/maps/ridge-path'

# ---------------- 1. the path, as Pahk tells it (miles) ----------------
m = Map(6.4, 3.6, units="mi", ppu=300, grid=None,
        title="The earth-speakers' path",
        subtitle="From the Rain Steps down to the Drip-Fern's Low Fires, as Pahk tells it (25 Thaumast). Downhill is west. About 10 mi of trail, 5 as the bird flies.",
        north=0, panel=420)
m.ground("grass")
m.zone([(0, 0), (6.4, 0), (6.4, 3.6), (0, 3.6)], "#4f6b3a", name="the green")
# east: bare rock above the Steps
m.zone([(5.95, 0), (6.4, 0), (6.4, 3.6), (5.95, 3.6)], "rock", name="bare rock up to the summit ridge")
m.cliff([(5.95, 0.2), (5.95, 3.4)], side="right", depth=0.06, name="the Ridge's crest above the Steps")
# canopy bands
m.forest([(4.7, 0.0), (5.95, 0.0), (5.95, 3.6), (4.7, 3.6)], density=1.4, tree_r=0.035,
         name="Switchback Wood: steep fir and birch, some sky")
m.forest([(3.2, 0.0), (4.7, 0.0), (4.7, 3.6), (3.2, 3.6)], density=2.4, tree_r=0.05,
         name="Stream-wood: fig-giants 100-150 ft, closed canopy, dim green by day")
m.zone([(1.7, 0.0), (3.2, 0.0), (3.2, 3.6), (1.7, 3.6)], "#6f8f4a", name="Fern Slope: tree-fern and bamboo, more light")
m.forest([(1.7, 0.0), (3.2, 0.0), (3.2, 3.6), (1.7, 3.6)], density=0.9, tree_r=0.03,
         name="Fern Slope: tree-fern and bamboo, more light")
m.forest([(0.0, 0.0), (1.7, 0.0), (1.7, 3.6), (0.0, 3.6)], density=2.2, tree_r=0.05,
         name="Long Shoulder: fig-giants again, down to the clan's fires")
# the stream: off the falls below the Steps, down through the stream-wood, into a ravine on the Fern Slope
m.river([(5.62, 1.12), (5.3, 1.3), (4.9, 1.55), (4.55, 1.62), (4.2, 1.72), (3.85, 1.9),
         (3.5, 2.05), (3.2, 2.3), (2.8, 2.65), (2.3, 2.95), (1.8, 3.15), (1.3, 3.3), (0.6, 3.45), (0.0, 3.5)],
        width=0.035, name="the stream (the Tikka), from the falls below the Steps")
m.cliff([(3.15, 2.18), (2.75, 2.5), (2.25, 2.8), (1.75, 3.0)], side="right", depth=0.07,
        name="the stream drops into a fern-choked ravine (on your left going down)")
# the path
path = [(5.78, 1.55), (5.7, 1.6), (5.58, 1.7), (5.45, 1.62), (5.32, 1.74), (5.18, 1.66), (5.0, 1.72),
        (4.85, 1.66), (4.6, 1.58), (4.35, 1.66), (4.1, 1.76), (3.8, 1.86), (3.5, 1.95),
        (3.2, 2.0), (2.9, 1.95), (2.65, 2.05), (2.45, 1.95), (2.2, 2.05), (1.95, 1.98),
        (1.7, 2.1), (1.4, 2.2), (1.1, 2.4), (0.85, 2.6), (0.7, 2.85), (0.62, 3.05)]
m.road(path, width=0.02, material="dirt", name="the earth-speakers' path")
m.label("RAIN STEPS", (5.95, 1.35), style="small")
m.label("SWITCHBACK WOOD", (5.3, 0.45), style="district")
m.label("STREAM-WOOD", (3.95, 0.45), style="district")
m.label("FERN SLOPE", (2.45, 0.45), style="district")
m.label("LONG SHOULDER", (0.85, 0.45), style="district")
m.label("bare rock", (6.18, 0.6), style="small")
m.marker((5.8, 1.52), "The Rain Steps: six mossed shelves under the spring; you know this place (teleport). Tho-ruk's nets hang in the firs at the spring head")
m.marker((5.72, 1.62), "Ladder rock: ~100 yd below the Steps, a wet 10-ft face with cut holds")
m.marker((4.12, 1.73), "The hollow fig (Pahk's picture): ~2 mi of trail down, where the path runs beside the stream. Leans out over the water; hollow at the foot; buttress roots like walls; claw-scores 10 ft up; Tiki-mau's anklet lay in the litter between two roots, ~15 ft from the water")
m.marker((2.45, 1.95), "The Hand (Pahk's picture): ~5 mi of trail down, halfway; a rock overhang on the Fern Slope above the path. Where Ossa-kee wants the skin")
m.marker((0.62, 3.05), "The Low Fires: the Drip-Fern's camp on a terraced shoulder of fig-giants over the stream, ~10 mi of trail, ~5 as the bird flies. Pahk is there. No tall one welcome yet")
m.marker((3.72, 2.08), "Where the four sleep by day: 'the big figs by the stream' (Ossa-kee, through a bird's eyes). They move every few days; the hollow fig was one")
m.build(OUT, 'ridge-path', reveals={"all": []})
img = m.render_player([], sheet=True, fog=False)
img.save(OUT + '/ridge-path-player-open.png')
save_preview(OUT + '/ridge-path-player-open.png', '/home/user/game-RangerMagePsion/PLAYER/maps/ridge-path.jpg', max_side=2200, quality=86)

# ---------------- 2. the Hand, close up (feet) ----------------
h = Map(160, 120, units="ft", ppu=7, grid=10,
        title="The Hand",
        subtitle="The earth-speakers' overhang on the Fern Slope, from above, as Pahk remembers it. 10-ft grid. Downhill is west; the slope rises east.",
        north=0, panel=420)
h.ground("grass")
h.zone([(0, 0), (160, 0), (160, 120), (0, 120)], "#5f7d45", name="tree-fern slope")
h.forest([(0, 0), (70, 0), (70, 120), (0, 120)], density=1.6, tree_r=2.6, name="tree-fern and bamboo below the path")
# the rock: the slope steepens into a rock face east; the overhang juts west out of it
h.zone([(112, 0), (160, 0), (160, 90), (112, 90)], "rock", name="rock face rising ~30 ft above the Hand")
h.cliff([(112, 90), (160, 90)], side="left", depth=3, name="foot of the rock")
h.zone([(84, 38), (96, 32), (110, 30), (112, 30), (112, 80), (110, 80), (96, 78), (84, 72)], "#8a7a62",
       name="dry floor under the overhang (old ash, dust)")
h.cliff([(112, 28), (112, 82)], side="right", depth=3, name="back of the overhang: rock wall")
h.cliff([(84, 38), (82, 48), (81, 56), (82, 64), (84, 72)], side="right", depth=2.5,
        name="the lip: edge of the rock roof, ~10 ft overhead")
h.zone(ellipse(94, 56, 3.2, 3.2), "#2b2420", name="fire-ring: blackened stones")
# the path below
h.label("the path from the Steps (uphill, east)", (140, 114), style="small")
h.road([(160, 108), (130, 104), (100, 98), (75, 92), (60, 80), (52, 60), (50, 40), (40, 20), (25, 0)],
       width=3, material="dirt", name="the path down")
h.tree((70, 22), r=7, name="young fig (Pahk's party slept tied in it)")
h.tree((60, 30), r=6, name="young fig")
h.tree((72, 88), r=4, name="birch")
h.label("ROCK FACE", (136, 56), style="district")
h.label("under the roof", (98, 44), style="small")
h.marker((94, 56), "Fire-ring: blackened stones under the overhang, earth-speakers' camp at the turning of the rains")
h.marker((97, 64), "Your arrival point (Pahk's picture): under the overhang, by the ring")
h.marker((83, 56), "The lip: the rock roof's edge, ~10 ft up; the roof slopes down to ~3 ft at the back wall, ~25 ft in")
h.marker((66, 26), "Two young figs, ~40 ft, trunks a halfling's arm-span: the seven slept tied in them on the 24th")
h.marker((53, 62), "The path down the Fern Slope passes ~10 yd below the mouth")
h.build(OUT, 'hand', reveals={"all": []})
img = h.render_player([], sheet=True, fog=False)
img.save(OUT + '/hand-player-open.png')
print('ok')
