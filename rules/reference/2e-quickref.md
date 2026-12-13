# AD&D 2nd Edition — procedures quick reference

Everything the DM touches in a normal session. Roll-high unless noted.

## Attacks (THAC0)

> **To hit:** d20 ≥ **THAC0 − target's AC**

AC counts **down** from 10 (unarmored). Lower AC is harder to hit.
Natural **20 always hits**, natural **1 always misses**.

| | |
|---|---|
| Fighter THAC0 | 20 at 1st level, improves 1 per level |
| Cleric | 20 at 1st, improves 2 per 3 levels |
| Thief / Bard | 20 at 1st, improves 1 per 2 levels |
| Wizard | 20 at 1st, improves 1 per 3 levels |

Modifiers: Strength hit bonus, magic weapon, specialization (+1), point-blank
missile (+2), rear attack (+2, and target loses shield), target prone (+4),
cover (−2 to −8), firing into melee (−4).

**Common AC:** plate 3 · splint/banded 4 · chain 5 · scale 6 · studded 7 ·
leather 8 · none 10. Shield −1. Dex defensive adjustment applies.

## Saving throws

Five categories. Roll d20 ≥ the number on the class table.

1. **Paralyzation, Poison, Death Magic**
2. **Rod, Staff, Wand**
3. **Petrification, Polymorph**
4. **Breath Weapon**
5. **Spell**

A 1st-level **warrior** (fighter, paladin, ranger) saves
**14 / 16 / 15 / 17 / 17** across those five, in that order.

Magic resistance is checked *before* the save. "Save for half" means half damage
on a success.

## Initiative

Each round: **each side rolls 1d10. Low roll acts first.** Modifiers are added
to the roll (so they make you *slower*):

- Weapon **speed factor** (dagger 2, long sword 5, two-handed sword 10)
- Spell **casting time** (a 1st-level spell is usually 1)
- Hasted −2, slowed +2, surprised actor loses the round

A round is **one minute**. Declare intent, then roll, then resolve in order.

## Surprise

Roll **1d10** per side. **Surprised on 1–3.** A surprised side loses that many
segments — practically, one round of being acted upon freely, with rear-attack
bonuses available. Modifiers: silenced or invisible attackers −2 to −4 on the
victim's roll (easier to surprise); an alert, listening party +2 to its own.

## Ability checks

> Roll **d20 ≤ the ability score**. Lower is better here.

Apply a modifier for difficulty (−4 very hard, +4 easy) to the *score*, not the
roll. Use this for anything the rules don't cover: forcing a door is Strength,
holding your breath is Constitution, recalling a fact is Intelligence.

**Thief skills** are percentile (roll d100 ≤ skill). 60 discretionary points at
1st level, 30 per level after, 95% cap in any one skill.

## Movement

| Context | Rate |
|---|---|
| Overland | **MV × 2 miles per day** (MV 12 human → 24 miles) |
| Forced march | +50%, then a Con check or take fatigue |
| Terrain | forest/hills ×½ · mountains/swamp ×⅓ · road ×1½ |
| Tactical grid | **MV in 5-ft squares per round** (`rules/table-rules.md` §3) |

Encumbrance steps down MV by Strength-based weight bands:
unencumbered → light (−1 band) → moderate → heavy → severe. Heavy and worse also
cost you attack and AC penalties.

## Light and time

Torch 15-ft radius, 1 hour. Lantern 30-ft, 4 hours per flask. Infravision 60 ft
(no reading, no detail, heat only). A **turn** is 10 minutes of exploration;
check for wandering monsters roughly 1 in 10 per turn.

## Rest, healing, and spells

- **Natural healing:** 1 hp per full day of rest. After a week of complete bed
  rest, 3 hp per day. Con bonus applies at high scores.
- **Wizards** memorize from a spellbook: 8 hours' sleep, then **10 minutes of
  study per spell level**. A cast spell is gone from the mind.
- **Priests** pray for spells; 1st–3rd level need 15 min/level of prayer.
- **0 hp = dead** by the book (PHB p.141); on Athas our games use Hovering
  on Death's Door instead (`rules/table-rules.md` §3).

## Experience

Monster XP by Hit Dice plus special-ability bonuses, divided among survivors,
and story awards for goals and outcomes. How our games pay XP is in
`rules/table-rules.md` §1 (awards set in each module, paid at session end).

## Setting layers

Some settings change character generation or add subsystems (Dark Sun's 4d4+4
abilities and wild talents, Spelljammer's helms and air envelopes, psionics).
Those live in the rules files: `rules/house-rules.md` (James's shared rules),
`rules/table-rules.md` (how our Athas games play), `rules/rules.md` (this
game's own) and `rules/character.md` (making a character and levels).

Look up the actual rules in `books/` and cite the page.
