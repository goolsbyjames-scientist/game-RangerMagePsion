# Table rules: how our Athas games play

From James's campaign template, the same in every game built from it;
never edit it in a game. A game's own `rules/rules.md` wins over this file,
and this file wins over `rules/house-rules.md` (James's shared rules) and
the books. Printed rules carry a page; *house* marks a number that is ours.
What changed in each template version: `CHANGES.md`.

Carried from Athas Human's rules of 13 Dec 2026 (after its session 2), less
what was that game's own (its human rule).

## 1. Experience and rewards

- **XP by the book** (DMG pp.46–48; DS-RULES pp.63–64): foes defeated, when
  they were a real threat (routed, surrendered or talked off counts); the
  DMG's individual awards (Table 33) and Dark Sun's class awards are all on.
  No XP for treasure. A level comes when the XP does.
- **Multi-class:** XP splits equally among the classes (PHB p.61); +10% on a
  class whose prime requisites are all 16+.
- **A module's awards are set in the module** (James, 11 Dec 2026): what each
  foe, goal and outcome is worth, depending on what he defeats or achieves
  there. When the GM places a module, the awards are checked against the DMG
  (pp.46–48), and written into its placement file if the module gives none.
  Paid at session end, said aloud. Failed tries, scouting and other people's
  successes pay nothing.
- **A level lands at rest**: after a night's sleep somewhere safe. No
  training for levels and no practice marks.
- **Rewards aren't only XP.** Coin, items, tools, a place, standing, a person
  who owes him. Said aloud.

## 2. Standing

- Per group or person: −3 hostile · −2 distrusted · −1 wary · 0 unknown ·
  +1 known · +2 trusted · +3 sworn. Each step is ±1 on reaction rolls with
  them, on top of Charisma (PHB p.25).
- It moves on his own deeds and on what is seen. Every change is told to him
  with its effect the turn it happens, and logged in `PLAYER/standing.md`.
- On Athas psionics are ordinary; shown wizardry is not (§7).

## 3. Dice and optional rules

- **Open dice.** When a die decides a hidden fact, the odds are said as it's
  rolled. Batch rolls are used in order; unused ones disclosed. The
  exception is the secret rolls of house rules §1 (Move Silently, Hiding,
  Direction Sense and the like): the number is said, the die is hidden.
- **Skills and ability checks:** house rules §1 (graded checks, untrained
  tries, familiar ground). A natural 20 rerolls when the number to roll
  under is 20 or more.
- **Reactions** of strangers and random encounters are rolled openly on DMG
  Table 59 (p.103), not chosen.
- **Critical hits and fumbles:** house rules §3. Here also: a snapped weapon
  stays snapped; a beast's fumble is a stumble or lost footing; Dark Sun's
  breakage on maximum damage still applies (DS-RULES p.51).
- **Power checks:** a natural 20 fails, costs half and brings the book's ill
  effect (house rules §5). The first time he uses a power, its 20 result is
  said with what it does (CLAUDE.md §5, no safe tries). Exact-score bonuses
  are on (PHBR5 ch.1).
- **Contact on a 20:** that mind is closed to him for 4 rounds, not until his
  next level.
- **Death: Hovering on Death's Door** (DS-RULES p.71): at 0 hp unconscious,
  losing 1 a round; tended for a round, the loss stops; dead at −10. A *cure*
  then restores only 1 hp and nothing more works until a full day's rest.
- **Initiative:** side 1d10 for ordinary fights; individual with speed
  factors for duels and boss fights.
- **Movement on a map:** MV in 5-ft squares and still attack, or double that
  doing nothing else. Difficult ground costs 2.
- **No rule?** An ability check, graded as house rules §1, the number said
  before the roll.
- **Components:** ordinary ones are on hand; anything with a price must be
  found or bought.

## 4. The status line, zones and gear

Every reply in play ends with two bracketed lines:

    [12 Octavus, Sun Ascending · late afternoon · the Kilns, Nibenay · WILD, 1 in 6 a watch · 125°, hot wind]
    [hp 28/33 · PSP 110/139 · spells 3/4 · water 2½ gal (2 days) · road set · sun-sick]

In a safe place it shrinks to what still matters. It shows only what the
character can see or count. In a fight the round's status lines replace the
second line.

| Zone | What it is | Heat, weather, wandering |
|---|---|---|
| SAFE | walls and a roof he trusts, water at hand | none |
| SETTLED | held streets, a caravan, a guarded road | heat only if he works in the sun; people's business |
| WILD | open country or ruins someone with him knows | full, odds shown |
| UNKNOWN | ground nobody with him knows | full; no known water or shelter |
| DEADLY | a nest, the silt, a storm's heart, a taken quarter | full, a check every watch |

**Gear sets:** the sheet names up to four (city, road, fight, camp): what's
worn and carried, AC, movement, and whether it counts as protected from heat.
What isn't in his set isn't on him. The GM never changes his set; he can give
a standing order ("road set outside the walls").

## 5. Heat, water and weather

**The year** is the Merchant's Calendar (DS-IT-NIB p.8): 375 days, three
seasons. *House* heat by season: Sun Ascending peaks 110–119°; High Sun 130°,
150° in Flagstaad, Zenalia and Dominary; Sun Descending 120–129°, wells
failing. Mornings 100–109°, midday 110–119°, nights 40° or less.

**Heat** (DS-DT p.80): a Constitution check each hour active in the sun
outside SAFE; none in shade at rest or at night. A watch's checks are one open
batch and one line; in montage, heat and water are one line a day.

| Heat | Unprotected: check, damage | Protected (robes, headcloth) |
|---|---|---|
| 100–109° | −2/−3, 1d3 | 0, 1d2 |
| 110–119° | −4/−5, 1d4 | 0, 1d3 |
| 120°+ | −6, 1d6 | −1, 1d4 |
| 140°+ (*house*) | −8, 2d6 | −3, 1d6 |

The third failure in a day: sun-sick, −2 on Int and Wis checks until eight
hours' rest out of the heat. Metal armour in daytime combat: +1 THAC0 each
round after the first; collapse after rounds equal to Con (DS-RULES p.52).

**Water** (DS-RULES pp.86–87), tracked daily outside SAFE: a gallon a day
active, ½ resting, halved for a day in shade or travelling by night, doubled
in metal armour. At midnight, short by half or less: −1d4 Con; short by more:
−1d6. Losses add up; Con 0 is death. A full day's ration gives back 1d8.
Heat Protection halves the need; Water Find finds a day's water once a day.
A gallon with its skin weighs 8 lb. Costs are said as certain before he
chooses.

**Weather:** at dawn outside SAFE, d20 openly (Sun Ascending +0, High Sun −2,
Sun Descending +2):

| d20 | Sky | Effect |
|---|---|---|
| ≤11 | still, clear | the heat alone |
| 12–15 | hot wind, blowing sand | sight 100 yd; missiles −1 to −3 by range |
| 16–18 | sandstorm, 2d6 hours | sight 50 yd; melee −2, missiles −2/−4; ⅔ speed; a Survival check each hour or lost |
| 19 | driving storm, 2d12 hours | sight 10 yd; melee −4; ⅓ speed; 1d6 an hour in the open: take cover |
| 20+ | the region's killer | silt storm near the Sea of Silt; salt storm on the Ivory Plain; a storm of 1d6 days in open desert; flash floods in Sun Ascending |

Unshielded eyes in a storm (DS-DT p.80): d6, 1 blinded, 2–3 half-blinded.
Anyone raised in the wastes sees a storm wall 1d6 turns out. Powers that
answer heat, thirst and storms: `rules/reference/wastes-powers.md`.

## 6. Cities and the land

**The dying cities** (James, 3 Dec 2026): cities are far bigger than their
people; about half of each is still lived in. Every quarter lives on a named
water source; whoever holds the water holds the quarter.

| Quarter | What it is | Zone |
|---|---|---|
| Held | people, markets, the king's law, water | SETTLED; SAFE behind a trusted door |
| Failing | half-empty, water going bad | SETTLED by day, WILD by night |
| Dead | abandoned: scavengers, squatters, beasts | WILD, or UNKNOWN |
| Taken | the dead walk it, or something hunts there | DEADLY |
| Yards | worked by day, empty at night | SETTLED by day, WILD by night |

**Power decides safety** (James, 5 Dec 2026): "whether an area is safe or not
depends upon how powerful you are." Farms and villages are walled compounds
that shut at dusk; nothing moves between them unguarded; templars patrol the
routes. Only bands strong, fast or stealthy enough roam the open land, and
each has an answer to what keeps it alive. The world is getting harsher every
year.

**Beasts:** a group is never smaller than half the book's largest number; a
hungry beast's morale is 2 better; one wandering check in six comes from the
wilder ground next door.

**Potions** are fruits (DS-RULES p.75): eaten in a round; only *identify*
tells which.

## 7. Casting in front of people (*house*, first pass)

House rules §4: **who sees decides**, and the cost is known in advance;
Somatic Concealment and the unseen preserver's XP are there too. Here "a
town or quarter" is a held or failing quarter of the city, and "the
authorities" are the templars. Psionics draw no such reaction.

## 8. Psionics

- PHBR5 and DS-WW as printed, except **clairsentience**, redesigned:
  `rules/reference/clairsentience.md` (senses paid by the hour, the turn or
  the round as their use suggests).
- **Tribal wild talent** and **Metamorphosis:** house rules §5.
- **Animal Affinity** (James, after Athas Human's session 1): a natural attack taken from
  the animal carries its poison and uses his own THAC0 with his Strength
  bonuses to hit and damage; it replaces his weapon attacks that round.
- **Wisdom vs. the mind** (James, after Athas Human's session 1): Wisdom's magical defence
  adjustment (PHB p.21) also applies to saves against psionic fear, charm and
  other mind-affecting psionic effects.
- Power summaries: `rules/reference/psionic-powers.md` (Grep it; never Read
  it whole). The printed page wins over a summary.
