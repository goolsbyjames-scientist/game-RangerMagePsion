# Geography and logistics — current v1.0
GM ONLY. Use actual campaign conditions; this is a baseline budget, not a guaranteed schedule.

## Setting and placement
Default: Tyr under Kalak, before the events of Freedom. An arena procurement officer commissions an expedition into the eastern approaches of the Ringing Mountains and the adjoining Forest Ridge. The city is in a foothill valley (DS-TYR p.4), the kirre inhabits the Forest Ridge (DS-MC1, Kirre), and halfling clans maintain defined forest territories (DS-JOURNAL, Halflings). This is an invented local branch route from Tyr, not a claim that any named landmark or exact distance is printed on a canonical map. The repository contains `tyr-region-hex.jpg` and `tyr-region-color.jpg`; their binary contents were not readable via the text connector in this phase. Canonical macro-placement is verified in the text only. Before using with a particular campaign, GM pins the roadhead to a compatible east-facing ridge approach on the actual regional map; if the map requires a longer approach, add travel days and provision stops, not extra arbitrary encounters. If Tyr is free in campaign continuity, use the post-Kalak Arena ministry as a secular employer (no divine spells automatically available), if the arena program permits live beasts, or relocate to a suitable city and re-audit the approach. No forced timeline retcon.

All local features below are new. No village, forest clan, or druid is presumed owned by Tyr. The arena commission does not confer safe passage. The forest-edge area is a local 4 x 4-mile sector; it is not the full Forest Ridge. A reported lone animal is the hook, not a guarantee. The default season is Sun Ascending, when the seasonal water conditions under Brutal's wilderness rules are less punishing; use actual campaign season if inserted. The expedition takes place on an old quarry track, not an implausible wagon route through uncut jungle.

## Local geography and access
See `../maps/GM-route-map.md` and `../maps/player-route-sketch.md`. Distances are along trails, not straight-line measurements. Route nodes have IDs that persist into the state file. Distances are one way; movement points (MP) from DS-RULES pp.88–89; main route uses the stated terrain costs even on tracks, conservatively, unless the campaign has an explicit road rule.

| Link | Length | Terrain | MP | Loaded access |
|---|---:|---|---:|---|
| T–F | 6 mi | scrub plains | 12 | cart; foot; pack |
| F–R | 6 mi | stony barrens | 12 | cart; foot; pack |
| R–S | 1.5 mi | mountains | 12 | foot/pack; no cart |
| S–B | 1.5 mi | mountains | 12 | foot/pack; no cart |
| B–C | 2 mi | forest | 6 | established pack trail |
| B–O | 0.6 mi | forest | 1.8 | foot, unladen pack if checked |
| O–C | 1.5 mi | forest | 4.5 | foot only, last part narrow |
| C–W | 0.75 mi | forest | 2.25 | foot only |
| C–D | 1 mi | forest | 3 | foot only |
| D–V | 0.8 mi | forest | 2.4 | foot only |
| B–V | 2.3 mi | mixed forest trail (use forest cost) | 6.9 | foot only; steep |

T: Tyr arena provisioning yard. Check written commission, NPC rosters, personal gear, charge water, cage dimensions and provisions. City is SAFE until departure. F: stone shelter at dry quarry turnout; no water, scrub forage nearby (not at the stony overnight site), overnight camp protected by rock lee. R: roadhead quarry station, staffed by two paid quarry workers independent of the expedition. Their sealed cistern and fodder allotment are contracted supply, not free treasure. Cart stops here. R–S–B: old engineered quarry mule/inix track; min width 12 feet at main bends, 10 feet at pinch; firm stone with two exposed bends, not a sheer climbing route. A 9.5-ft-long, 6-ft-wide cage envelope can pass only if the inix's actual rig remains within the envelope; check in fiction before moving. S: switchback shelter, no dependable water; has a 12 x 25-ft recessed cut and low windbreak. B: boundary spur and seasonal seep, exposed to rockfall on side trails; source normally flows in Sun Ascending. Old trail begins forest descent. C: forest staging camp, raised gravel bench 45 x 30 yd, shade, secondary seep 150 yd downhill (not a guaranteed spring), two ways for people to leave; only one pack approach. No cutting large live trees. O: overlook of ravine, narrow foot track, evidence vantage, no guarantee of quarry. W: seasonal drinking pool, animal trails converge; flooding risk; do not foul water. D: fallen-tree clearing where an animal may have fed, not a fixed encounter location. V: rocky vegetated ravine, narrow passage; bypass by B on foot, not a loaded transport route. The forest clan boundary runs along the far side of V; markings can be noticed and respected. See `living-world.md` for local residents. No automatic clan hostility.

## Transport decision and staff deployment
10 NPCs + 3 PCs (13 total): templar, foreman, four guards, two handlers, two drovers. One 800-lb-payload two-wheel cart, one draft kank; two trained inix each rated 2,000 lb payload (DS-RULES p.89). No riders assumed. Cart carries support provisions only and stays at R; a live adult quarry cannot safely be dragged down the ridge in a cart. The forest team uses a purpose-built demountable timber/bone cage/crate on one inix, second inix for freight. This is institutional gear with a prototype load specification, not a canonical magic item. A low-profile ventilated crate, internal nominal 9 x 5 x 5 ft, external envelope 9.5 x 6 x 6 ft, with transport frame and longitudinal orientation. It must be measured against the actual beast and access corridor before commitment; if crate inadequate, no guaranteed transport, negotiate alternative or withdraw. Crate capacity 700 lb live payload, dry mass 400 lb, frame/rigging included; quarry design estimate 450–650 lb (not canonical weight). No inix carrying live cargo over 1,500 lb operating target even though printed max 2,000 lb. Keep crate centered, no side-by-side riders, animal does not carry unbalanced live cargo without adjustment. See `capture.md` for restraint, crate security and crew actions.

R rear guard: one guard and one drover, kank, cart; quarry workers do not count as free replacement soldiers. Forward party: 11 humanoids (3 PCs, 8 NPCs), two inix. One remaining drover plus foreman/handlers can manage the two pack animals; confirm actual qualified personnel in `living-world.md`. At C normally leave one guard, one handler and drover with animals and supplies; field team 8 including PCs (adjust on player orders); this is not a compulsory split. Move extra personnel out of camp only at risk of leaving stock undefended. No automatic death for unattended camp.

## Daily schedule and movement accounting
Kank and inix each 15 MP/day per DS-RULES p.88. Main trail speeds are limited by animals, terrain and ordinary daylight/shade rest; no forced march for cart. A mixed party on foot may travel faster but logistics remain limited by pack movement. Default 10-hour march allowance is an upper bound; walk during cool hours and rest midday; if watches or weather reduce travel time, prorate MP and advance the clock. Planned 15 MP days are feasible only with enough hours and a willing animal; can use cool night/dawn/dusk hours on established tracks with illumination and competent drovers, not automatic. Shortened 12 MP day on loaded descent is a conservative module design allowance, not a printed movement penalty. This allowance assumes full normal march hours; prorate if fewer. A half-day of mountain/forest travel is possible by retaining fractional MP.

| Day | Activity | End |
|---|---|---|
| 1 | T–F, 12 MP, graze in scrub before shelter | F |
| 2 | F–R, 12 MP, refill and restock | R |
| 3 | R–S, 12 MP | S |
| 4 | S–B–C, 18 MP total; stop at B after 12 MP, check seep | B |
| 5 | B–C, 6 MP; establish camp, survey if time permits | C |
| 6–7 | two days hunt allocation; scout/capture when ready | variable/C |
| 8 | C–B (6 MP); verify load and water at B, start mountain only if safe | B |
| 9 | B–S, 12 MP | S |
| 10 | S–R, 12 MP, refill | R |
| 11–12 | R–F–T, 12 MP/day | T |
| 13 | one reserve day (can fall anywhere; never assume water appears) | — |

Plan for 12 travel/hunt days plus one reserve, not a one- or two-day excursion. Days 4/5 deliberately split an 18-MP leg, because 15 MP cannot cover it in one day. Dates are relative to departure; capture and return are not fixed events. If able to save a day (e.g., locate early), do so without penalty. No mandatory encounter each day. Schedule is a budget, not scripted outcomes. Give the employer enough lead time (e.g. event at least 16 days from departure, provisional) and inform players of contractual deadline; The signed deadline is day 14; see `economy.md`.

## Water / food / freight
DS-RULES pp.86–89 and Brutal wastes rules: human active 1 gal/day, shade/night can halve when conditions qualify, rest 0.5 gal, full metal armor doubles, half-giants multiply, thri-kreen lower. Baseline human-equivalent party; recompute for actual races and armor. Budget full active rate even for cool travel. Kank 2 gal/day, each inix 8 gal/day. Crated quarry 3 gal/day and 12 lb/day suitable animal feed are noncanonical planning estimates; handlers assess actual needs. Inix food 150 lb/day each; allow sufficient grazing in scrub, forest or verdant belt only. Kank 5 lb/day if no grazing. Human rations 2 lb/day module estimate. Water with containers 8 lb/gal under active house rules. No kank honey credited to baseline. All supplies employer property, not personal treasure.

### Staged stock and allocation
- City departure: 93 gal (31/day x 3 days), 900 lb inix fodder (three days), 15 lb kank feed, 78 lb rations, 400 lb crate, 250 lb shared gear. Total 2,387 lb; two inix and cart rated 4,800 lb combined. Cart payload 500 lb max on this manifest; remainder divided between inix. No riders assumed. Day 1 graze if possible but budget stored feed. Unused provisions remain employer property and are added to actual ledger.
- Roadhead R: 280 gal commissioned stored water; rear guard/drover + kank 40 gal (4/day x 10); forward dispatch 110 gal; combined return road party 102 gal (34/day x 3); 28 gal contingency. Inix fodder 2,400 lb: 1,500 forward (900 travel/contingency plus 600 cache), 900 return road. Rear team 50 lb kank food, 20 lb rations; forward 198 lb personnel rations (9 days x 22 lb), 108 lb suitable preserved quarry feed (9 days), return road 78 lb personnel rations, 15 lb kank food. Workers maintain independent stock; no unlimited water or feed. These are commissioned supplies brought by prior quarry traffic. If delayed beyond budget, negotiate more, ration according to rules, or abandon. No free stock respawn.
- R to B: carry 110 gal, 1,500 lb fodder. Days 3–4 require 54 gal and 600 lb fodder if no grazing. B receives 600 lb fodder cache for return; the remaining 300 lb reserve can be consumed in forest if necessary, but must be replaced or return load reduced to two days' feed. B/C spring yields 36/42 gal per 24 hours, respectively, in normal Sun Ascending conditions, measured before counting. Record partial collection by time spent, not entire day's production after a brief visit. Forage in forest requires adequate time and vegetation; if it fails, deduct fodder from stock. Cache location/security set by party and tracked, not immune to theft or spoilage. A Water Find success supplies only the finder under house rule, not the expedition.
- Return: target 90 gal at B (three days x 30 with quarry) and minimum 60 gal (two mountain days, no reserve; only reasonable if weather and animal condition permit). Aim for 900 lb fodder, minimum 600 lb for two days. If these minima cannot be secured, wait/refill while stock permits, use alternative water or leave the quarry; do not waive the requirement. R return road load 102 gal and 900 lb fodder for two days plus reserve. Quarry feed remaining is tracked from the original 108 lb; no refill assumption. At C and B reserve capacity 110 gal. Carrying capacity tested below.

### Worked water ledger — feasible nominal path, not a scripted outcome
At R after day 2 fill to 110 gallons. Assume capture late on day 7, charge full quarry ration that day conservatively. Collections below are within source throughput and allowed time; if actual hours/yields differ, recompute. Daily usage booked once at midnight. At C a 42 gal/day source yields about 7 gal per four-hour watch; B yields 6 gal/watch. Storage cap 110 gal; collection may occur before/after drinking and is limited by free capacity.

| Day | Start gal | Collect gal | Consume gal | End gal | Location |
|---|---:|---:|---:|---:|---|
| 3 | 110 | 0 | 27 | 83 | S |
| 4 | 83 | 12 | 27 | 68 | B |
| 5 | 68 | 12 | 27 | 53 | C |
| 6 | 53 | 42 | 27 | 68 | C |
| 7 | 68 | 42 | 30 | 80 | C |
| 8 | 80 | 24 | 30 | 74 | B |
| 9 | 74 | 0 | 30 | 44 | S |
| 10 | 44 | 0 | 30 | 14 | R |

Total 110 +132 collected −228 consumed =14 (four days at 27 and four at 30). No unbooked consumption. B return departure has 74 gal, two-day minimum plus 14 gal short reserve. To fill to 90, extra collection must exceed ongoing usage; an extra full day at B nets only 6 gal. Thus spending three extra days here for a full reserve generally costs more than it is worth. If route or weather is uncertain, refuse departure with this margin, refill from another demonstrated source or arrange actual resupply from R. If the quarry is caught early, more animal water/food consumed; if later, less. Roadhead and city budgets remain separate; return R has 102 gal for road dispatch and 28 unallocated at start. No guaranteed result on day 7.

### Weight audit (planning pounds, not exact individual encumbrance)
Forward dispatch R: water 880 + fodder 1,500 + rations 198 + crate 400 + quarry feed 108 + shared gear 250 = 3,336 lb. A: crate 400 + fodder 700 + water 320 + gear 130 = 1,550. B: fodder 800 + water 560 + rations 198 + quarry feed 108 + gear 120 = 1,786. Printed 2,000 lb each; no live load yet. Personal kits carried separately. At B return, representative planned live transport with 90 gal water, 900 lb fodder, 66 lb rations, 72 lb quarry feed, gear 250, crate 400, upper quarry estimate 650 = 3,058 lb. A: 400 crate +650 quarry +200 water +80 gear=1,330. B: 520 water +900 feed +66 rations +72 feed +170 gear=1,728. Both below limit; live A below conservative 1,500 target. Even 110 gal would add 160 lb and fit if properly distributed. Nominal ledger returns with 74 gal at B; 90 is load audit ceiling, not a magically attained stock. If injured person requires transport, reallocate and weigh; no sharing animal compartment. If quarry >700 lb or does not fit crate, stop and solve the transport issue rather than silently adjust beast. At R return road: 816 water +900 feed +78 rations +36 lb quarry feed for three days (add any actual surplus) +400 crate +650 quarry +250 gear +15 kank feed=3,145 lb. Cart available for redistribution (rated 800). Actual feed weight follows ledger, not maximum assumption.

### Food ledger checks
Nominal: R–B 600 lb fodder consumed; 600 cached and 300 retained. Days 5–8 assume forest grazing, with 300 lb contingency; if any of these days lacks grazing use reserve and arrive B with only 600 lb cached, enough for two mountain days but no fodder reserve. If >1 day fails grazing, extra feed must be sourced or retreat. At B return 900 lb if reserve intact, 600 minimum. Return days 9–10 use 600 lb; reload at R. Quarry feed 108 lb supports days 5–12 (96 lb) with 12 lb reserve, or days 7–12 (72 lb) with 36 lb reserve. Personnel rations 198 lb forward support days 3–10 (176) plus one reserve day. Actual schedule/consumption logged; rear staff have 10-day stock and are expected at R days 3–10. R station itself must have contracted capacity before departure. No supplies or proceeds are free personal gains.

## Watches, hazards, and information
Use Brutal rules (6 four-hour watches, heat checks per hour of sun exposure, seasonal weather at dawn, water at midnight). R SETTLED but not necessarily SAFE; F/S WILD; forest edge C/B WILD while known, UNKNOWN off trail, V DEADLY only if active threat justifies. Provisional wandering odds 1-in-6 per WILD watch traveled or exposed, 1-in-6 each UNKNOWN watch, 1-in-4 DEADLY watch if selected; See `living-world.md` for terrain-specific tables and state-dependent outcomes. No random automatic fight; spoor, wildlife, weather and people are valid. Standard wagon breakdown 1% per day, 3% on stony barrens/rocky badlands/mountains per DS-RULES p.89; cart uses same rates provisionally. No wagon breakdown checks for pack inix, but actual rig damage from events persists. Roadhead crew can repair with appropriate proficiency/spares, no instant replacement. On bad weather, track loss of MP, use existing shelter. If C/B fail, plan turns back under same water accounting.

Regional player-safe sketch discloses known route, reported forest edge, not creature trail or concealed terrain. GM route map depicts all keyed features and optional sites, not quarry position. Tactical capture terrain sketches are keyed, no predetermined solution; detailed tactical grids are in `../maps/GM-tactical-sites.md`. Mark B cache/people, C stocks, quarry condition, time, personnel and actual route in state. Any choice to move site needs credible terrain and route, not a fixed script.

## Sources and limits
- `books/DS-TYR-city-state-of-tyr-1993.md`, p.4 and arena ministry passages (post-Kalak source used only for geography and alternate era; pre-Kalak commission original).
- `books/DS-JOURNAL-dark-sun-wanderers-journal-1991.md`, sections on Ringing Mountains and halfling hunting territories.
- `books/DS-MC1-monstrous-compendium-dark-sun-appendix-i-1992.md`, Kirre sheet (native habitat, eight-foot length).
- `books/DS-RULES-dark-sun-rules-book-1991.md`, pp.82–89: templars, wilderness, travel costs, animals, wagons; prices and wage audit in `economy.md`.
- `rules/house-rules-wastes.md`, `rules/house-rules.md`, `maps/README-GM.md` — wilderness, movement, XP, visibility; campaign-specific overrides apply.
- Map files listed at `settings/athas/PLAYER/maps/` but binary image cannot be read in current GitHub text connector. Local map is original schematic and unanchored to a specific canonical hex; no claim of visual verification. Quarry weight, crate, yields, route, loads, NPC assignment and timing are module assumptions; numbers may be adjusted at campaign import, never silently in play.

### Water scenarios (gallons, start R day 3 =110)
The following rows give end-of-day forward water after collection and consumption, using the source yields above. All collection requires enough actual hours, capacity and accessible water. Collection can be interleaved with consumption. The 90 gal target remains a reserve goal, not a mandatory number; minimum 60 loaded/54 unladen for B–S–R two days, plus any known extra exposure/race need. No minimum permits knowingly taking a route that will use more. Source uncertainty/weather can require an additional reserve or retreat. No departure if expected arrival stock negative.

| Scenario | d3 | d4 | d5 | d6 | d7 | d8 | d9 | d10 | Note |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|
| Nominal d7 capture |83|68|53|68|80|74|44|14|C 42/d6,42/d7; B24/d8; B departure 74; R d10 |
| Early d5 capture |83|68|50|62|74|68|38|8|C42/d6 and d7; B24/d8; extra feed reserve needed; R d10 |
| Abort no animal |83|68|53|68|65|38|11|—|C42/d6, B24/d7; R d9 |
| One-day delay at C, nominal capture |83|68|53|68|80|80*|74|44|B d9, S d10, R d11 14; d8 C collection capped; see note |

*Delay d8 C: start80; consume30, collect30 (less than available42 due capacity/actual timing); end80. May collect more with actual available storage; this example conservatively leaves stock unchanged. Forward rations 198 support d3–11 exactly; roadhead rear allocation d3–12 fits ten days; 108 quarry feed supports d7–13. Mountain feed minima still require 600; a second failed forage day threatens the return. During delay C must be able to graze, otherwise deduct 300 and recompute. Nominal return after one delayed day arrives city d13, still within d14 contract. A further delay is not guaranteed feasible; buy real supply or withdraw. One additional loaded day on dry S would consume 30, exceeding nominal 14 reserve; B departure 74 is not safe for known third travel day. Wait at functioning water source or arrange forward resupply before setting out. Under declared storm, do not treat min60 as safe. No water at S. Kank cart remains at R; no shortcut through forest with wagon.


For changed PC races/armor, recalculate daily rates, load and route before departure. One half-giant instead of a human adds 3 gal/day while active, or 24 gal across eight forward days; the 14-gal nominal reserve is insufficient. Unused outbound stock remains owned by the office and may be transferred only once, with a recorded destination.
