# How the character was made: the rolls

Every roll that made the character, with its seed or its dice, so it can be
checked. Written at the build, 13 Dec 2026.

**The build (James):** **Savia**, a half-elf ranger/preserver/psionicist
(DS-RULES p.39: elves and half-elves may take fighter/mage/psionicist, with
ranger for fighter and preserver for mage). Father: a noble with land in the
Verdant Belt near the forest. Mother: of an elf tribe that moves through
that country. Savia grew up in both.

**Starting level** (DS-RULES, "Multi-classed Player Characters"; this game's
`rules/character.md`): 2,500 XP in each class, enough for 2nd level as a
preserver, so ranger 2 / preserver 2 / psionicist 2.

## Ability scores: best of 1,000,000 sets of 4d4+4 in order (DS-RULES p.2)

`tools/best-of-million-half-elf-rmp.py`, seed **3549828847**. The rule for
"best" is written at the top of the script, and was fixed before the roll:
a set fits if, after the half-elf's +1 Dex and −1 Con (DS-RULES p.3), it
meets ranger Str 13, Dex 13, Con 14, Wis 14 (PHB p.35), preserver Int 9
(DS-RULES p.27) and psionicist Con 11, Int 12, Wis 15 (DS-RULES p.37).
Fitting sets rank by the number of classes earning +10% XP, then the total,
then the lowest score, then Constitution.

94,571 sets fit. By that rule the winner was set #331,621: as rolled Str 17,
Dex 18, Con 18, Int 18, Wis 19, Cha 19 (adjusted Str 17, Dex 19, Con 17,
Int 18, Wis 19, Cha 19). Strength 17 is thin for a ranger, so the same
million sets were listed again for Str 19 or more (the script's `min_str`
argument: 2,483 sets, ranked by the same rule). **James chose set #838,952**
(13 Dec 2026), the best of that list:

| | Str | Dex | Con | Int | Wis | Cha | Total |
|---|---|---|---|---|---|---|---|
| Rolled | 19 | 17 | 19 | 19 | 17 | 17 | 108 |
| Half-elf (+1 Dex, −1 Con) | **19** | **18** | **18** | **19** | **17** | **17** | 108 |

+10% XP in all three classes (ranger Str, Dex, Wis 16+; preserver Int 16+;
psionicist Con, Wis 16+). A psionicist rolls no wild talent: only
characters who aren't psionicists are wild talents (DS-RULES p.37).

## Single rolls, made openly

One `python3` run, seed **2603902506**.

- **Hit points** (PHB p.61, multi-class): at first level each class's die,
  totalled and divided by three, plus Constitution's +4 (one class is a
  warrior, so Con 18 gives the warrior's bonus); at each later level that
  class's die divided by three (rounded down, at least 1), plus a third of
  the bonus (PHB p.61). The dice were rolled before the ability scores were
  chosen; only the Constitution bonus changed with the choice.
  - 1st level: d10 **1**, d4 **2**, d6 **6** = 9, ÷3 = 3, +4 = **7**.
  - 2nd level: ranger d10 **3** → 1; preserver d4 **3** → 1; psionicist d6
    **2** → 1 (minimum); plus three thirds of +4 = 4. **7**.
  - **14 hp.**
- **Starting money**, 5d4 × 30 cp (warrior, the best of the three classes:
  PHB p.89, DS-RULES p.51): **4, 2, 2, 2, 2** = **360 cp**. *Set aside:*
  the tribal psionicist kit starts with only 3d4 × 15 cp, spent on tribal
  gear (DS-WW p.28), and a multi-class character takes every kit's
  hindrances (house rules §2). Rolled openly in its place, seed
  **62273088**: **4, 1, 1** = **90 cp**.
- **Starting age**, 15 + 2d4 (half-elf, DS-RULES p.18): **4, 1**, so **20**.

## Tribal wild talent: from 1,000,000 rolls on DS-WW Tables I–VII (pp.94–95)

The tribal psionicist kit (DS-WW p.28) rolls an extra wild talent; house
rules §5 lets it come before the class powers are chosen.
`tools/best-of-million-wild-talent-rmp.py`, seed **1104975447**. Its rule
for "best", fixed before the roll: James's wanted powers first (Telempathic
Projection; Time Duplicate; Animal Affinity or Metamorphosis), then the most
wild-talent PSPs (PHBR5, Wild Talents: each power and prerequisite once,
plus four rounds of upkeep), then the most powers. The first run misread
Contact's cost; the same seed was ranked again with it read right (the same
million rolls).

By that rule the winner was roll #279,375 (Animal Affinity, Telempathic
Projection, Lend Health: 90 PSPs, two wanted powers; 8 rolls in the million
hit two, none all three). Shown the other results from the same million,
**James chose roll #729,083 instead** (13 Dec 2026), for its PSPs:

- Table I, 71: Telepathy. 98: roll again here and on Table I.
- Telepathy, 86: **Telempathic Projection** (bringing **Contact** and
  **Mindlink**).
- Table I, 65: Psychoportation. 00: roll again here, and on Table VII until
  a psychoportation science comes.
- Psychoportation, 69: **Shadow Walk.**
- Table VII (nine rolls), 74: **a psychoportation science of choice**.
  James chose **Planar Transposition** (bringing **Summon Planar Energies**,
  **Summon Planar Creature** and **Teleport**).

Wild-talent PSPs (each once, plus four rounds of upkeep where it can be
maintained): Contact 3 + 4×1 = 7; Mindlink 0 + 4×8 = 32; Telempathic
Projection 0 + 4×4 = 16; Shadow Walk 9; Teleport 10; Summon Planar Energies
32; Summon Planar Creature 45; Planar Transposition 65 + 4×1 = 69. **220**,
added to her psionicist PSPs (DS-WW p.28).

## Animal Affinity (her psychometabolic science): James's own d20

The animal is fixed by a d20 on the Athasian table (DS-WW p.45, replacing
PHBR5 p.50's). James rolled **12: razorwing** (13 Dec 2026).

The razorwing (DS-MC1): a slate-grey silt-basin hunter like a small pterrax,
with bone-white razor edges on 8-foot wings. AC 3 in flight, 6 hovering or
grounded; MV 3, fly 30 (B) by psionic flight, glide 24 (E); HD 4; THAC0 17;
attacks wing 2d4 / wing 2d4 / bite 1d4 (only one wing can strike a man-sized
victim, both a large one); double damage on wing hits that surprise; foes
−2 on surprise rolls.

Power score Con −4 = 14. Cost 15, then 4 a round; one attribute at a time,
and switching pays the 15 again with a new check (PHBR5 p.50). An attack
taken from it uses her own THAC0 and Strength bonuses and replaces her
weapon attacks that round (table rules §8).

**The razorwing's hit points**, for when she takes that attribute: 4d8,
rolled once and fixed (this game's rules: they add to her own). One
`python3` run, seed **4191038821**: **2, 2, 1, 3** = **8**.

## Level 3 in all three classes (night of 4/5 Thaumast, Varreth city house)

Hit points (PHB p.61, as at 2nd level: each class's die ÷3, rounded down,
at least 1, plus a third of Con's +4 each), one open `python3` run:
ranger d10 **7** → 2; preserver d4 **3** → 1; psionicist d6 **1** → 1;
+4. **+8: 22 hp.** THAC0 18 (ranger 3). PSPs +12: 275. Spells: two 1st, one
2nd. Tracking +1 (PHB, every three ranger levels); Move Silently and Hiding
+1 (house rules §1, every two levels in the class). Saves unchanged (the
best of warrior 3, wizard 3, psionicist 3).
Choices (James, 5 Thaumast): Survival in sandy wastes; weapon slot short
sword (bone); nonweapon slot Rejuvenation; Metamorphosis (science), Flesh
Armor and Heightened Senses (devotions, all psychometabolism); Invisibility
for the almanac (DMG, a new spell level: learn roll d100 **72** on 95%,
learned).

## Ranger 4 and psionicist 4 (night of 8/9 Thaumast, Chamkar Varreth)

Hit points as at 3rd level (each levelling class's die ÷3, rounded down, at
least 1, plus a third of Con's +4 for each: 2⅔, rounded up to 3, DRAFT in
her favour), one open `python3` run, seed **1264063333**: ranger d10 **3** →
1; psionicist d6 **2** → 1 (minimum); +3. **+5: 27 hp.** THAC0 17 (ranger 4).
PSPs +12: 287. Move Silently and Hiding +1 (house rules §1, ranger 4).
Tracking, saves and proficiency slots unchanged. Psionicist 4 (PHBR5 Table
4): two devotions. Explorer: one Survival terrain. Choices: James.

## Preserver 4 (night of 12/13 Thaumast, the forest-edge depot)

Hit points as before (the levelling class's die ÷3, rounded down, at least
1, plus a third of Con's +4: 1⅓, less the ⅓ rounded up in her favour at
ranger 4 / psionicist 4, so +1 and the full level's bonus totals 4), one
open `python3` run, seed **2014609569**: preserver d4 **4** → 1; +1. **+2:
29 hp.** Spells a day: three 1st, two 2nd (PHB Table 21). No new spell
level, so no free spell (DMG). Saves, THAC0, PSPs and proficiency slots
unchanged. Same run: weather 13 Thaumast d20 **1**.
