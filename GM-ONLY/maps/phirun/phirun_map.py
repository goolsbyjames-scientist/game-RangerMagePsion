import sys
sys.path.insert(0, '/home/user/game-RangerMagePsion/maps')
from mapkit import Map, save_preview

# same frame as west_roads.py: (east, north) in miles from Nibenay's centre
E0, N0 = -15.6, 5.2
def P(e, n):
    return (round(e - E0, 3), round(N0 - n, 3))

m = Map(4.6, 5.9, units="mi", ppu=150,
        title="North of the depot: Phirun's telling",
        subtitle="The forest north of the depot, as Phirun scratched it for Savia on 6 Thaumast. Nothing past his camp is known.",
        north=0, panel=380)
m.ground("sand")
m.zone([P(-15.6, 1.2), P(-11.0, 1.6), P(-11.0, -0.7), P(-15.6, -0.7)], "grass", name="Verdant Belt")
forest = [P(-15.6, 4.6), P(-11.0, 4.6), P(-11.0, 1.9), P(-11.5, 1.75), P(-12.2, 1.0),
          P(-13.0, 0.95), P(-13.5, 0.2), P(-14.2, 0.0), P(-15.6, -0.35)]
m.forest(forest, name="Crescent Forest")
m.zone([P(-15.6, 5.2), P(-11.0, 5.2), P(-11.0, 4.6), P(-15.6, 4.6)], "#9c8a74", name="mountain wall")
m.cliff([P(-15.6, 4.6), P(-11.0, 4.6)], side="right")

m.field([P(-13.2, 0.85), P(-12.6, 0.85), P(-12.6, 0.35), P(-13.2, 0.35)], angle=0, name="Khem fields")
m.field([P(-12.4, 1.45), P(-11.3, 1.2), P(-11.6, 0.5), P(-12.5, 0.55)], angle=90, name="Varreth fields")

m.road([P(-15.6, -0.35), P(-13.65, -0.05)], width=0.05, name="Belt road", label=False)
m.road([P(-13.65, -0.05), P(-11.0, -0.45)], width=0.045, name="depot spur", label=False)
m.road([P(-13.65, -0.05), P(-12.9, 0.6), P(-11.8, 1.4)], width=0.035, name="field track")
hunters = [P(-13.65, -0.05), P(-13.75, 0.6), P(-13.95, 1.2), P(-13.9, 1.7), P(-13.75, 2.15)]
m.road(hunters, width=0.025, name="hunters' path (Phirun)", label=False)

m.marker(P(-11.8, 1.4), "Chamkar Varreth: home")
m.marker(P(-12.9, 0.6), "Red Furrow (House Khem)")
m.marker(P(-13.65, -0.05), "Forest-edge depot (Phirun is here)")
m.marker(P(-12.95, 1.35), "The bank-digger's den and the tembo crest")
m.marker(P(-13.75, 2.15), "Phirun's camp: a seep under big hardwoods, ~3 mi by the path. Hit 2 Thaumast")
m.arrow(P(-13.7, 2.35), P(-13.5, 3.7), width=3.0, head=14.0, dashed=True)
m.label("taken north, uphill (Phirun heard them go)", P(-13.0, 3.1), style="normal")
m.label("? unknown ground ?", P(-13.4, 4.1), style="normal")
m.label("CRESCENT FOREST", P(-14.6, 3.3), style="title")
m.label("Windbreak Mountains: the forest runs up to the wall", P(-13.3, 4.9), style="normal")
m.label("depot to the wall: about 4.5 mi", P(-14.9, 0.7), style="small")

out = '/home/user/game-RangerMagePsion/GM-ONLY/maps/phirun'
m.build(out, 'phirun', reveals={"all": []})
img = m.render_player([], sheet=True, fog=False)
img.save(out + '/phirun-player-open.png')
save_preview(out + '/phirun-player-open.png', '/home/user/game-RangerMagePsion/PLAYER/maps/north-of-depot.jpg', max_side=1800, quality=85)
print('ok')
