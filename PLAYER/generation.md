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

94,571 sets fit. Winner, set #331,621:

| | Str | Dex | Con | Int | Wis | Cha | Total |
|---|---|---|---|---|---|---|---|
| Rolled | 17 | 18 | 18 | 18 | 19 | 19 | 109 |
| Half-elf (+1 Dex, −1 Con) | **17** | **19** | **17** | **18** | **19** | **19** | 109 |

+10% XP in all three classes (ranger Str, Dex, Wis 16+; preserver Int 16+;
psionicist Con, Wis 16+). A psionicist rolls no wild talent: only
characters who aren't psionicists are wild talents (DS-RULES p.37).

## Single rolls, made openly

One `python3` run, seed **2603902506**.

- **Hit points** (PHB p.61, multi-class): at first level each class's die,
  totalled and divided by three, plus Constitution's +3 (one class is a
  warrior, so Con 17 gives the warrior's bonus); at each later level that
  class's die divided by three (at least 1), plus the bonus split three
  ways (+1).
  - 1st level: d10 **1**, d4 **2**, d6 **6** = 9, ÷3 = 3, +3 = **6**.
  - 2nd level: ranger d10 **3** → 1+1 = 2; preserver d4 **3** → 1+1 = 2;
    psionicist d6 **2** → 1 (minimum) +1 = 2. **6**.
  - **12 hp.**
- **Starting money**, 5d4 × 30 cp (warrior, the best of the three classes:
  PHB p.89, DS-RULES p.51): **4, 2, 2, 2, 2** = **360 cp**.
- **Starting age**, 15 + 2d4 (half-elf, DS-RULES p.18): **4, 1**, so **20**.
