# fightsim — odds for an AD&D 2nd Edition fight

A small fight simulator, so that the GM can put real numbers on a fight **before**
it is played: the threat check this table writes for every planned fight asks for
"his odds", "the worst plausible round" and "a winning line", and those should not
come from a throwaway script nobody else has checked.

It plays a fight between two sides round by round, thousands of times, and reports
each side's share of wins (with the sampling error), the hit points the winner has
left, the rounds it took, and — for one named character — how often he is down by
the end of rounds 1, 2 and 3 and how much he takes in each of them.

Standard library only. The same seed gives the same result, every time.

| File | What |
|---|---|
| `fightsim.py` | the simulator: one module, every rule cited where it is coded |
| `test_fightsim.py` | 68 tests: the simulator against exact arithmetic, and determinism |
| `independent_check.py` | a second, independent check written by another hand (about a minute) |
| `INDEPENDENT-CHECK.md` | what that check found, what was changed, and what not to trust |
| `examples.py` | the three worked examples below, runnable |
| `README.md` | this file |

A campaign keeps its own profiles and run scripts with the campaign, not here
(for example `campaigns/<id>/GM-ONLY/research/sim/`).

```powershell
. .\tools\env.ps1; & $VPY -W ignore tools\fightsim\test_fightsim.py     # about a minute
. .\tools\env.ps1; & $VPY -W ignore tools\fightsim\independent_check.py # about a minute
. .\tools\env.ps1; & $VPY -W ignore tools\fightsim\examples.py
. .\tools\env.ps1; & $VPY -W ignore tools\fightsim\fightsim.py fight.json --trials 20000
```

In a cloud session (the phone), the same runs with the standard library only,
from the repository root, with any fight file kept in `/tmp`:

```bash
python3 -W ignore tools/fightsim/fightsim.py /tmp/fight.json --trials 20000
```

**Marks used here and in the code.** A rule carries its book and page. **By eye**
means the number was read from the page image of the PDF. **DRAFT** marks a ruling
the books do not give: it is this simulator's assumption until the table rules
otherwise. All of them are collected in "Assumptions" below.

---

## Quick start

```python
import sys; sys.path.insert(0, "tools/fightsim")
from fightsim import Combatant, Attack, party, simulate, worst_round, quantile

hero = Combatant("Hero", hp=33, ac=1, thac0=18, shield="small", dex_ac=4,
                 attacks=[Attack("club", "1d6+11", damage_large="1d3+11", to_hit=5, rate="3/2")])
thug = Combatant("Thug", hp="3d10+3", ac=5, thac0=18,
                 attacks=[Attack("spear", "1d6+2", to_hit=1, rate="3/2")])

report = simulate([hero], party(thug, 4), trials=20000, seed=1, watch="Hero")
print(report.summary())            # the whole report as text
report.rate("A")                   # 0.38: side A's share of wins
report.margin("A")                 # 0.007: good to about that much either way
quantile(worst_round(hero, party(thug, 4)), 0.9)    # 23: the worst plausible round, exact
```

`simulate(side_a, side_b, trials, seed, **options)` returns a `Report`.
`play(side_a, side_b, seed, **options)` plays **one** fight and returns it blow by
blow: read one before trusting ten thousand. `worst_round(defender, attackers)` is
exact arithmetic with no dice at all.

---

## What it models

| Rule | Source | How |
|---|---|---|
| Attack roll: THAC0 less Armor Class, the die plus bonuses must reach it | PHB pp.119–120 | `thac0`, `ac`, `Attack.to_hit` |
| A natural 20 always hits, a natural 1 always misses | PHB p.121 | always on (punches excepted, below). **Not modelled:** this game's critical hits and fumbles (rules §3). Its odds leave out the doubled damage and chained attacks on a 20, and the lost attacks on a 1: real fights swing harder than it says, most of all for a side with few hit points. |
| Damage dice and bonuses; never less than 1 on a hit; a second line against Large targets | PHB p.139; Table 44, pp.94–95 | `damage`, `damage_large` |
| Attacks per round, 3/2, 2/1, 5/2: "once in the first round and twice in the second" | PHB p.127; Table 35, p.71 (by eye); Table 15, p.36 | `Attack.rate` |
| Several different attacks (claw, claw, bite) all come at once; second and later attacks with the same weapon come after everyone's first, in initiative order | PHB pp.126–127 | `Attack.count` for the first kind, `rate` for the second |
| Initiative: 1d10 a side, low first, ties simultaneous (a blow struck in a tie does not spoil a spell) | PHB p.124 | `initiative="side"` (default) |
| A spell's casting time added to the caster's initiative, in every mode | PHB p.127 "Spellcasting and Initiative"; DMG p.57 | `Special(spell=True, speed=casting time)` |
| Group initiative with weapon speed, size for natural weapons, casting time | PHB p.125, Tables 55–56 (by eye) | `initiative="group"`, `Attack.speed` |
| Individual initiative | PHB p.126 | `initiative="individual"` |
| Simple alternation, a fixed first striker, or everyone at once | — | `"alternate"`, `"a"`, `"b"`, `"simultaneous"` |
| Six spaces round a man: three front, two flank, one rear, filled in that order; a bigger attacker fills two or four | DMG p.57 and its diagram (by eye) | automatic; `Combatant.spaces` for a wall or a doorway |
| Rear attack: +2 to hit, no Dexterity bonus, no shield | PHB p.120 Table 51; DMG p.58; PHB p.101 | automatic from `dex_ac`, `shield` |
| Shields: buckler one attack a round, small "two frontal attacks", medium all front and flank, body 2 against missiles | PHB p.101 | `shield="small"` etc. |
| Missiles: range in yards, −2 medium, −5 long; rate of fire; ammunition | PHB p.131; Table 45, p.95 (by eye) | `kind="missile"`, `range`, `rate`, `ammo` |
| The approach: ten times the movement rate in feet a round; half of that and still strike; half speed and half rate of fire | PHB p.128 | `distance=`, `mv`, `stance`, `fire_on_approach` |
| Charge: half as far again, +2 to hit; no Dexterity bonus and 1 worse on AC; the other side −2 on initiative | PHB p.128 | `charge=True` |
| Firing into a melee: the victim is picked by lot, weighted by size | PHB p.132 | automatic; `fire_into_melee=False` to hold fire |
| A man with a missile weapon and no room round any enemy shoots instead of standing idle | — | automatic |
| Saving throws; an effect on a failed and on a made save: damage, half damage, out for N rounds, stunned, hindered, dead; onset time; a second save | PHB pp.133–135; Table 60, p.134 (by eye) | `Effect` |
| A spell lost if the caster is struck, or fails a saving throw, before it goes off; no Dexterity bonus while casting | PHB p.111 | `Special(spell=True)` |
| Punching: Table 58 by modified attack roll, damage, % K.O., stun 1d10 rounds; no automatic miss on a 1; 25% real damage and 75% temporary; unconscious at 0 | PHB p.129, Table 58 (by eye) | `kind="punch"` |
| The gladiator's 4-point modifier after the roll; the specialist's one-row shift | DS-RULES p.25; DS-WW p.29 | `adjust=4`, `shift=1` |
| An armed defender strikes first at +4 to hit and damage | PHB p.130 | automatic when the target holds a `kind="weapon"` attack |
| Overbearing: one roll for the group at the weakest attacker's number, +1 a man beyond the first, ±4 a size class, −2 a leg beyond two; pulled down, then pinned | PHB pp.129–130 | `kind="overbear"` |
| Morale: 2d10 against the rating, checked at 25% and 50% losses, at each loss after 50%, and when the leader falls; Table 50 modifiers | DMG p.71 (lists and legible rows by eye; see "Numbers read from the page") | `morale=True`, `Combatant.morale` |
| Hovering on Death's Door: down at 0, −1 a round, dead at −10, stopped by a round of tending | DS-RULES p.71 | `deaths_door=True`, `Combatant.tends` |
| Death at 0 otherwise; 50 points from one attack is a save against death | PHB p.141 | default; `massive_damage` |
| Regeneration, per round or per turn | the rate is the caller's, from the character's or the monster's sheet | `regen=(points, rounds)` |
| Tactics: focus fire, spread, the weakest, the strongest, the leader | — | `tactics=("leader", "focus")` |
| A check each round at a score, then an effect: the hook for a telepath on an open mind. A 20 always fails, a 1 always succeeds | PHBR5 §Table 1: ("Power Checks") | `Special(check=16, needs=2)` |
| A check at the start of the fight for one point of Armor Class | DS-RULES p.44 (Armor Optimization) | `ac_check=(16, 1)` |

## What it does not model

- **Psionic combat**: attack and defense modes, tangents, PSP costs. Use the contest
  hook for one power against one open mind, and work the rest by hand.
- **Wrestling** (the right-hand column of Table 58), holds, the sap, nets, lassos,
  mancatchers, and any other PHBR1 or Dark Sun capture kit except overbearing.
- **Maps and terrain**: positions are a single line of yards between the two sides.
  No cover or concealment (PHB p.132), no higher ground except as a flat `to_hit_mod`,
  no flying, no doors — except through `spaces`.
- **Surprise**, withdrawal, flight and pursuit, the free rear attack on a man who
  flees (PHB p.128), parrying (PHB p.133), called shots, two-weapon fighting as such
  (list the two attacks), weapon type against armor (PHB p.121), weapon breakage, a
  spear set against a charge, and the optional rule that gives a warrior one attack a
  level against creatures of less than one Hit Die (DMG p.57).
- **Spell lists**: areas, durations, Hit-Dice pools (sleep), reflection, magic
  resistance. A spell is whatever `Effect` you write for it.
- **Choices**. Everyone fights to the end unless morale breaks him. Nobody surrenders,
  bargains, changes weapon, drinks a potion or decides the fight is not worth it. A
  player would; so read "he loses 40%" as "he loses 40% if he stays and slugs it out".
- **Weapons that need magic to hit**, energy drain, fire and acid that do not
  regenerate, gauntlets (1d3), nonlethal blows with the flat of a sword (PHB p.130).
- **Athasian weapon breakage** (DS-RULES p.51): an obsidian, bone or wooden weapon that
  does its maximum damage breaks 1 time in 20. A man with a 1d6 weapon breaks it about once
  in 120 hits. Nobody's weapon breaks here; a man who carries a spare loses little by it, a
  man who does not loses his weapon.
- **Situational bonuses the profiles do not carry**: the gith's "spring" (+2 to hit in the
  round they close, DS-JOURNAL p.93), a spear set against a charge (double damage, PHB p.95),
  surprise. Put them in by hand (`to_hit_mod`, a second run) when they apply.

## Assumptions

Each is a DRAFT ruling: the book is silent or can be read two ways. Where there is a
switch, it is named.

1. **Which blows the shield meets.** PHB p.101 gives a small shield "two frontal attacks
   of the user's choice". The simulator spends it on the first two frontal attacks of
   each round. `shield_per="attacker"` is the looser reading — every blow of the first
   two men round him.
2. **A bigger attacker stands where his first space is.** A Large man in a front and a
   flank space attacks from the front.
3. **Smaller attackers take one space each**, however much bigger the defender. DMG p.57
   gives no figure. (Its own example — "one giant and two orcs" on a small creature —
   also does not fit its rule that an attacker one size larger takes two spaces.)
4. **Missiles come from the front**, and everyone moves before any blow or shot is
   resolved in a round.
5. **The armed defender's first blow** (PHB p.130) is one extra attack at +4/+4 against
   each unarmed attacker each round, with his first hand-held weapon. Against a group
   overbearing him as one roll he gets one such blow (`overbear_strikes="each"` gives one
   at every man). Creatures with natural weapons do not get it.
6. **Overbearing.** Pulled down, he fights on from the ground (attacks on him at +4,
   PHB Table 51) and gets up at the end of any round in which no attempt on him
   succeeded. One further success while he is down pins him, and a pinned man is out of
   the fight (`pin_after=`). The attempt is rolled against his full Armor Class.
7. **Punching.** The table row is the modified roll (PHB p.129), not the bare die. The
   Strength bonus is added to every row, the 0-damage ones too. The gladiator's modifier
   is exactly +4, 0 or −4. Temporary damage is split at the end, a half rounding down
   (PHBR1 p.82).
8. **Stunned** means unable to act, with attacks on him at +4. The PHB gives only the +4.
9. **A side has lost** when every member is down, fled, pinned or helpless at the end of
   a round. PHB p.120 lets a sleeping or held man be "slain automatically" once no other
   fighting is going on.
10. **Morale** is one 2d10 roll for the side per check, read against each member's own
    rating, at the end of the round. "Most powerful ally killed" is applied when the
    combatant marked `leader` is down. A side whose enemy is already beaten does not check.
11. **Death's Door applies to everyone** in the fight when it is on. It changes nothing
    about who wins unless somebody `tends`.
12. **The 50-point massive-damage save** stays in force with Death's Door
    (`massive_damage=False` to drop it).
13. **Saving throws** have no automatic success or failure on a 20 or a 1. "Half damage"
    rounds down.
14. **A rate under one** (a heavy crossbow's 1/2) starts loaded: rounds 1, 3, 5.
15. **Regeneration** works only while he is on his feet, and on every kind of damage.
16. **In side initiative** only the charge modifier and a spell's casting time (PHB p.127,
    which is not an optional rule) are applied; a combatant's own `init_mod`, weapon speed,
    and the speed of a breath or an innate power count in the "group" and "individual" modes.
    A spell that takes a round or more goes off "at the end of the current round": give it
    `speed=10` or more.
17. **A shooter** keeps shooting until an enemy engages *him*; he does not draw steel to
    help a friend, and keeps loosing into the melee while an enemy stands on his spot
    fighting someone else. `shooters_close=True` makes him draw steel as soon as an enemy
    reaches his spot. Neither is a rule, and they can differ by ten points either way
    (six gith with slings and spears who stand and sling: 99.5% for the hero, 90.0% if they
    draw spears when he arrives; the archers with daggers of example 2: 95.8% against
    98.9%). **Run both** when the foes carry missiles and hand weapons. The report prints a
    NOTE whenever the first behaviour came into play.
18. **A tie in initiative** resolves the blows in the order the sides are listed, but
    everyone with the same number still acts (PHB p.124) and a caster struck in that same
    instant keeps his spell. An effect landed in a tie (a *light*, a hold) can still change a
    blow resolved after it in the same instant: a small edge to whoever is listed first.

---

## Describing a combatant

A combatant is a `Combatant(...)` in Python or the same fields as a JSON object. Only
`name` and `hp` are required. A whole fight as a JSON file for the command line
(`"count"` makes copies; `trials` and `seed` may sit among the options):

```json
{"title": "One against four",
 "a": [{"name": "Hero", "hp": 33, "ac": 1, "thac0": 18, "shield": "small", "dex_ac": 4,
        "attacks": [{"name": "club", "damage": "1d6+11", "to_hit": 5, "rate": "3/2"}]}],
 "b": [{"name": "Thug", "count": 4, "hp": "3d10+3", "ac": 5, "thac0": 18,
        "attacks": [{"name": "spear", "damage": "1d6+2", "to_hit": 1, "rate": "3/2"}]}],
 "options": {"watch": "Hero", "initiative": "side", "trials": 20000, "seed": 1}}
```

`fightsim.py fight.json` prints the report; `--show` prints one fight blow by blow;
`--json` prints the report as JSON.

To change one thing on a stock profile (give a templar a spell, a guard +2 to hit), copy it
with `dataclasses.replace`, which keeps every other field:

```python
from dataclasses import replace
templar = replace(stock_templar, leader=True,
                  specials=[Special("light", light, spell=True, speed=4)])
```

### Combatant

| Field | Default | Meaning |
|---|---|---|
| `name` | — | must be unique in the fight; `party(spec, 4)` makes "Thug 1" … "Thug 4" |
| `hp` | — | a number, or dice rolled afresh for every fight: `"3d10+3"` |
| `ac` | 10 | his **full** Armor Class to the front, shield and Dexterity included |
| `thac0` | 20 | before bonuses (PHB Table 53, p.121; DMG Table 39, p.53) |
| `attacks` | none | list of `Attack`. All hand-to-hand ones are used every round he is in reach; missiles when he is not |
| `size` | `"M"` | `T S M L H G` |
| `mv` | 12 | movement rate; MV 12 is 40 yards a round, 20 and still strike |
| `shield` | none | `"buckler"`, `"small"`, `"medium"`, `"body"`; its point is already in `ac` |
| `dex_ac` | 0 | how many points of `ac` are Dexterity; lost to rear attacks, casting, charging |
| `spaces` | 6 | open spaces round him: 6 in the open, 5 back to a wall, 3 in a doorway |
| `legs` | 2 | for overbearing |
| `saves` | none | `(13, 15, 14, 16, 16)` in the book's order, or a dict with keys `ppd rsw pp breath spell` |
| `save_bonus` | `{}` | bonus to his save die by effect tag: `{"poison": 2}` |
| `immune` | `()` | effect names or tags that do nothing to him; `"ko"` stops instant knockouts |
| `morale` | none | rating 2–20; none = never checks. Never rate a player character (DMG p.71) |
| `morale_mod` | 0 | Table 50 modifiers the simulator cannot see (alignment, Hit Dice, home ground) |
| `leader` | false | the 'leader' tactic goes for him; his fall is a morale check for his side |
| `regen` | none | `(points, every how many rounds)`: `(3, 1)` a round, `(1, 10)` a turn |
| `specials` | none | list of `Special`, tried in order before any attack |
| `stance` | `"close"` | or `"shoot"`: stand and use missiles until someone reaches him |
| `charge` | false | charge whenever that lets him strike a round sooner |
| `fire_on_approach` | false | advance at half speed and shoot at half rate instead of running |
| `back` | 0 | yards he starts behind his own side's line |
| `init_mod` | 0 | his own initiative modifier (PHB Table 55) |
| `to_hit_mod` | 0 | a standing modifier to all his attack rolls (PHB Table 51) |
| `ac_check` | none | `(score, bonus)`: a d20 check at the start; success makes his AC that much better |
| `tends` | false | spends his round on a dying ally (Death's Door) |

### Attack

| Field | Default | Meaning |
|---|---|---|
| `name` | `"weapon"` | for the blow-by-blow |
| `damage` | — | dice against Small and Medium, **all bonuses included**: `"1d6+11"`. For a punch, the bonus added to the table's 0, 1 or 2: `"10"` |
| `to_hit` | 0 | every bonus to the roll: Strength, specialization, magic, weapon material |
| `rate` | `"1"` | `"3/2"`, `"2"`, `"5/2"`, `"1/2"` |
| `kind` | `"weapon"` | `"weapon"`, `"natural"`, `"missile"`, `"punch"`, `"overbear"` |
| `damage_large` | none | dice against Large and bigger |
| `thac0` | none | if this attack uses a different THAC0 |
| `count` | 1 | identical attacks made in the same instant (two claws) |
| `speed` | none | weapon speed factor; left out, a natural attack uses size (Table 56) |
| `range` | — | missiles: `(short, medium, long)` in yards |
| `ammo` | none | missiles: how many; none = no limit |
| `effect` | none | an `Effect` that follows every hit |
| `adjust` `shift` `prefer` `pull` | 0, 0, `"damage"`, false | punches only. `adjust=4`: he may add or take 4 after seeing the roll; `shift=1`: he may move the result one row; `prefer="ko"` takes the best K.O. row instead of the most damage; `pull=True`: no damage, the K.O. chance stays |

### Effect — poison, spell, breath, power

```python
Effect("venom", save="ppd", fail={"damage": "4d6"}, tags=("poison",))
Effect("fireball", save="spell", fail={"damage": "5d6"}, made={"half": True}, tags=("dodge",))
Effect("hold person", save="spell", save_mod=-2, fail={"out": "6"}, tags=("mental",))
Effect("light in the eyes", save="spell", fail={"hinder": {"to_hit": -4, "ac": 4}})
Effect("class E poison", save="ppd", fail={"dead": True}, made={"damage": "20"}, tags=("poison",))
Effect("sleep", fail={"out": "15"})                      # no save
```

`save` is one of `ppd` (paralyzation, poison, death magic), `rsw` (rod, staff, wand),
`pp` (petrification, polymorph), `breath`, `spell`, or left out for no save. `save_mod`
is added to the victim's die. `fail` and `made` take `damage`, `half`, `out` (helpless
that many rounds: hit automatically), `stun`, `hinder`, `dead`, and `then` (a second
`Effect`). `delay="2d12"` is an onset time in rounds. The victim's `save_bonus` looks
at the effect's `tags`; his `immune` looks at its `name` and its `tags`.

### Special — something done instead of attacking

```python
Special("fireball", fireball, uses=1, targets="all", spell=True, speed=3)
Special("breath", breath, uses=3, targets="all", speed=1)
Special("ego whip", daze, check=16, needs=2, uses=None)    # the contest hook
```

`check=16, needs=2` means: each round roll 16 or less on d20 (a 20 always fails and a 1
always succeeds, PHBR5 §Table 1:); the second success delivers the effect; with
`uses=None` every later success delivers it again. That is contact and then a power,
or any other "contest, then effect". A failed check costs the round and nothing else.
A 20 is an ordinary failure, and a roll of the exact score does nothing special:
power-score results are not modelled.

The other fields: `uses` (default 1; `None` for every round), `targets` (`"one"`,
`"all"` or a number), `when` (the first round he may use it), `range` in yards,
`speed` (for a spell, its casting time, which counts in every initiative mode; for
anything else, group and individual initiative only), and `spell=True` for anything that
is lost if he is struck, or fails a save, before it goes off.

### Options to `simulate` and `play`

| Option | Default | Meaning |
|---|---|---|
| `tactics` | `("focus", "focus")` | side A's, side B's: `focus` (the enemies in the order listed), `spread`, `weakest`, `strongest`, `leader` |
| `initiative` | `"side"` | `side`, `group`, `individual`, `alternate`, `a`, `b`, `simultaneous` |
| `distance` | 0 | yards between the sides at the start |
| `watch` | none | the name to follow |
| `deaths_door` | false | DS-RULES p.71 |
| `morale` | false | make morale checks for combatants that have a rating |
| `shield_per` | `"attack"` | assumption 1 |
| `overbear_strikes` | `"one"` | assumption 5 |
| `pin_after` | 1 | assumption 6 |
| `fire_into_melee` | true | PHB p.132 |
| `shooters_close` | false | assumption 17 |
| `massive_damage` | true | PHB p.141 |
| `max_rounds` | 100 | a fight still going then has no winner |

The first-listed enemy is the one "focus" goes for, and the first-listed attackers take
the front spaces: **list a side in the order it comes at him.**

---

## Three worked examples

All three are in `examples.py`; the figures below are its output (20,000 fights, seed 1).
The hero is 33 hp, AC 1 (hide, small shield, Dex 18), THAC0 18, +5 to hit, club 1d6+11,
three attacks in two rounds. A thug is 3d10+3 hp, AC 5, +1 to hit, spear 1d6+2, 3/2.

### 1. One man against four of his own level

```
20,000 fights, seed 1
  side A wins  38.0%  (+/- 0.7)
  side B wins  61.7%  (+/- 0.7)
  no winner     0.4%  (both down in the same exchange, or still fighting after 100 rounds)
  rounds: average 5.4, half are over by round 5, nine in ten by round 8, longest 14
  hit points side A has left when it wins: average 10.6, middle 9, one win in ten with 2 or fewer, least 1
  hit points side B has left when it wins: average 41.8, middle 42, one win in ten with 17 or fewer, least 1
  Hero:
    down by the end of round 1: 0.0%   round 2: 5.2%   round 3: 13.9%
    damage taken in round 1: average 6.0, one fight in ten 13 or more, worst seen 29
    damage taken in round 2: average 10.9, one fight in ten 20 or more, worst seen 39
    damage taken in round 3: average 3.9, one fight in ten 10 or more, worst seen 30
    at the end: dead 62.0%, standing 38.0%

worst_round: average 12.7, one round in ten 23 or more, most possible 64, chance of 33 or more in the one round 0.91%
```

Reading it: he loses this fight more often than not, and when he wins he has about a
third of himself left. He cannot fall in round 1; the danger is rounds 2 to 4. Round 2
costs more than rounds 1 and 3 because 3/2 fighters strike twice in even rounds. With
his back to a wall (`spaces=5`) nothing changes — four men were never enough to get
behind him — but in a doorway (`spaces=3`) only three can reach him and he wins 51%.

The blow-by-blow shows where each number comes from: the first two blows of a round meet
the shield (AC 1), the rest do not (AC 2), and the fourth man starts on his flank and
steps to the front when one falls.

```
-- round 1 --
initiative: A 8, B 1
Thug 1 spear at Hero (front, AC 1): needs 16, rolls 9, misses
Thug 2 spear at Hero (front, AC 1): needs 16, rolls 15, misses
Thug 3 spear at Hero (front, AC 2): needs 15, rolls 5, misses
Thug 4 spear at Hero (flank, AC 2): needs 15, rolls 19, hits for 8
Hero club at Thug 1 (front, AC 5): needs 8, rolls 1, misses
```

### 2. Eighty yards of open ground and six archers

Six archers (1d8 hp, AC 8, THAC0 20, short bow twice a round for 1d6, 50/100/150 yards,
a dagger, morale 11) stand and shoot (`stance="shoot"`) while he crosses `distance=80`.

```
he walks in                                      he wins  95.8%; damage in rounds 1-3: 5.9, 3.7, 3.5; hit points left 17.0
he charges the last stretch (charge=True)        he wins  90.4%; damage in rounds 1-3: 5.9, 11.0, 2.1; hit points left 13.9
he charges, and they check morale (morale=True)  he wins  95.2%; damage in rounds 1-3: 6.0, 11.0, 0.8; hit points left 15.8; they broke in 91% of fights
```

Reading it: twelve arrows a round cost him about six hit points while the range is
open. Once he is among them the arrows go into a melee and half of them are aimed at
their own man (PHB p.132), which is why round 2 of the walk costs less. That is
assumption 17 at work: with `shooters_close=True` they draw daggers instead, and he wins
98.9% (daggers are worse than bows for them here; for spear-carrying gith it goes the
other way). The charge gets
his blow in a round sooner and costs him more than it gains: for that round he has no
Dexterity bonus and is 1 worse besides (PHB p.128), so the same arrows meet AC 6 and 7
instead of AC 1 and 2. With morale on, archers of rating 11 break in nine fights out of
ten; their first check comes when two of the six are down.

### 3. A sting, a spell and a mind

```
two wasps, no venom              he wins 100.0% (+/- 0.0), 29.3 hit points left, down by round 3:  0.0%
two wasps                        he wins  91.8% (+/- 0.4), 22.7 hit points left, down by round 3:  3.9%
priest and two thugs, no spell   he wins  84.4% (+/- 0.5), 15.8 hit points left, down by round 3:  1.6%
priest (light) and two thugs     he wins  67.6% (+/- 0.6), 16.0 hit points left, down by round 3:  3.6%
mind-beast, claws only           he wins  99.7% (+/- 0.1), 25.4 hit points left, down by round 3:  0.0%
mind-beast                       he wins  95.0% (+/- 0.3), 24.6 hit points left, down by round 3:  0.0%
```

- **The wasps** sting for 1d4 and the hit carries an `Effect`: save against poison or
  3d6 more. A fight he could not lose becomes one he loses one time in twelve.
- **The priest** opens with a `Special(spell=True, speed=4)`: save against spell or −4 to
  hit and 4 worse on Armor Class for the rest of the fight. One line on a spell list is
  worth 17 points of his odds. The hero goes for the priest first (he is listed first),
  and when the hero acts before the spell and hits, it is lost (PHB p.111). The casting
  time of 4 is added to the priest's initiative (PHB p.127), which gives the hero that
  chance far more often. (Before the independent check the casting time was left out of
  side initiative, and a tie cost the priest his spell: 58.5%.)
- **The mind-beast** uses the contest hook: `Special("mind grip", grip, check=16,
  needs=2)`. Two successful checks and he cannot act for 1d4 rounds, no save, while it
  claws him at +4.

Always run the plain version beside the one with the effect. The difference is the
size of the thing you are about to put in front of the player.

---

## Reading the output for a threat check

The threat check asks eight things. The simulator answers four of them.

**1. Roster — "the one move that kills or disables him, and his odds."** Put the move in
as an `Effect` or an attack and read `fate` ("at the end: …") and "down by the end of
round …". For a single save, do not simulate: his odds are (21 − number needed) × 5%,
and `hit_chance(thac0, ac, bonus)` gives any attack roll exactly.

**2. Projected resources.** Pass what he will really have: `hp=21`, not 33. A fight
he wins 85% fresh can be 50% at two-thirds.

**3. The worst plausible round — "every enemy's best move, average-bad dice. Is he
standing?"** Use `worst_round(defender, attackers)`. It is exact: every attacker who can
reach him uses his whole routine in the heavy round of any 3/2 rate, and the answer is
the full distribution of the damage.

```python
dist = worst_round(hero, foes)
quantile(dist, 0.9)             # one round in ten is this bad or worse: "average-bad dice"
chance_at_least(dist, hero_hp)  # chance that this single round puts him down from full
max(dist)                       # every blow lands for maximum
```

He passes the test if his projected hit points less the one-in-ten figure leave him
standing. Add by hand anything `worst_round` leaves out: spells, powers, poison, missiles.
It does not count an `ac_check` in his favor: the worst round is one where that failed.
The report's "damage taken in round 1 / 2 / 3" lines are the simulated version of the
same question, with initiative and his own kills in it; "worst seen" there is the worst
of all the fights run, not the worst possible.

**4. A winning line.** Change one thing and run it again: the wall at his back
(`spaces=5`), the doorway (`spaces=3`), the leader first (`tactics=("leader", "focus")`),
the other weapon, the charge, the foes' morale (`morale=True`). A winning line is a
variant he could choose, knowing what he knows, in which the odds are his.

**"His odds"** is side A's share of wins. Say it with its error: "51%, give or take a
point". Two things to keep in mind when saying it aloud:

- *A win is being the last one standing.* The simulator has no exit. The fights he
  "loses" are fights he stayed in. If the scene has an exit he can see, his real odds of
  living are better than the number, and how much better is the GM's judgment.
- *Under Death's Door "dying, untended" is dead* unless somebody there wants him alive.
  "Dying, tended" needs a combatant with `tends=True` on his side, or his side to win.

**How many fights to run.** The error on a share of wins is about 1/√trials: 2,500
fights are good to two points, 10,000 to one, 40,000 to half a point. Do not read a
difference of two points between two runs of 5,000 as a difference.

**What the number cannot see.** Anything in "What it does not model". If the fight turns
on a net, a psionic duel, a wall to climb or a man deciding to run, the simulator's
figure is the size of the slugging match underneath it and no more.

---

## How far to trust it

- **An independent check** (`independent_check.py`, written by a second hand without the
  tests below; findings in `INDEPENDENT-CHECK.md`): 56 checks against arithmetic worked from
  the books. It found two defects in the code (a tie in initiative spoiled a spell; casting
  time was left out of side initiative), one gap (a man with a bow and no room stood idle),
  and two stock profiles off by one or two to hit. All fixed; the tests below now pin them.
- **Tests** (`test_fightsim.py`, 68 of them, all passing): the rule tables against a
  second transcription; chance to hit for every THAC0, AC and bonus; the exact
  distribution of rounds to kill for one attacker and one defender; who strikes first
  under every initiative mode, against closed-form probabilities; the six spaces, the
  shield and the rear attack against exact expected damage; saving throws, onset times,
  punching rows, knockouts, overbearing, morale, Death's Door, regeneration, missiles,
  the approach and firing into a melee, each against a figure worked out independently
  in the test. A simulated figure has to land within 4.5 standard errors of the exact
  one. Determinism is pinned: the same seed gives the same report whatever ran before.
- **A second program.** The first campaign to use it re-ran its old hand-rolled
  procedure beside the simulator on its headline fights; with the rules set the same
  way the two agree to within sampling error.
- **One fight, read by eye.** `play()` or `--show` prints every roll: the number
  needed, the die, the Armor Class met and from where.

## Numbers read from the printed page

The text conversions of the scanned books drop table rows and misread digits, so the
numbers coded here were read from the page images:

- DMG p.57, the facing diagram: three front, two flank, one rear.
- PHB p.129, Table 58 (all 21 rows; column totals 29 and 161).
- PHB p.71, Table 35; PHB pp.94–95, Tables 44 and 45 (the rows used in examples);
  PHB p.125, Tables 55 and 56; PHB p.134, Table 60.
- DMG p.71: the list of when to check morale, and the unshaded rows of Tables 49 and 50.
  **The shaded rows of both tables are smeared in our scan.** The six Table 50 modifiers
  the simulator applies by itself were read from the clean reprint of the same table in
  the Spelljammer *Concordance of Arcane Space*, p.62 (SJ-CONC), and agree with what can
  be made out in the DMG; two of them (−2 for a quarter of hit points lost, −1 for a
  second check) are also confirmed by the worked example on DMG p.72. They are in
  `MORALE_MODS` at the top of `fightsim.py` if the table rules otherwise. Table 49's
  shaded rows (non-intelligent monster, the two "animal" rows, average 0-level human,
  mobs, militia, hirelings, henchmen) could not be read: take a creature's morale from
  its own sheet.
- Rule *text* quoted in the code (PHB pp.101, 111, 119–141; DMG pp.57–58, 65, 71–72;
  DS-RULES pp.25, 44, 71; DS-WW p.29; PHBR1 p.82) was read from the text conversions.
  The PHB, DS-RULES and DS-WW files are born-digital; the DMG and PHBR1 are OCR.
