import sys
sys.path.insert(0, '/home/user/game-RangerMagePsion/maps')
from mapkit import Map, ellipse, save_preview

E0, N0 = -21.5, 4.6
def P(e, n):
    return (round(e - E0, 3), round(N0 - n, 3))

m = Map(12.0, 8.1, units="mi", ppu=110,
        title="West of the depot",
        subtitle="Home, the depot, Thornwell, and where Joss says the old exchange is, as Savia knows them on 10 Thaumast",
        north=0, panel=360)
m.ground("sand")
m.zone([P(-21.5, 0.2), P(-9.5, 0.6), P(-9.5, -3.5), P(-21.5, -3.5)], "grass", name="Verdant Belt")
forest = [P(-21.5, 4.6), P(-9.5, 4.6), P(-9.5, 1.3), P(-10.8, 1.7), P(-11.5, 1.75),
          P(-12.2, 1.0), P(-13.0, 0.95), P(-13.5, 0.2), P(-14.2, 0.0), P(-15.2, -0.3),
          P(-16.5, -0.45), P(-18.0, -0.3), P(-19.5, -0.7), P(-21.5, -1.0)]
m.forest(forest, name="Crescent Forest")
m.forest([P(-21.5, -1.4), P(-19.2, -1.6), P(-17.8, -2.5), P(-17.3, -3.5), P(-21.5, -3.5)], name="Crescent Forest (south-west)")
m.zone([P(-17.6, -2.7), P(-15.2, -2.3), P(-12.3, -1.5), P(-10.6, -3.5),
        P(-17.1, -3.5)], "#c9a27a", name="disputed strip")
m.field([P(-13.2, 0.85), P(-12.6, 0.85), P(-12.6, 0.35), P(-13.2, 0.35)], angle=0, name="Khem fields")
m.field([P(-12.4, 1.45), P(-11.3, 1.2), P(-11.6, 0.5), P(-12.5, 0.55)], angle=90, name="Varreth fields")

belt = [P(-17.6, -3.5), P(-15.2, -1.7), P(-13.4, -0.4), P(-12.7, 0.25), P(-12.0, 0.7),
        P(-11.4, 1.0), P(-10.8, 2.0), P(-9.5, 2.2)]
m.road(belt, width=0.07, name="the Belt road")
spur = [P(-9.5, -0.75), P(-10.5, -0.6), P(-12.2, -0.3), P(-13.65, -0.05)]
m.road(spur, width=0.045, name="the depot spur")
m.road([P(-13.65, -0.05), P(-12.9, 0.6), P(-11.8, 1.4)], width=0.035, name="field track")

m.district(ellipse(*P(-18.0, -0.5), 1.7, 1.1), name="?", label=False)

m.marker(P(-11.8, 1.4), "Chamkar Varreth: home")
m.marker(P(-12.9, 0.6), "Red Furrow (House Khem)")
m.marker(P(-13.65, -0.05), "Forest-edge depot: where the kirre broke its crate; the hunt starts here")
m.marker(P(-10.5, -0.6), "Tesh's Rest")
m.marker(P(-13.65, 4.05), "Rootfall Ravine (Khelvash's company)")
m.marker(P(-15.0, 0.25), "Thornwell: Phirun's camp (Doran's), a free camp behind a thorn hedge")
m.marker(P(-14.7, -0.25), "Where Tauk lost the kirre's trail on rock, a mile W of the depot (Rhiv)")
m.marker(P(-18.0, -0.5), "The old exchange, somewhere in the dashed ring: Joss's word only (forest edge, about half a day W of the depot, toward the Gulg road). Not seen.")

m.label("CRESCENT FOREST", P(-17.5, 2.6), style="title")
m.label("the Verdant Belt", P(-11.0, -1.4), style="normal")
m.label("disputed strip (Nibenay / Gulg)", P(-14.6, -3.0), style="normal")
m.label("Belt road to Gulg", P(-16.4, -1.6), style="normal")
m.label("the kirre went W: 'past the western ravines' (Rhiv)", P(-19.6, 0.9), style="normal")
m.label("to the West Gate, ~13 mi", P(-10.2, 2.5), style="normal")
m.label("home to the depot: ~2.5 mi", P(-12.4, -0.75), style="normal")
m.label("depot to the ring: ~4-5 mi", P(-16.0, 0.25), style="normal")

out = '/home/user/game-RangerMagePsion/GM-ONLY/maps/west-of-depot'
m.build(out, 'west-of-depot', reveals={"all": []})
img = m.render_player([], sheet=True, fog=False)
img.save(out + '/west-of-depot-player-open.png')
save_preview(out + '/west-of-depot-player-open.png', '/home/user/game-RangerMagePsion/PLAYER/maps/west-of-depot.jpg', max_side=1800, quality=85)
print('ok')
