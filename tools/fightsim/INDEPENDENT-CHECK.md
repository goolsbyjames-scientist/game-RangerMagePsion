# fightsim — independent check (15 Nov 2026)

A second hand tested `fightsim.py`, the campaign profiles in
`campaigns/athas-freed-mul/GM-ONLY/research/sim/`, and the README, without
reusing the author's tests. The checks are in `independent_check.py` (56 of
them; about two minutes, `--quick` for twenty seconds). Every exact figure there
is worked from the book's rule in that file, then compared with a large sample;
a sample must land within 4.5 standard errors.

**Verdict.** The core arithmetic is right: attack rolls, the natural 20 and 1,
3/2 attacks, facing, the shield and Dexterity, the rear attack, Large attackers,
missile ranges and rates, saving throws, Table 58, overbearing, initiative and
Death's Door all reproduce exact figures. Two real defects were found in the
code, both about spells and initiative, and two stock profiles were short of a
Strength bonus the table leaves out of THAC0. All are fixed. One modelling
choice (shooters in a melee) can move a result by ten points and now says so in
the report. Numbers that rest on a reading, not a rule, are listed at the end.

---

## 1. Problems found, and what was changed

### Defects in the code

| # | What was wrong | Rule | Fix |
|---|---|---|---|
| 1 | **A tie in initiative cost a caster his spell.** On a tie everything is simultaneous, but the blows of a tie were resolved one by one, and a caster whose enemy's blow was resolved first in the same instant lost his spell. | PHB p.124 ("everything happens simultaneously ... before any results are applied"); PHB p.111 (lost if struck *before* it is cast) | `_round` now notes who had been struck before the instant began, and only that spoils a spell. |
| 2 | **Casting time was left out of side initiative.** It counted only in the optional group and individual modes. | PHB p.127 and DMG p.57, "Spellcasting and Initiative": the casting time "is added to the caster's initiative roll". It is not marked optional (the weapon-speed rule beside it is). | In side initiative a `Special(spell=True)` now adds its `speed` (the casting time). README assumption 16 rewritten. |
| 3 | **A failed saving throw did not spoil a spell.** | PHB p.111: "struck by a weapon or fails to make a saving throw before the spell is cast" | `_apply` marks the victim as struck on a failed save. |
| 4 | **A man with a missile weapon and no room round any enemy stood idle** (e.g. the seventh of seven archers set to close). | — (a gap) | He now shoots, into the melee if need be (PHB p.132). |

Checked by `independent_check.py` (sections 3 and 10) and pinned by five new
tests in `test_fightsim.py` (`IndependentCheckFixes`; 68 tests, all pass).

### A modelling choice that can hide ten points

Positions are one line of yards, so when the hero reaches a band of shooters he
stands on the spot of every one of them. By the author's assumption 17 a
shooter keeps shooting until a man engages *him*: the others loose point-blank
into the melee, half their shots at their own man. With six gith carrying slings
and spears who stand and sling, Rhule wins **99.5%**; if they draw spears when he
arrives, **90.0%**. With the README's archers (bows, daggers) it goes the other
way: 95.8% against 98.9%. Neither is a rule.

Changed: a new option `shooters_close` (default False, the author's behaviour),
and the report now prints a NOTE whenever the point-blank behaviour came into
play, so the GM is told to run it both ways. README assumption 17 and example 2
say so.

### Profiles (campaigns/athas-freed-mul/GM-ONLY/research/sim/profiles.py)

The NPC Master Table (DS-IT-NIB p.33, read by eye) prints damage "penalties &
bonuses included" and THAC0 that "does not include penalties or bonuses due to
Str or weapon material". So a classed NPC's Strength bonus to hit has to be
worked back from his damage (PHB p.19, Table 1, by eye; DS-RULES p.51, by eye).

| Line | Was | Now | Why |
|---|---|---|---|
| Slaver leader, F7, obsidian sword 1d8+1 | −2 | **−1** | 1d8, −1 for obsidian, so +2 from Strength: that is Strength 18 and nothing else, which is +1 to hit. `strength=False` gives the old −2. |
| Half-giant guard, F3, stone club 1d6+4 | 0 | **+2** | A club is "used normally" (DS-RULES p.51), as the profiles take every club and spear: +4 damage is Strength 18/76–90, +2 to hit. The other reading (the table charged the stone −1 damage, so 18/91–99, +2, less 2 for stone) gives 0: `to_hit=0`. The default is the more dangerous of the two. |
| Gith of the Blackspines, obsidian-headed spear 1d6−1 | 0 | **0** (unchanged) | If the table's note governs this line, both ways of explaining the −1 damage give −2 to hit (obsidian, or Strength 4–5). But the gith line has no class, is copied from a monster block (DS-JOURNAL p.93), and a monster's THAC0 is usually all-in. Left at 0; `spear_penalty=True` gives −2. |

`regression.py` passes the old values where it compares with the capability
file, so its sections 1–6 are unchanged; its new section 7 shows what the
changes are worth.

Rhule's own profile matches his sheet line by line (THAC0 18; club and spear +5,
1d6+11, 1d3+11 / 1d8+11 against Large, 3/2, speeds 4 and 6; AC 1 on hide 6,
small shield 1 and Dexterity 4, rear AC 6; 33 hp; saves 13/15/14/16/16, 11
against poison; +4 against mind-affecting spells; Wisdom 20 and Intelligence 19
immunities; regeneration 1 hp in 50 rounds; Armor Optimization 16; fists +5,
1–2 +10, two a round, ±4, one row, no shield). `independent_check.py` section 11
builds him again from the sheet and compares.

### README

Files and test counts; casting time and the tie in the rules table; the failed
save; the man with no room; assumptions 16–18; `shooters_close`; the Athasian
breakage rule and situational bonuses under "What it does not model"; how to
change one field of a stock profile with `dataclasses.replace`; example 3's new
figure; this check under "How far to trust it".

---

## 2. How the headline numbers moved

| Fight | Before | After | Cause |
|---|---|---|---|
| README example 3, priest (*light*, casting time 4) and two thugs | 58.5% | **67.6%** | defects 1 and 2 |
| README examples 1, 2 and the rest of 3 | — | unchanged | |
| `regression.py` sections 1–6 (all the capability file's figures) | — | unchanged, to the decimal | no stock line casts or shoots |
| Two half-giant guards (club) | 97.7% | **92.5%** | guards +2 |
| Three half-giant guards (club) | 78.4% | **53.1%** | guards +2 |
| Slaver leader alone | 99.1% | **98.2%** | −2 → −1 |
| Six gith (if the −2 reading is taken) | 93.5% | 99.3% | not applied |
| Eight gith (the same) | 64.1% | 92.8% | not applied |

Figures are Rhule's share of wins, by the book (shield by the attack, side
initiative), 10,000–20,000 fights each; the profile rows are `regression.py`
section 7 (`regression-output.txt`), whose sections 1–6 came out identical to
the record before the changes.

## 3. The two fights set up from the README alone

Both were written from the README and the books, without the campaign's
profiles (`independent_check.py` section 11). It was possible and clear; the only
thing the README did not say was how to give a stock profile a spell
(`dataclasses.replace`, now in the README).

**Two half-giant guards and a templar-wife who casts *light* at his eyes** (save
against spell or −4 to hit and 4 worse on AC for the fight; casting time 4):

| | he wins |
|---|---|
| two guards | 92.0% |
| two guards and the templar, no spell | 89.8% |
| two guards and the templar with *light* | **54.4%** |
| the same, and he goes for the templar first (`tactics=("leader", "focus")`) | 62.2% |
| the same, guards at 0 to hit (the other reading) | 78.0% |

Sensible: one 1st-level spell turns a fight he wins nine times in ten into a
coin toss, and the winning line runs through the templar.

**Six gith with slings and spears, closing from 60 yards:**

| | he wins |
|---|---|
| they close, slinging at half rate on the way (`fire_on_approach=True`) | 90.0% |
| the same, spear at −2 (the open reading) | 98.5% |
| they close without slinging | 95.0% |
| they stand and sling (`stance="shoot"`) | 99.5% — and the NOTE |
| they stand and sling, then draw spears (`shooters_close=True`) | 90.0% |

Sensible once the shooter question is seen; the 99.5% is the trap that the NOTE
now flags.

## 4. Determinism and speed

The same seed gives the same report (`to_dict()` compared). 10,000 fights of six
3rd-level gladiators against Rhule take about 2 seconds.

## 5. What was checked and found right

Against arithmetic in `independent_check.py`: `hit_chance` over 9,261 cases;
first-round kill at 13 or better; 3/2, 5/2 and 2 by round; the club dropping 20
hp and 3d10+3 by rounds 1–4 (exact dynamic programme); two on one with fixed
damage (1/4, 11/16); the duel under side initiative with ties and double
knock-downs (closed form); casting time 0 and 4; two to seven attackers round
him (front, flank, rear, the small shield's two frontal attacks, Dexterity lost
behind); four Large attackers of whom three reach him; `worst_round` (9.35 for
three gladiators, by hand); sling range bands and the bow's rate; a save of 13
with and without +2; three punching lines on Table 58 with the gladiator's ±4 and
the specialist's row, and the punch that cannot miss on a 1; overbearing by a
group (weakest number, +1 a man) and by a Large man (+4), pulled down then
pinned; Death's Door.

Read against the page images for this check: DMG p.57 (facing diagram), PHB p.19
(Table 1), PHB p.95 (Table 44 rows and Table 45), DS-RULES p.51 (materials and
breakage), DS-IT-NIB p.33 (NPC Master Table). Read from the text only, and found
to agree with the code: PHB pp.101, 111, 119–130, 132 and Table 58 (the author
read it by eye); DS-RULES pp.25, 44, 71; DS-WW p.29; PHBR5 Tables 7 and 8. The
saving-throw rows of PHB Table 60 used in the profiles were not re-read by eye
here (unchecked).

---

## 6. What a user must not trust

1. **Any fight with foes who carry both missiles and hand weapons**, until it has
   been run with `shooters_close` both ways (section 1). The report's NOTE says
   when it matters.
2. **Half-giants.** Size L (two spaces; three can reach him) or H (four spaces;
   one and two men) is open (rhule-capabilities.md q.16). Their +2 to hit is a
   reading; at 0 three guards are 78%, at +2 53%.
3. **Gith**, by about 6 points at six and 29 at eight, on the open −2 reading.
   `bestiary-people.md` §7.2 and §5.6 were sized with no penalty.
4. **Any Master Table line**: its THAC0 leaves Strength out. The slaver
   leader and the half-giant guard now carry it; the caravan guard (0 or +1) and
   the typical slaver (−2 to 0) remain readings, left at 0.
5. **Weapon breakage is not modelled** (DS-RULES p.51: obsidian, bone and wood
   break on a maximum-damage hit 1 time in 20). Rhule's club and spears are
   agafari wood; with a 1d6 weapon he breaks one about once in 120 hits, and he
   carries three. His foes' bone and obsidian break too, in his favour.
6. **Situational edges the profiles do not carry**: the gith's spring (+2 in the
   round they close, DS-JOURNAL p.93), a spear set against his charge (double
   damage), surprise, higher ground, the optional rule that gives a warrior one
   attack a level against foes under 1 HD (DMG p.57).
7. **His open mind.** No psionic combat. A telepath's *contact* then a power with
   no save (bestiary §4) is the hook `Special(check=, needs=)`, set by hand.
8. **The sting, the bee's THAC0 13, Rhule's fists without a shield, and his
   punching specialization after he dual-classes** are DRAFT rulings on his sheet;
   the simulator only carries them.
9. **A win is the last man standing.** No exit, no surrender, no flight. Under
   Death's Door, "dying, untended" is dead unless someone wants him alive.
10. **`worst_round`** counts blows only: add spells, powers, poison and missiles
    by hand.
11. **In a tie**, an effect landed by the side listed first (a *light*, a hold)
    still changes the other side's blows resolved after it in the same instant
    (README assumption 18). Small, and in favour of side A.
