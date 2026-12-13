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
