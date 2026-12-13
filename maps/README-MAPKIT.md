# mapkit — framework maps

`maps/mapkit.py` draws **framework maps**: schematic but accurate maps of a
city, a district, a building interior or a stretch of countryside. It is one
Python module, needs only Pillow, and gives the same bytes every time it runs.

A framework map is not the finished picture. It is the *skeleton* that three
other things hang on:

```
 scene script (Python: m.wall(...), m.building(...), m.marker(...))
        |
        |  m.build(out_dir, name, reveals={...})
        v
 <name>-layout.png      flat colours, NO text  ---->  AI image generator  ---->  artwork
 <name>-gm.png          parchment sheet, everything labelled   (the GM's own map)
 <name>.json            sidecar: every feature, every reveal region
 <name>-player-*.png    player sheet: no secrets, fog over what he has not seen
 <name>-player-*.json   (on request) that reveal as data, with no secret in it
                                                                  |
 fog_reveal(artwork, sidecar, groups, out)  <----------------------+
        the SAME fog, cut out of the finished artwork
```

Why build it this way: an image model is good at paint and bad at geography.
Give it a layout where walls are dark, water is blue and roads are light, and
it paints over *your* geography instead of inventing its own. And because the
fog is cut from the sidecar's polygons rather than from the picture, it lands
in the same place on the schematic and on the artwork.

## Run the demos

From the project root (`C:\ClaudeCode\2nd ed AD&D`):

```powershell
. .\tools\env.ps1; & $VPY -W ignore maps\mapkit-demo\example_yard.py     # the example below
. .\tools\env.ps1; & $VPY -W ignore maps\mapkit-demo\demo_district.py   # walled city district
. .\tools\env.ps1; & $VPY -W ignore maps\mapkit-demo\demo_interior.py   # building interior
. .\tools\env.ps1; & $VPY -W ignore maps\mapkit-demo\demo_gallery.py    # every other primitive
. .\tools\env.ps1; & $VPY -W ignore maps\mapkit-demo\demo_compound.py   # a compound seen from outside
```

Everything lands in `maps/mapkit-demo/out/`. Each build takes about a second.

| Demo | Shows |
|---|---|
| `example_yard.py` | the worked example in this file |
| `demo_district.py` | 1200 x 900 ft district: city wall + gate, streets, block fills in four styles, plaza + well, walled compound, reservoir with island, 8 sites in 3 reveal groups, 1 gm_only site |
| `demo_interior.py` | 120 x 80 ft house at 10 px/ft: 8 rooms, doors, stairs, cells, furniture, a hidden gm_only vault, 5 ft grid, 6 numbered rooms in 2 reveal groups |
| `demo_gallery.py` | a countryside map in **miles** (forest, orchard, fields, dunes, cliff, lake, river, causeway, symbols, arrows, rotated and edge-clamped labels, an underlay) and an arena (curved walls, cages, cells, a `secret` passage) |
| `demo_compound.py` | a walled compound first seen **from the street**: a one-sided wall (`reveal_side="outside"`), `reveal_region(exclude=, keep=)` for an open wall, buildings that number and label themselves, `marker(feature)`, a gm_only cellar and a `secret` postern kept under fog on GM-layout artwork (`conceal=True`), a player sidecar per reveal, a player subtitle |

`critic_test.py` is the independent tester's scene (a 600 x 400 ft compound);
it writes into `maps/mapkit-demo/out-critic/`.

## A complete worked example

This is `maps/mapkit-demo/example_yard.py`, whole. Read it top to bottom; the
numbered comments are the order to think in.

```python
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))          # maps/ holds mapkit.py
from mapkit import Map, fog_reveal

OUT = os.path.join(HERE, "out")

# 1. The sheet. World units are feet; 5 px per foot gives a 1200 x 800 image.
#    north=315 means north points to the upper-left of the page.
m = Map(240, 160, units="ft", ppu=5, title="The Ember Yard",
        subtitle="a slaver's compound off the caravan road", north=315, grid=10)

# 2. Ground first. Ground cover (zones, water, vegetation) paints in call order.
m.ground("sand")
m.road([(0, 140), (240, 140)], width=18, name="Caravan Road", label=(60, 140))

# 3. The compound: a dirt yard, a wall with one gate, what stands inside.
#    Everything tagged group="yard" is revealed together.
m.zone((30, 20, 150, 100), "dirt", id="yard", group="yard")
wall = m.wall([(30, 20), (180, 20), (180, 120), (30, 120)], thickness=4, closed=True,
              towers="vertices", gates=[(105, 120, 14)], id="yard-wall", group="yard")
m.gate((105, 120), width=14, wall=wall, id="yard-gate", name="Yard gate", group="yard")
m.building((40, 28, 52, 30), roof="flat", id="hall", name="Auction hall", group="yard")
m.building((150, 74, 22, 36), roof="gable", id="quarters", name="Guards' quarters",
           group="yard")
m.cage((112, 30, 26, 18), id="pen-1", name="Slave pen", group="yard")
m.cage((144, 30, 26, 18), id="pen-2", name="Slave pen", group="yard")
m.well((70, 92), r=3.5, id="well", name="Well", group="yard")
m.tree((44, 104), r=6, group="yard")

# 4. The neighbours: one call packs a block with hovels. Same seed, same block.
m.block_fill((190, 12, 44, 112), "slum", seed=4, id="hovels", group="street")

# 5. What only the GM knows. gm_only never reaches a player render.
m.building((4, 30, 20, 26), roof="flat", id="shed", name="Tanner's shed")
m.marker((14, 43), "Buried strongbox", gm_only=True, note="Under the lime vat.")
m.arrow((24, 43), (40, 43), dashed=True, gm_only=True, id="crawlway")

# 6. Numbered sites. Numbers are handed out in call order (hidden ones last),
#    so list them in the order you expect to reveal them.
m.marker((212, 68), "The Hovels", group="street")
m.marker((105, 122), "Yard gate", group="yard", label_at=(122, 132))
m.marker((66, 43), "Auction hall", group="yard")
m.marker((141, 39), "Slave pens", group="yard", label_at=(141, 58))

# 7. Reveal regions. "street" is drawn by hand: the road, the hovels, and the
#    south wall (from the road you can see there is a gate). A region's soft
#    edge spills a little past it, so exclude= says where this one must stop
#    dead - the yard - and keep= leaves the wall and its gate whole.
#    "yard" is left automatic: the padded union of everything in the group.
m.reveal_region("street", [(0, 115), (186, 115), (186, 6), (240, 6), (240, 160), (0, 160)],
                exclude=(30, 20, 150, 100), keep=[wall, "yard-gate"])

# 8. Build: layout + GM sheet + sidecar + one player sheet per entry.
paths = m.build(OUT, "ember-yard", reveals={
    "1-street": ["street"],             # he has walked the road
    "2-yard": ["street", "yard"],       # he has been inside the walls
})

# 9. When the artwork comes back from the image generator, fog it the same way.
#    (The layout stands in for the artwork here so that this file runs as is.)
art = paths["layout"]
fog_reveal(art, paths["sidecar"], ["street"], os.path.join(OUT, "ember-yard-art-1-street.png"))

for key, path in paths.items():
    print(f"{key:22s} {os.path.relpath(path)}")
```

It writes:

| File | What it is |
|---|---|
| `ember-yard-layout.png` | 1200 x 800, flat colours, no text. The strongbox marker and the crawlway arrow are annotation, so they were never going to be in it. |
| `ember-yard-gm.png` | the GM sheet: all five sites (the strongbox in red, tagged `[GM]`), grid, legend, scale bar, north arrow |
| `ember-yard.json` | the sidecar |
| `ember-yard-player-1-street.png` | the road, the hovels and the south wall with its gate, whole; the yard behind the wall is under fog right up to its inner face; the legend lists site 1 only |
| `ember-yard-player-2-yard.png` | the compound as well. The tanner's shed is in no group and under no region, so it stays fogged; the strongbox and the crawlway are in no player render at all |
| `ember-yard-art-1-street.png` | the "artwork" with the street fog applied |
| `*-preview.jpg` | reduced JPG previews of the sheets |

## The ideas you need

### World coordinates

A map has a **world size** and a **scale**: `Map(1200, 900, units="ft", ppu=1)`
is 1200 x 900 feet at one pixel per foot; `Map(8, 6, units="mi", ppu=150)` is
eight miles by six at 150 pixels per mile. Every drawing call takes world
coordinates, never pixels.

- Origin is the **top-left** corner. **+x runs right, +y runs DOWN** the page
  (the same way pixels do, so a traced underlay lines up without flipping).
- Angles are **degrees clockwise** (0 = along +x, 90 = down the page).
- `north` is where north lies *on the page*: 0 = up, 90 = to the right,
  315 = upper-left. It only turns the north arrow; it does not rotate the map.
- Final image size is `world size x ppu`. Aim for 1000-2500 px on the long side.

### Shapes

Wherever a primitive takes an area, give it any of:

| You write | You get |
|---|---|
| `(x, y, w, h)` | axis-aligned rectangle from its top-left corner |
| `(cx, cy, w, h, angle)` | rectangle centred on a point, turned `angle` degrees clockwise |
| `[(x, y), (x, y), ...]` | any polygon |

Helpers that return point lists: `rect(x, y, w, h)`, `rrect(cx, cy, w, h, angle)`,
`ellipse(cx, cy, rx, ry=None, n=48, angle=0)`, `regular(cx, cy, r, n=6, angle=0)`.

### Draw order

Features are painted by **layer**, then in the order you called them.

```
ground < underlay < [zone floor terrain water island vegetation] < road_edge < road
       < plaza < bridge < block < building < furniture < detail < grid < wall
       < gate < door < tree < outline < anno < marker < label
```

The bracketed ground-cover layers share one level on purpose, so they stack in
call order: draw the garden, *then* the pool in it; the lake, *then* its
island, *then* the trees on the island. Pass `layer="..."` to any primitive to
move it (the names are in `mapkit.LAYERS`). `road_edge` is where every road
paints its outline, one step under `road`, so that where two roads cross
neither outline cuts across the other's surface; you will rarely name it.

### Three flags: `group`, `gm_only`, `secret`

Every primitive takes `id`, `name`, `group`, `gm_only`, `secret` and `layer`.

| Flag | Meaning |
|---|---|
| `group="market"` | The **reveal group** this feature belongs to. Groups are how the map is handed to the player in pieces. |
| `gm_only=True` | **Never** in a player render, whatever is revealed. For what the character cannot know: a hidden vault, a patrol route, who really owns the shop. |
| `secret=True` | In a player render only once **its own group** is revealed — a discoverable secret. Reveal the room it is in and it stays hidden; reveal *its* group and it appears. `door(kind="secret")` sets this for you. A `secret` feature with no group never shows. |

A feature with neither flag is always drawn for the player, and it is the
**fog** that decides whether he can see it.

One rule holds for all text: a label or numbered marker that belongs to a
group shows only when that group is revealed; one with no group shows only
where the ground under it is clear of fog.

### Reveal regions and fog

Each group has a **region** — the ground its reveal uncovers.

- **Explicit:** `m.reveal_region("market", polygon)`. Call it again to add more
  polygons to the same group. Use this for districts and whenever you want
  the fog edge in an exact place.
- **Automatic:** a group with no explicit polygon gets the union of its own
  features' footprints (plus a small clearing round each of its numbered
  sites), grown by `m.region_pad`. `m.reveal_region("public", pad=0.3)` keeps
  it automatic and sets the padding for that one group.

`gm_only` features never contribute to an automatic region. That matters for a
hidden room: if nothing else covers its corner, a patch of fog is left there
when everything round it is revealed, and the patch says "something is here".
Cover it with an explicit region and it shows as blank wall instead
(`demo_interior.py` does exactly this, with a `zone(..., "solid")` under the
whole building so that un-roomed space reads as masonry).

The fog itself is dark parchment with a soft edge (`m.fog_soft`, world units).
Indoors keep pads tight — a wide pad lifts the fog off a strip of the next room.

**Wherever a list of groups is asked for** — `reveals`, `render_player`,
`fog_reveal`, `show_groups`, `sidecar(revealed=)` — one group name on its own
does as well: `"gate"` means `["gate"]`. A name the map does not have raises.

#### One side of a wall

A wall tagged with a group is a feature like any other: its automatic region
is its own footprint grown by the pad, **on both sides**, and the soft edge
runs on past that. So a perimeter wall put in the "outside" group — the
natural thing to do — also uncovers a strip **inside** the compound, about
`region_pad + fog_soft` wide (9 ft on a 600 x 400 ft map): the edge of every
roof built against the inner face and, on artwork made from the GM layout,
half of a hidden room that stands 3 ft from the wall. A region drawn by hand
does no better: stop it on the wall and its soft edge still crosses the wall;
stop it short and the wall itself is left in the dusk. Say where the reveal
must END instead:

```python
# a closed wall: say which side its group may see
wall = m.wall(pts, closed=True, towers="vertices", gates=[(180, 196, 16)],
              group="street", reveal_side="outside")      # or "inside"
m.gate((180, 196), width=16, wall=wall, group="street")   # kept whole with its wall

# any wall, any area: subtract ground from what a group uncovers
city = m.wall([(0, 18), (360, 18)], thickness=8, group="street")   # an open wall
m.reveal_region("street", exclude=(0, 0, 360, 18), keep=[city])
```

- `reveal_side="outside"` shows the wall, its towers and every gate made with
  `gate(wall=...)` **whole**, and nothing within them; `"inside"` is the view
  from the yard, with nothing beyond the wall. It needs `closed=True` and a
  `group=`. Without it a wall behaves as it always did.
- `reveal_region(group, exclude=shape)` is the general tool: ground the group
  **never** uncovers, whether its region is automatic or drawn by hand — so a
  big, careless region plus an exclusion is a quick way to say "all of this
  except the compound". `keep=[features]` names what still shows whole where
  the exclusion crosses it (run the exclusion down the wall's centre line and
  keep the wall).
- The fog edge along an exclusion is **crisp**, not soft: full fog starts at
  the wall's inner face and nothing of that group shows past it. Run
  exclusions along walls, where a hard edge looks right.
- An exclusion belongs to **its** group only. Reveal the yard's own group and
  the yard appears; two groups that both exclude the same ground keep it
  fogged between them.
- What a kept wall uncovers is the wall. A shed built into it, with a corner
  running under the wall, is not "out of the fog" for that: it stays out of
  the key and out of a player sidecar until its own ground is revealed.
- On artwork the wall is wherever the painter put it. If a sliver of yard
  shows inside a wall painted thinner than yours, cut at the centre line
  instead: `exclude=` the wall's polygon with no `keep`.

`demo_compound.py` does both; `compound-player-1-street.png` is the picture to
look at.

### Numbered sites

`m.marker(at, name)` puts a numbered disc on the map and a line in the legend.
Numbers are assigned at render time: **sites the player can be shown first, in
call order, then `secret` and `gm_only` sites.** A hidden site therefore never
leaves a gap (1, 2, 3, 5) in the player's legend. A group still under fog *does*
leave a gap, so list sites in the order you expect to reveal them. Give
`number=` yourself (an int, or a string such as `"7a"`) to override.

If the disc would cover what it marks, pass `label_at=(x, y)`: the disc goes
there and a leader line runs back to the site. A disc that collides with an
earlier one moves by itself and grows a leader.

There are three ways to place a site, and only the first needs coordinates:

```python
m.marker((66, 43), "Auction hall", group="yard")           # a point you worked out
hall = m.building((40, 28, 52, 30), name="Auction hall", group="yard",
                  number=True, label=True)                 # the shape numbers itself
m.marker(well, label_at=(196, 114))                        # ... or mark a feature
```

- **`number=True` on any shape** (building, room, cage, zone, garden, plaza,
  wall, water ...) drops a numbered site on its centre, with the shape's name,
  group and secrecy. `number=7` or `"7a"` sets the number. **`label=True`**
  writes the shape's name on it; `label="small"` (any label style) picks the
  lettering. The two are ordinary features, `<id>-mark` and `<id>-label`.
- **`marker(feature)`** — or `marker("its-id")` — puts the site on the
  feature's centre and takes its name, group and secrecy unless you give your
  own. Use it with `label_at=` for something too small to carry a disc, and to
  choose where in the numbering a site falls: sites are numbered in the order
  they are *made*.
- **An id is not a number.** A site you give no id is named after itself —
  `marker-main-gate`, then `marker-slave-pen-2` for a second "Slave pen" — so
  that the id stays put when sites are added or removed. Its *number* is in
  `props.number` and changes with the order of the calls. Give an explicit
  `id=` to anything another file refers to.
- **A site must be on the map.** A marker, label or symbol placed outside
  `0..width, 0..height` raises at the call (4550 typed for 455 used to give a
  disc in the corner with a leader running off the sheet). So does a shape
  that lies *entirely* off the map. `allow_outside=True` permits either; a
  permitted off-map site keeps its true position (in the sidecar too) and only
  its disc is pulled inside. `label_at` is never an error: it is just where
  the disc goes.

## API reference

```python
from mapkit import Map, rect, rrect, ellipse, regular, fog_reveal, save_preview
```

### The map

```python
Map(width, height, units="ft", ppu=1.0, title="", subtitle="", north=0.0,
    grid=None, seed=1, panel=330, margin=26, rulers=True,
    player_title=None, player_subtitle=None)
```

| Argument | Meaning |
|---|---|
| `width`, `height` | world size, in `units` |
| `units` | a label for the scale bar: `"ft"`, `"mi"`, `"yd"` ... |
| `ppu` | pixels per world unit in the final images |
| `title`, `subtitle` | the title cartouche — on the GM sheet **and on every player sheet** |
| `player_title`, `player_subtitle` | what the player sheets (and player sidecars) print instead. `None` = the same as the GM's; `""` = none. Use them whenever the GM's wording says what the place *is* |
| `north` | bearing of north on the page, degrees clockwise from up |
| `grid` | square grid cell **in world units** (`5`, `10`, `100`); `None` = no grid. GM and player images only. |
| `seed` | change it and every seeded pattern on the map changes at once |
| `panel`, `margin` | side-panel width and sheet margin, in pixels |
| `rulers` | world coordinates along the top and left of the GM sheet's frame — read positions straight off the picture |

Attributes you may set before rendering: `m.region_pad` (auto-region padding,
default 1% of the short side), `m.region_spot` (clearing round a grouped site,
4%), `m.fog_soft` (fog edge softness, 1.2%), `m.grid`.

**The sheet's panel** carries the north arrow, the scale said in words that
survive printing and resizing (`1 grid square = 10 ft`, `Map 600 × 400 ft`),
and a scale bar on a row of its own: a round length up to a quarter of the
map's width, as far as the panel reaches (100 ft on a 600 ft map; widen it
with `panel=`), with every division numbered. **The rulers** on the GM sheet's
frame are set in plain lining figures that grow with the sheet — never under
10 px, about 1/160 of the sheet's long side, so they stay readable in the
1400 px preview — up to what the margin has room for; a very large map wants
`margin=40` or so. The numbers up the left side read upward.

**Every primitive below also accepts** `id=`, `name=`, `group=`, `gm_only=`,
`secret=`, `layer=`, `allow_outside=`, and returns the `Feature` it made.
**Every shape** (everything but the annotation calls) accepts `number=` and
`label=` as well — see "Numbered sites". Ids must be unique; one you do not
give is made up (`building-3`, `marker-main-gate`).

**Mistakes are reported where they are made.** Each call checks its arguments
before it adds anything, and the error names the call and the feature:

```text
TypeError:  building() 'b7': group must be ONE group name (a string) or None, not ['a', 'b']
ValueError: zone() 'zone-3': unknown material 'lava'. Give a material (ground, sand, dirt, ...),
            another palette key, a CSS colour such as '#806040', or an (r, g, b) tuple.
ValueError: marker() 'marker-typo': (4550, 30) is off the map - the map is 600 x 400 ft ...
```

`zone-3` is the third `zone()` call. Checked this way: a misspelt argument, a
duplicate id, `group` / `name` / `gm_only` / `secret` of the wrong type, every
material and colour, every keyword that takes one of a few words (roof, door
kind, block style, label style, symbol, tower shape ...), a feature off the
map, and `label=` without a `name=`. A call that raises adds nothing.

### Ground and terrain

| Call | Draws |
|---|---|
| `ground(material="sand")` | the whole map in one material |
| `zone(shape, material="dirt", edge=None)` | an area of a material: paving, rock, a dirt yard, `"solid"` masonry |
| `arena_floor(shape)` | raked arena sand |
| `dunes(shape, density=1.0)` | dune sand stippled with crescents |
| `cliff(points, side="left", depth=None, spacing=None)` | a crest line with hachures running down the `side` (left/right of the direction the points are given) |
| `rubble(shape, r=None, density=1.0)` | fallen stone; give a polygon, or a centre and `r` |
| `district(shape, name=None, label=True)` | dashed outline of a ward (annotation: GM/player only) |

Materials (`mapkit.MATERIALS`): `ground sand dirt paved rock grass mud plaza
court floor floor_wood floor_dirt floor_tile solid arena dune alley road`. Any
palette key, CSS colour (`"#806040"`) or `(r, g, b)` tuple also works; anything
else raises at the call.

### Roads and water

| Call | Draws |
|---|---|
| `road(points, width=20, material="road", label=False)` | a road. `label=True` writes its `name` along the longest straight stretch; `label=(x, y)` along the stretch nearest that point |
| `street(points, width=12, ...)` | the same, narrower, `kind="street"` |
| `plaza(shape, material="plaza")` | an open square |
| `water(shape, shore=True, ripples=True)` | open water with a shoreline |
| `river(points, width=10)` | running water with two banks |
| `island(shape, material="island")` | dry ground in water (call it after the water) |
| `bridge(p1, p2, width=12)` | a straight deck with parapets, over water and roads |
| `causeway(points, width=20)` | a raised road with a heavy embankment edge |

A road that ends on the map edge is drawn slightly past it, so it runs off the
picture cleanly.

### Walls and gates

| Call | Draws |
|---|---|
| `wall(points, thickness=10, closed=False, towers=None, tower_r=None, tower_shape="round", tower_every=None, gates=(), reveal_side=None)` | a defensive wall |
| `gate(at, width=20, angle=0, depth=None, wall=None, towers=True)` | a gatehouse |

- `towers`: `None`, `"vertices"`, or a list of points. `tower_every=N` adds one
  every N world units along the wall. `tower_shape`: `"round"` or `"square"`.
- `reveal_side`: `"outside"` or `"inside"` on a closed wall with a `group=` —
  that group's reveal stops at the wall instead of spilling over it (see "One
  side of a wall").
- `gates=[(x, y, width), ...]` **cuts a gap** where the wall passes nearest
  each point. No tower is placed in a gap.
- `gate(...)` draws the gatehouse and paints the opening itself. Pass
  `wall=<the wall>` and it snaps to that wall and takes its angle; otherwise
  `angle` is the direction the *wall* runs. Because it paints its own opening
  it also works where no gap was cut — a postern, or a `gm_only` sally port
  that must leave the wall whole on the player's map.

### Vegetation

| Call | Draws |
|---|---|
| `forest(shape, density=1.0, tree_r=None)` | green fill stippled with canopies |
| `orchard(shape, spacing=None, angle=0, tree_r=None)` | trees on a regular grid |
| `field(shape, spacing=None, angle=0)` | crop rows at `angle` |
| `garden(shape)` | green fill with shrubs |
| `tree(at, r=None)` | one tree |

Sizes left as `None` scale with the map, so they look right in feet or miles.

### Buildings and blocks

| Call | Draws |
|---|---|
| `building(shape, roof="flat", courtyard=0.0)` | one building. `courtyard` 0-0.8 opens a court in the middle. As on every shape, `number=True` makes it a numbered site and `label=True` writes its `name` on it |
| `block_fill(shape, style="tenement", seed=0, scale=1.0, base="alley")` | a city block packed with irregular footprints and alleys |
| `tent(at, w=12, h=None, angle=0)` | a tent |
| `stall(at, w=10, h=6, angle=0)` | a market stall under a striped awning |
| `market(shape, stall=(10, 6), gap=5, angle=0, seed=0, fill=0.8)` | rows of stalls filling an area |

Roofs (`mapkit.ROOFS`), each a different flat colour in the layout:

| `roof=` | Reads as | Layout colour |
|---|---|---|
| `flat` | flat mud-brick roof with a parapet | brown |
| `gable` | pitched roof, ridge line | red |
| `hip` | hipped roof, four slopes | orange |
| `dome` | dome on a flat base | gold |
| `tile` | tiled pitched roof | dark red |
| `slum` | hovel | grey-brown |
| `ruin` | roofless shell, broken outline | grey |

Block styles (`mapkit.BLOCK_STYLES`; sizes assume **feet** — pass `scale=` for
anything else, e.g. `scale=0.0024` on a map in miles):

| `style=` | Lots | Looks like |
|---|---|---|
| `slum` | 150-440 sq ft, 2.5-5 ft alleys | tiny, crowded, crooked |
| `tenement` | 700-1,900 sq ft | tight rows, mostly flat roofs |
| `merchant` | 1,600-3,800 sq ft | bigger houses, some courtyards and pitched roofs |
| `noble` | 9,000-22,000 sq ft | walled estates: garden, house, often a courtyard or dome |

`block_fill` cuts the polygon in two across its long side, again and again,
until the pieces are lot-sized, then shrinks each lot to leave an alley. The
same `seed` always gives the same block; change it for another arrangement.
`base` is the ground showing between buildings (`None` leaves what is there).

### Small details

| Call | Draws |
|---|---|
| `well(at, r=4)` / `fountain(at, r=8)` | a well; a basin with a centre piece |
| `pillar(at, r=1.5, shape="round")` | a column, or `"square"` pier |
| `pit(shape, r=None)` | a pit: a polygon, or a centre and `r` |
| `stairs(shape, direction=0, step=None)` | a flight of stairs; `direction` is the way **up** (0 = right, 90 = down the page, 180 = left, 270 = up the page) |
| `bars(p1, p2, spacing=None)` | cage bars or a portcullis between two points |
| `cage(shape, floor="floor_dirt")` | a pen barred on every side |
| `cells(x, y, w, h, n, front="s", floor="floor", thickness=None)` | a row of `n` cells: walls on three sides, partitions, bars across the `front` (`n`/`s`/`e`/`w` = top/bottom/right/left of the page) |

### Interiors

| Call | Draws |
|---|---|
| `room(shape, floor="floor", name=None, number=None, label=False, walls=False, thickness=None)` | a room's floor. `walls=True` walls its outline; `number=True` (or a number) drops a numbered marker in it; `label=True` writes its name |
| `interior_wall(points, thickness=None, closed=False)` | wall segments with thickness. The thickness you give becomes the default for later walls and doors |
| `door(at, width=4, angle=0, kind="door", thickness=None, floor="floor")` | a door; `angle` is the direction the **wall** runs (0 = left-right, 90 = up-down) |
| `furniture(kind, at, w=None, h=None, angle=0)` | a furniture glyph |

- Door kinds: `door`, `double`, `arch` (open), `bars`, `secret`. A door is
  painted **over** the wall, so a door left out of a render (gm_only, or secret
  and not yet found) leaves the wall whole. A secret door shows as a red **S**
  to the GM and is plain wall in every layout.
- Furniture (`mapkit.FURNITURE`, default sizes in feet): `bed table round_table
  chest altar pool bench crate barrel statue firepit throne shelf`.
- The grid is the map's `grid=` (5 or 10 for interiors).
- Pattern for a building: `zone(footprint, "solid")`, the outer
  `interior_wall(..., thickness=2, closed=True)`, then `room(..., walls=True,
  thickness=1)` for each room, then doors, then furniture.

### Annotation (GM and player images only — never in the layout)

| Call | Draws |
|---|---|
| `label(text, at, size=None, angle=0, style="normal", color=None, halo=True, nudge=True)` | text with a halo; `angle` rotates it |
| `marker(at, name=None, number=None, label_at=None, show_name=False, note=None)` | a numbered site + legend line. `note` goes to the GM sidecar only |
| `point(at, symbol="dot", name=None, label=True, size=7)` | a symbol: `dot ring square diamond triangle star cross` |
| `arrow(p1, p2, width=2, head=10, color=None, dashed=False)` | an arrow: a route, a current, a tunnel |

`at` is `(x, y)` — or, for `marker`, `label` and `point`, **a feature or its
id**: the thing then sits on the feature's centre and takes its group and
secrecy (a marker and a point take its name too). `at` must be on the map
unless `allow_outside=True`.

Label styles (`mapkit.LABEL_STYLES`): `normal`, `title`, `district` (upper
case), `street`, `water`, `room`, `small`, `gm` (red). A label near an edge is
**pulled inside the map** so that it is never clipped, and a label that lands
on an earlier label or marker is **nudged** to the nearest free spot
(`nudge=False` pins it). Anything `gm_only` is drawn in red on the GM sheet.

### Tracing and reveal

| Call | Does |
|---|---|
| `underlay(path, world_rect, opacity=0.5, on_top=False)` | places a raster (a crop of a published map) over the world rectangle `(x0, y0, x1, y1)`. GM image only. `on_top=True` lays it over your shapes to check the tracing |
| `reveal_region(group, shape=None, pad=None, exclude=None, keep=())` | gives a group an explicit region polygon, and/or sets its padding, and/or an area it must never uncover (`exclude`), less the features that still show there (`keep`) |
| `groups()` / `regions()` | the group names; each group's region polygons and exclusions |
| `feature(id)` | look a feature up by id |

To trace: crop the published map, work out which world rectangle the crop
covers (two known points and the printed scale are enough), `underlay()` it,
build, look at the GM sheet, and draw your walls and streets over the ghost.
The rulers on the GM sheet's frame give the world coordinates to type in; a
`grid=` makes them easier to read across the map.

### Rendering

| Call | Returns / writes |
|---|---|
| `build(out_dir, name, reveals=None, gm_layout=False, show_groups=(), previews=True, player_sidecars=False)` | writes everything; returns `{key: path}` (keys below) |
| `render_layout(gm=False, show_groups=())` | the layout image (a PIL image) |
| `render_gm(underlay=True, sheet=True)` | the GM image |
| `render_player(revealed=(), sheet=True, fog=True)` | a player image |
| `sidecar(name=None, files=None, player=False, revealed=())` | the sidecar as a dict; `player=True` gives the player-safe view of one reveal |
| `fog_reveal(image_path, sidecar_path, revealed_groups, out_path, soft=None, conceal=False, fog_color=None, conceal_pad=None)` | fogs **any** raster of the map |
| `save_preview(src, path=None, max_side=1400, quality=82)` | a reduced JPG preview |

What `build()` returns, and writes:

| Key | File | Written when |
|---|---|---|
| `layout` | `<name>-layout.png` | always |
| `layout-GM` | `<name>-layout-GM.png` | `gm_layout=True` |
| `gm` | `<name>-gm.png` | always |
| `gm-preview` | `<name>-gm-preview.jpg` | `previews=True` (the default) |
| `player-<tag>` | `<name>-player-<tag>.png` | one per entry of `reveals` |
| `player-<tag>-preview` | `<name>-player-<tag>-preview.jpg` | ... and `previews=True` |
| `player-<tag>-sidecar` | `<name>-player-<tag>.json` | ... and `player_sidecars=True` |
| `sidecar` | `<name>.json` | always |

- `reveals={"1-gate": ["gate"], "2-market": ["gate", "market"]}` writes
  `<name>-player-1-gate.png` and `<name>-player-2-market.png`. Every group
  name is checked before the first file is written.
- **The layout is player-safe by default**: `gm_only` features are left out,
  and `secret` ones too unless their group is in `show_groups`.
  `gm_layout=True` also writes `<name>-layout-GM.png` with everything in it.
- `sheet=False` returns the map area alone, exactly the size of the layout.
  `fog=False` leaves the fog off. Together they make a clean player-safe
  background for the battle-map viewer (see below).
- All images are drawn at 2x and reduced once, which is where the smooth
  edges come from. Two runs give byte-identical files.

## The sidecar

`<name>.json` is everything a later tool needs, with no picture attached.
Geometry is given twice: in world units, and in pixels of the layout image.
The file is laid out to be read and diffed: one feature after another, plain
values sharing a line, each polygon on a line of its own (wrapped at 100
columns) — about a seventh of the lines `json.dump(indent=1)` made of it.

```jsonc
{
  "mapkit": 2,                            // file version; fog_reveal reads 1 as well
  "meta": {
    "name": "ember-yard", "view": "gm",   // "gm" | "player"
    "title": "The Ember Yard", "subtitle": "a slaver's compound off the caravan road",
    "units": "ft", "world_size": [240.0, 160.0], "ppu": 5.0, "image_px": [1200, 800],
    "north_deg": 315.0, "grid": 10, "seed": 1, "origin": "top-left; +x right, +y down",
    "sheet": {"map_offset_px": [26, 26], "panel_px": 330},   // where the map sits on a sheet
    "fog": {"soft": 1.92, "soft_px": 9.6, "color": "#3B3026"},
    "files": {"layout": "ember-yard-layout.png", "gm": "ember-yard-gm.png", "...": "..."}
  },
  "layers": {"ground": 0, "zone": 20, "road": 40, "wall": 60, "label": 100, "...": 0},
  "groups": {
    "street": {
      "source": "explicit",               // or "auto"
      "pad": 0.0, "pad_px": 0.0,          // how far the polygons are grown
      "polygons":    [[[0.0, 115.0], [186.0, 115.0], "..."]],
      "polygons_px": [[[0.0, 575.0], [930.0, 575.0], "..."]],
      "exclude": [                        // only if it has any: ground it never uncovers
        {"world": [[30.0, 20.0], "..."], "px": [[150.0, 100.0], "..."],
         "invert": false,                 // true = everything OUTSIDE the polygon
         "keep": ["yard-wall", "yard-gate"]}   // features that still show whole there
      ],
      "features": ["hovels", "marker-the-hovels"]
    }
  },
  "features": [
    {
      "id": "yard-wall", "name": null, "kind": "wall", "layer": "wall", "group": "yard",
      "gm_only": false, "secret": false,
      "geometry": {
        "type": "polyline",               // polygon | polyline | point
        "world": [[30.0, 20.0], [180.0, 20.0], [180.0, 120.0], [30.0, 120.0]],
        "px":    [[150.0, 100.0], [900.0, 100.0], [900.0, 600.0], [150.0, 600.0]],
        "width": 4.0, "width_px": 20.0, "closed": true,
        "discs": [[30.0, 20.0, 4.6], "..."],                 // its round towers: [x, y, r]
        "discs_px": [[150.0, 100.0, 23.0], "..."]
      },
      "props": {"towers": ["..."], "gates": [[105.0, 120.0, 14.0]]}
    }
  ]
}
```

- A block fill or market also carries `geometry.parts` / `parts_px`: one
  polygon per generated building or stall.
- What a feature paints **beside** its main shape is recorded too, so that
  reveal regions, `conceal` and the kept side of a one-sided wall cover all of
  it: `geometry.discs` (a wall's round towers) and `geometry.extra` (polygons:
  square towers, a gate's flanking towers), each with a `_px` twin.
- A numbered marker carries `props.number` and, if you gave one, `props.note`.
  Its `id` is not its number (see "Numbered sites").
- On a GM or player *sheet* the map area starts at `sheet.map_offset_px`; add
  it to a `px` coordinate to find the same spot on a sheet.
- **`<name>.json` is a GM file.** It names every secret on the map.

### The player sidecar

`m.sidecar(player=True, revealed=[...])` — or `build(..., player_sidecars=True)`,
which writes `<name>-player-<tag>.json` beside each player image — is the same
structure cut down to **what that player image shows**. It is the file to give
a player-facing tool (a web reveal, the battle-map viewer); the GM file never
is. It holds:

- only the groups in `revealed`. A group still under fog is not even named —
  an automatic region is the outline of what stands in it;
- only the features at least partly out of the fog (the test the legend
  uses): never a `gm_only` one, a `secret` one only once its group is
  revealed, and of a block or market only the buildings and stalls that show.
  A feature that is half under fog is listed whole;
- no `note`, and a shape's `name` only where a label or a numbered site
  prints it on the map — a building you named but did not label keeps its
  name to the GM file;
- the player title and subtitle, and `"view": "player"`, `"revealed": [...]`.

`fog_reveal` takes a player sidecar as readily as the GM one and gives the
same picture for those groups. It refuses `conceal=True` with one (the hidden
features are not in it) and refuses a group the file was not written for.
What is left in the file is still *yours*: ids and group names are words you
chose, so do not call a group `templar-ambush`.

## From layout to artwork, and back

1. **Build.** Hand over `<name>-layout.png` plus a text prompt. The layout has
   no text, no markers, no grid and no secrets in it.
2. **Generate** with the layout as the *structure* reference: image-to-image at
   moderate strength (keep the shapes, replace the surface), or a ControlNet /
   "structure" / "composition" reference if the tool has one. Ask for the same
   aspect ratio and the whole frame — no crop, no zoom, no border, no tilt.
3. **Prompt.** Say what the colours *are*, then the look. A skeleton:

   > Top-down hand-painted fantasy map of a sun-scorched desert city district,
   > strictly orthographic, following the reference layout exactly. Dark bands
   > are thick mud-brick walls with round towers; pale cream strips are dusty
   > streets; brown shapes are flat mud-brick roofs with parapets, red ones
   > tiled pitched roofs, gold circles are domes; green is garden, blue is a
   > walled reservoir; the dusty-pink octagon is a paved market square with a
   > well, and the small pink rectangles inside buildings are open courtyards.
   > Harsh light, long shadows, cracked earth, worn stone. **No text, no
   > labels, no numbers, no compass, no legend, no border, no people.**

   The layout colours, so the prompt can name them:

   | Colour | Means |
   |---|---|
   | near-black | walls, towers, pillars, bars |
   | blue | water (darker blue line = shore) |
   | greens | vegetation: dark = trees and forest, mid = garden, light with lines = fields |
   | cream | roads and streets |
   | dusty pink | plazas and courtyards (`plaza`, `court`): paved open ground. Pink on purpose — it was a cream one shade off the road's, and the model painted courtyards as more road |
   | sand / tan | open ground; darker tan = dirt and alleys; pale yellow = dunes; pale grey-cream = `paved` |
   | brown, red, orange, gold, grey | roofs by type (table above) |
   | purple / magenta stripes | tents / stall awnings |
   | bright yellow, black | arena sand, pit |
   | indoors | off-white, pale blue-grey, tan = floors; dark grey = solid mass; brown bar = door; light grey with lines = stairs |

4. **Review** what comes back before it goes near the table:

   - Same shape? `fog_reveal` refuses a raster whose aspect ratio is off by
     more than 2%. It cannot see a picture that was *re-framed* at the right
     aspect, so check registration by eye with a 50/50 blend:

     ```python
     from PIL import Image
     art = Image.open("art.png").convert("RGB")
     lay = Image.open("x-layout.png").convert("RGB").resize(art.size)
     Image.blend(art, lay, 0.5).save("check.png")   # walls should sit on walls
     ```
   - Every gate, door, stair and street still there, and nothing invented that
     the map does not have (a second gate is a second way in).
   - No lettering. Image models like to add it.
5. **Reveal.** `fog_reveal("art.png", "x.json", ["gate"], "art-gate.png")`. The
   raster may be any size with the map's aspect ratio; the regions are scaled
   to it.

**Secrets and artwork.** A picture cannot un-draw a hidden room, so make the
player's artwork from the default (player-safe) layout: the room is simply not
there. When it is found, either show the schematic player sheet with its group
revealed, or re-generate from a layout that includes it
(`render_layout(show_groups=["vault"])`, or `gm_layout=True` for everything).
If you fog artwork that *was* made from the `-layout-GM` image, pass
`conceal=True`: every `gm_only` and still-unrevealed `secret` feature then
stays under **full** fog — everything it paints (a wall's towers and a gate's
flanking towers included), grown by `conceal_pad`, with the soft edge
*outside* that, so that neither its outline nor its colour shows at the rim.
`conceal_pad` is in world units and defaults to the map's fog softness; raise
it for artwork with thick walls or long shadows
(`fog_reveal(..., conceal=True, conceal_pad=8)`). It needs the GM sidecar.
It hides the thing, not the fact: a patch of fog in a revealed room is its own
kind of clue, so keep secrets out of the artwork where you can.

`demo_compound.py` fogs its GM layout this way
(`compound-art-GM-2-yard.png`): the cellar and the postern are in the picture
and under the fog.

## Where the files go

`maps/` is the program. A built map is campaign or setting material and follows
the three-tier rule in `CLAUDE.md`:

| What | Where |
|---|---|
| the scene script, the sidecar, `-gm.png`, both layouts | `settings/<world>/GM-ONLY/maps/` (a city the whole setting shares) or `campaigns/<id>/GM-ONLY/maps/` (one campaign's own) |
| a player image (and its `-player-<tag>.json`, if a tool wants one), **once the character has seen that ground** | copy it to the matching `PLAYER/maps/` |

Build into the GM-ONLY folder and treat *everything* there as secret, the
`-player-*` files included: each one shows a reveal the character may not have
earned yet. Releasing a map is copying one file.

Before anything is handed over:

- Only `render_player()` / `fog_reveal()` output goes to the player — and, as
  data, only a `-player-<tag>.json`. Never the `-gm.png`, `<name>.json`, a
  `-layout-GM.png` or the scene script.
- **The title and the subtitle are printed on every player sheet.** If either
  says what the place really is ("the slaver's front for the Shadow Hold"),
  give the map a `player_title=` / `player_subtitle=`. The same goes for
  anything typed into a visible label or a site's name: the server and the
  fog hide features, not words.
- A door, stair or corridor that leads into a hidden room gives the room away.
  Mark it `gm_only` (or `secret`, in the room's own group) as well.
- A wall in the "outside" group uncovers a strip inside itself unless it is
  one-sided (`reveal_side="outside"`) — see "One side of a wall".
- On the GM sheet hidden sites are listed in red as `[GM]` and discoverable
  ones as `[secret]`. If a site you meant to hide carries neither tag, it is
  not hidden.
- Look at the player image before you release it.

**For the battle-map viewer** (`maps/serve.py`, which has its own cell fog),
use a player-safe image with no sheet and no fog as the background:

```python
m.grid = None                        # the viewer draws its own grid
m.render_player([], sheet=False, fog=False).save("maps/backgrounds/house.png")
```

`revealed=[]` keeps undiscovered `secret` features out. The scene's grid is
then `cols = width / grid`, `rows = height / grid`, `cell_px = grid x ppu`
(the interior demo: 24 x 16 cells of 50 px). This path is described, not
exercised by the demos.

## Command line

```powershell
. .\tools\env.ps1; & $VPY -W ignore maps\mapkit.py fog art.png x.json art-gate.png gate market
. .\tools\env.ps1; & $VPY -W ignore maps\mapkit.py fog art-gm.png x.json out.png gate --conceal
. .\tools\env.ps1; & $VPY -W ignore maps\mapkit.py fog art-gm.png x.json out.png gate --conceal --conceal-pad 8
. .\tools\env.ps1; & $VPY -W ignore maps\mapkit.py preview art.png art-small.jpg
```

The groups after the output file are the revealed ones; `--conceal-pad` is in
world units.

## Known limitations

- **`block_fill` wants convex or gently concave blocks.** It splits with
  straight cuts and shrinks lots edge by edge; a strongly concave polygon can
  give odd lots or silently drop some. Cut such a block into convex pieces.
- **The label nudge is simple.** A label avoids earlier labels and markers
  only — not buildings, not walls — and takes the first free spot on a ring of
  eight directions. On a crowded map, place labels yourself (`at`, `label_at`,
  `nudge=False`). Labels are straight; they rotate but do not follow a curve.
- **Fog is by region, not by line of sight.** It reveals polygons you chose.
  Its soft edge bleeds a little (about `fog_soft`) past each region — and a
  wall's region lies on both sides of the wall. Where the fog must stop dead,
  use `reveal_side=` or `reveal_region(exclude=)`; that edge is crisp, and it
  is cut where the *layout's* wall stands, which artwork follows only as well
  as the painter did.
- **`reveal_side` is for closed walls.** An open wall has no inside; give its
  group an `exclude=` polygon instead. A shape's `number=` / `label=` sit on
  its centroid, which for an L-shaped or hollow shape may not be on it: use
  `marker(feature, label_at=...)` or `label(text, (x, y))` there.
- **A secret cannot be removed from a finished picture** — see "Secrets and
  artwork". `conceal=True` fogs it, and the patch of fog is itself a clue.
  `fog_reveal` also cannot tell that an image was shifted or cropped if the
  aspect ratio still matches.
- **Legend gaps.** A group still under fog leaves a gap in the player's
  numbering. Only `secret` and `gm_only` sites are numbered last automatically.
- **The scale bar is as long as the panel.** It aims at a quarter of the map's
  width but cannot be wider than the side panel (330 px by default), so on a
  wide map it is a smaller share: 17% of an 1,800 px map, 10% of a 3,000 px
  one. Widen the panel with `panel=`.
- **One level per map, square grid only.** An upper floor is another map. There
  is no hex grid here (the battle-map viewer has one).
- **Underlays are axis-aligned.** A scan that is rotated or warped has to be
  straightened first.
- **Interior walls are thick lines.** Doors are painted over them and need
  their `angle` given; nothing snaps a door to a wall. Curved interior walls
  are many short segments. Roof ridges are only drawn on box-like footprints.
- **Sizes that default to `None` scale with the map; the block and furniture
  presets do not** — they assume feet.
- **Byte-identical output assumes the same Pillow and the same fonts.** The
  fonts are Georgia, Constantia, Palatino and (for the rulers) Arial from
  `C:/Windows/Fonts`; without them Pillow's built-in font is used and the
  sheets look plainer. Needs Pillow 10.1 or newer (built and checked on 13.0,
  where it raises no warnings).
- **A long legend makes a tall sheet.** The panel is one column; the sheet
  grows to fit it. Widen it with `panel=`.
- **Numbers are fixed at the first render.** Add a public site afterwards and
  it is numbered after the hidden ones. Build the scene, then render.
