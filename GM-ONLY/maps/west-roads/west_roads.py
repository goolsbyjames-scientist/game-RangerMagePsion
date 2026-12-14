import sys
sys.path.insert(0, '/home/user/game-RangerMagePsion/maps')
from mapkit import Map, ellipse

E0, N0 = -15.2, 4.5
def P(e, n):
    return (round(e - E0, 3), round(N0 - n, 3))

m = Map(15.8, 8.5, units="mi", ppu=110,
        title="West of Nibenay: the roads to the forest edge",
        subtitle="The West Gate, the Belt road, the Phum Chong trail and the depot spur, as Savia knows them on 5 Thaumast",
        north=0, panel=360)
m.ground("sand")

# the Verdant Belt: scrubby green land south of the forest
m.zone([P(-15.2, 1.2), P(-4.5, 1.6), P(-0.9, 1.2), P(-0.9, -3.2), P(-6.0, -3.4),
        P(-9.0, -3.6), P(-12.0, -2.6), P(-15.2, -2.2)], "grass", name="Verdant Belt")

# the Crescent Forest across the north
forest = [P(-15.2, 4.5), P(-3.2, 4.5), P(-3.4, 2.4), P(-5.0, 1.6), P(-7.0, 1.4),
          P(-9.0, 1.3), P(-10.8, 1.7), P(-11.5, 1.75), P(-12.2, 1.0), P(-13.0, 0.95),
          P(-13.5, 0.2), P(-14.2, 0.0), P(-15.2, -0.3)]
m.forest(forest, name="Crescent Forest")

# the disputed strip (Nibenay and Gulg), south-west
m.zone([P(-15.2, -2.3), P(-12.3, -1.5), P(-10.6, -4.0), P(-15.2, -4.0)], "#c9a27a",
       name="disputed strip")

# estate fields
m.field([P(-13.2, 0.85), P(-12.6, 0.85), P(-12.6, 0.35), P(-13.2, 0.35)], angle=0, name="Khem fields")
m.field([P(-12.4, 1.45), P(-11.3, 1.2), P(-11.6, 0.5), P(-12.5, 0.55)], angle=90, name="Varreth fields")
m.field([P(-7.6, -1.6), P(-6.7, -1.6), P(-6.7, -2.2), P(-7.6, -2.2)], angle=0, name="Chhay fields")

# the city's west wall and the West Gate
wall_pts = [P(-0.35, 3.0), P(-0.7, 1.5), P(-0.75, 0.3), P(-0.6, -0.2), P(-0.65, -1.5), P(-0.4, -3.4)]
m.zone([P(-0.35, 3.0), P(0.6, 3.0), P(0.6, -3.4), P(-0.4, -3.4), P(-0.65, -1.5),
        P(-0.6, -0.2), P(-0.75, 0.3), P(-0.7, 1.5)], "paved", name="Nibenay")
w = m.wall(wall_pts, thickness=0.07, towers=None, name="city wall")
m.gate(P(-0.6, -0.2), width=0.16, wall=w, name="West Gate")

# roads
belt = [P(-15.2, -1.7), P(-13.4, -0.4), P(-12.7, 0.25), P(-12.0, 0.7), P(-11.4, 1.0),
        P(-10.8, 2.0), P(-8.5, 2.3), P(-6.0, 1.8), P(-3.5, 0.9), P(-1.5, 0.1), P(-0.6, -0.2)]
m.road(belt, width=0.07, name="the Belt road", label=P(-7.2, 2.15))
chong = [P(-0.6, -0.2), P(-2.8, -1.2), P(-5.0, -2.1), P(-7.15, -1.9), P(-8.95, -2.7),
         P(-10.4, -3.4), P(-11.4, -4.0)]
m.road(chong, width=0.06, name="the Phum Chong trail", label=P(-3.9, -1.65))
spur = [P(-7.15, -1.9), P(-8.8, -1.15), P(-10.5, -0.6), P(-12.2, -0.3), P(-13.65, -0.05)]
m.road(spur, width=0.045, name="the depot spur", label=P(-9.6, -0.85))
track = [P(-13.65, -0.05), P(-12.9, 0.6), P(-11.8, 1.4)]
m.road(track, width=0.035, name="field track")

# sites, in the order she knows them
m.marker(P(-11.8, 1.4), "Chamkar Varreth: home")
m.marker(P(-12.9, 0.6), "Red Furrow (House Khem)")
m.marker(P(-13.65, -0.05), "Forest-edge depot (Earth's timber; a Fire post)")
m.marker(P(-10.5, -0.6), "Tesh's Rest: free hold and water stop on the spur")
m.marker(P(-7.15, -1.9), "Chamkar Loeu (House Chhay): walled estate, caravan stop")
m.marker(P(-8.95, -2.7), "Phum Chong: walled village")
m.marker(P(-0.6, -0.2), "The West Gate (Imra's post)", label_at=P(-1.3, -0.7))

m.label("NIBENAY", P(-0.1, 1.6), style="district", angle=90)
m.label("CRESCENT FOREST", P(-9.5, 3.4), style="title")
m.label("the Verdant Belt", P(-4.5, -0.6), style="normal")
m.label("disputed strip (Nibenay / Gulg)", P(-13.4, -3.2), style="normal")
m.label("Belt road to Gulg, ~28 mi", P(-14.0, -1.0), style="normal")
m.label("to Gulg and Ombasi", P(-11.6, -3.7), style="normal")
m.label("West Gate to Tesh's Rest: ~12 mi (trail, then the spur)", P(-4.6, -2.9), style="normal")
m.label("West Gate to Chamkar Varreth: ~13 mi (Belt road)", P(-6.0, 2.85), style="normal")
m.label("depot to Tesh's Rest: 3 mi", P(-12.1, -0.95), style="normal")

out = '/home/user/game-RangerMagePsion/GM-ONLY/maps/west-roads'
res = m.build(out, 'west-roads', reveals={"all": []})
img = m.render_player([], sheet=True, fog=False)
img.save(out + '/west-roads-player-open.png')
from mapkit import save_preview
save_preview(out + '/west-roads-player-open.png', '/home/user/game-RangerMagePsion/PLAYER/maps/west-roads.jpg', max_side=1800, quality=85)
print('ok')
