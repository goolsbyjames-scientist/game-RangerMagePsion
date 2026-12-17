# MAPS

⛔ GM only. Renders copied from the atlas in James's `supplements`
repository (`athas-atlas/`), by `bash tools/get-supplement.sh maps`, which
copies the ones `game.conf` lists and writes `SOURCE.md` here. A cloud
session can't see the library, so the copies live here. Never edit a
render: changes to the city made in play go in `world.md`. The player's copy
of the city map in `PLAYER/maps/` is made from the city render by hand.

| File | What | Who may see it |
|---|---|---|
| `nibenay-present.png` | the city and its country today: districts by status, walls, gates, the High Road, temples, the outer ruins, walled farm compounds, rice fields, templar patrol routes, watch posts, the Burning Water. 0.5-mile scale bar | also on the player's side as `PLAYER/maps/nibenay-city.jpg` (and `-small.jpg` for the phone): everything on it is common knowledge or marked as rumour |
| `nibenay-arena-map_y0.png` | the Arena district at street scale: the sunken arena (floor 30 ft below the street), the King's Box, the Gate of the Living and the Beast Gate, the square on the South Gate road, the Naggaramakam's south wall, the king's tunnel | GM only until he goes there |
| `nibenay-arena-section_y0.png` | west-to-east cut through the arena: rubble of each age, pens and lifts under the floor, the old gate passage now a tunnel | GM only |
| `nibenay-region-day.png` | 50 x 50 miles round the palace: terrain by movement cost (DS-RULES p.88), old shorelines, ruins by age and kind (unnamed), today's walled places, trails to Gulg (DS-IT p.73), the disputed strip (DS-IT-NIB p.23), patrols, the one-day reach on foot. Data: the atlas's `out/nibenay/region_day.json` | GM only (ruin ages and kinds are not common knowledge) |
| `nibenay-region-five-day.png` | 120 x 120 miles: Gulg, the Road of Roshott, the Blackspine, the Mekillots, Salt View, the forts, the silt; five-day reach on foot and by kank | GM only |

**Reading the city map.** A district's status is its zone (table rules §6,
the dying cities): held, failing, dead, taken, and yards. The atlas's
district list (supplements 88bcf73):

- **Held:** Noble Houses, Naggaramakam, Snake Tower, Spear Court, Sage's Square, Westgate, Mekillot Yards, Garden Market, Garden Side, West Shore, East Shore, the Hill (a crowded rock, every house at least five storeys; the Sky Singers camp at its foot in the cool season), the Arena.
- **Failing:** Browside, Smelters' Bench, Dyers' Run.
- **Dead:** Gravewater, the Kilns, Burnt Yards, Shuttered Houses, Outer Yards, Panside, the Crown Ruins.
- **Taken:** the Shallows, Dry Vaults, the Ash.
- **Yards:** the Pyre Yards, the Wheel Walk, the Ditch Walk, the Bridge Yards, the Sand Corrals, Singers' Field.

Off the map's edge: the roads to Gulg (west, about 28 miles), to the
Blackspine Gap and Raam (north-east), and the scrub south-east.

## Placed in this game

Each module's spot on the renders, as it is placed (pixel or mile
coordinates, and the module code).

- **House Varreth** (the family seat): about (-11.8, +1.4) mi on
  `nibenay-region-day.png`, an hour's walk E of Red Furrow, at the forest's
  edge.
- **M01** Tesh's Rest: about (-10.5, -0.6) mi, px (581, 1135) on
  `nibenay-region-day.png`; dry scrub S of the forest edge, 3 mi E of the
  depot (RG09), 3½ mi W of Chamkar Loeu (RG04). Not drawn (minor hold).
- **M02** Seventh Court: about px (2920, 1240) on `nibenay-present.png`,
  W edge of the Burnt Yards, between the Hill and the Burnt Yards, S of the
  Tombs of the Fallen Houses; 20–40 min from Mekillot Yards by the Mekillot
  Gate.
- **M03** hunt: camp C about (-20, -2) mi, px (201, 1191) on
  `nibenay-region-day.png`; the ravine at (-21.5, -1.5) is Losthome's east
  edge; roadhead RG09 (-13.65, -0.05); muster at the Arena provisioning
  yard on the arena map.
- **M05** Rootfall Ravine: about (-13.2, +4.05) mi, px (473, 949) on
  `nibenay-region-day.png`: the Green Age walled ruin at the Windbreak
  foot, deepest Crescent Forest; 4.1 mi N of the depot (RG09), ~7 trail
  miles. Seep from the mountain wall; ravine N to S.
- **M04** Red Furrow: about (-12.9, +0.6) mi on `nibenay-region-day.png`,
  ~1 mi NE of the depot (RG09); the den ~0.6 mi N into the forest (the render puts the forest N of the estates; fixed s1). Player maps: `PLAYER/maps/red-furrow.jpg`, `forest-edge.jpg`.
- **M08** the Split-Fig: about (-23.4, -7.0) mi on `nibenay-region-five-day.png` (px 733, 1447), ~5 mi NNE of Gulg (~(-26.3,-11.6)); Losthome's range (-18.5,-2.0) (moved s10 from s9's (-27.5,-5.5), James's library update).
- **M09** leg 1 (s9): the strip of forest between Gulg's groves and the Windbreak's badland foot (E −28 to −29); the Hanging Wood ~(-28.4,-11.8), ~2 mi W of the Mopti Wall; the Broken Trunk ~(-28.0,-16.8) (px 641, 1643) where the forest ends on the Verdant Belt; Orrash's spring 200 yd S of it. Legs 2–5 WNW off the render (M07 route).
- **ridge-path/** (s10): the earth-speakers' path from the Rain Steps to the Low Fires (miles) and the Hand close-up with a side view; player copies PLAYER/maps/ridge-path.jpg, PLAYER/maps/the-hand.jpg. Player knowledge only (lie-ups unmarked).
- **Hanging Wood / Gulg / the slate's mark (s10, 27 Th)**: player map PLAYER/maps/gulg-losthome.jpg (script GM-ONLY/maps/hanging-wood/, from the atlas render as atlas-west). The slate's ring is centred on Losthome's range (-18.5,-2.0), r 3.6 mi; forest-south-end.jpg's Tsik arrow redrawn NE (s10).
