import sys
sys.path.insert(0, '/home/user/game-RangerMagePsion/maps')
from mapkit import Map, save_preview

E0, N0 = -42.0, 6.5
def P(e, n):
    return (round(e - E0, 3), round(N0 - n, 3))

m = Map(45.5, 20.5, units="mi", ppu=38,
        title="Nibenay to Gulg: the forest's south end",
        subtitle="As Savia knows it on 21 Thaumast. Distances from her walks and road talk; edges are rough.",
        north=0, panel=360)
m.ground("sand")
belt = [P(-17.3, -3.5), P(-17.8, -2.5), P(-17.1, -1.8), P(-17.4, -1.05), P(-16.5, -0.45),
        P(-15.2, -0.3), P(-14.2, 0.0), P(-13.5, 0.2), P(-13.0, 0.95), P(-12.2, 1.0),
        P(-11.5, 1.75), P(-10.8, 1.7), P(-9.5, 1.3), P(-5.0, 1.6), P(-3.4, 2.4), P(-3.2, 4.5),
        P(-3.0, 6.5), P(3.5, 6.5), P(3.5, -14.0), P(-22.0, -14.0), P(-21.0, -9.0), P(-19.0, -6.0)]
m.zone(belt, "grass", name="Verdant Belt")
forest = [P(-42.0, 6.5), P(-3.0, 6.5), P(-3.2, 4.5), P(-3.4, 2.4), P(-5.0, 1.6), P(-9.5, 1.3),
          P(-10.8, 1.7), P(-11.5, 1.75), P(-12.2, 1.0), P(-13.0, 0.95), P(-13.5, 0.2),
          P(-14.2, 0.0), P(-15.2, -0.3), P(-16.5, -0.45), P(-17.4, -1.05), P(-17.1, -1.8),
          P(-17.8, -2.5), P(-17.3, -3.5), P(-19.0, -6.0), P(-21.0, -9.0), P(-22.0, -14.0),
          P(-42.0, -14.0)]
m.forest(forest, density=0.6, name="Crescent Forest")
m.zone([P(-17.6, -2.7), P(-15.2, -2.3), P(-12.3, -1.5), P(-10.6, -3.5), P(-13.5, -7.5),
        P(-18.5, -6.0)], "#c9a27a", name="disputed strip")
m.zone([P(-0.7, 3.0), P(3.5, 3.0), P(3.5, -3.4), P(-0.4, -3.4)], "#b9a48c", name="Nibenay")

m.road([P(-0.6, -0.2), P(-4.0, 1.0), P(-8.0, 2.0), P(-9.5, 2.2), P(-10.8, 2.0), P(-11.4, 1.0),
        P(-12.0, 0.7), P(-12.7, 0.25), P(-13.4, -0.4), P(-15.2, -1.7), P(-17.6, -3.5),
        P(-21.0, -7.0), P(-24.5, -9.8), P(-26.8, -11.1)], width=0.12, name="the Belt road")
m.road([P(-0.6, -0.2), P(-2.8, -1.2), P(-5.0, -2.1), P(-7.15, -1.9), P(-8.95, -2.7)],
       width=0.08, name="the Phum Chong trail")
m.road([P(-7.15, -1.9), P(-8.8, -1.15), P(-10.5, -0.6), P(-12.2, -0.3), P(-13.65, -0.05)],
       width=0.08, name="the depot spur")
m.road([P(-21.5, -0.75), P(-18.0, -0.7), P(-15.6, -0.55)], width=0.06, name="old haul road")

m.marker(P(-0.6, -0.2), "The West Gate", number=1)
m.marker(P(-11.8, 1.4), "Chamkar Varreth: home", number=2)
m.marker(P(-12.9, 0.6), "Red Furrow (House Khem)", number=3)
m.marker(P(-13.65, -0.05), "Forest-edge depot (Earth's timber, a Fire post): where the kirre broke out", number=4)
m.marker(P(-10.5, -0.6), "Tesh's Rest", number=5)
m.marker(P(-7.15, -1.9), "Chamkar Loeu (House Chhay)", number=6)
m.marker(P(-8.95, -2.7), "Phum Chong: last walled Nibenese village toward Gulg", number=7)
m.marker(P(-15.0, 0.25), "Thornwell free camp: the last Nibenese hands in the forest", number=8)
m.marker(P(-13.65, 4.05), "Rootfall Ravine (Khelvash's company)", number=9)
m.marker(P(-18.0, -0.5), "The old exchange (Hadesh drowned, 12 Th)", number=10)
m.marker(P(-18.0, 0.5), "Rock spur: Hroo-ka's band killed (12 Th); Thornwell's stakes", number=11)
m.marker(P(-20.0, -1.25), "Ketha's pool (the kirre's grave; five judaga dead, 14 Th)", number=12)
m.marker(P(-36.0, -1.25), "The Split-Fig (peace sworn 21 Th; the road leaves here 26 Th)", number=13)
m.marker(P(-26.8, -11.1), "GULG", number=14)

m.label("NIBENAY", P(1.4, 0.6), style="title")
m.label("CRESCENT FOREST", P(-27.0, 4.6), style="title")
m.label("the Windbreak: the mountain wall, north", P(-13.0, 6.0), style="normal")
m.label("the Verdant Belt", P(-6.0, -6.0), style="normal")
m.label("disputed strip (both cities claim it)", P(-14.5, -5.0), style="normal")
m.label("GULG'S SIDE: the oba's hunting ground", P(-28.0, -4.5), style="title")
m.label("Nibenay's reach ends about here", P(-15.0, 2.2), style="normal")
m.label("West Gate to home ~13 mi", P(-6.0, 2.6), style="normal")
m.label("home to depot ~2.5 mi", P(-10.6, 0.3), style="normal")
m.label("depot to exchange ~4.5 mi", P(-16.0, 1.2), style="normal")
m.label("exchange to pool ~2 mi", P(-20.2, -0.1), style="normal")
m.label("pool to the Split-Fig ~16 mi, deep wood", P(-28.0, -0.5), style="normal")
m.label("Gulg: ~29 mi WSW of the palace, ~12 mi from the pool", P(-27.0, -12.9), style="normal")
m.label("Tsik: 'the others, a day west'", P(-39.0, 1.2), style="normal")
m.arrow(P(-36.6, -0.6), P(-41.6, -0.6), dashed=True)
m.label("Tiila's road: SW, past Gulg's groves on their west", P(-35.5, -9.0), style="normal")
m.arrow(P(-36.3, -2.2), P(-39.5, -12.5), dashed=True)

out = '/home/user/game-RangerMagePsion/GM-ONLY/maps/west-to-gulg'
m.build(out, 'west-to-gulg', reveals={"all": []})
img = m.render_player([], sheet=True, fog=False)
img.save(out + '/west-to-gulg-player-open.png')
save_preview(out + '/west-to-gulg-player-open.png', '/home/user/game-RangerMagePsion/PLAYER/maps/west-to-gulg.jpg', max_side=2000, quality=85)
print('ok')
