# Making a character and gaining levels

Read when a character is made or gains a level, never in ordinary play,
with house rules §2 (character building). A template update never touches
this file. Where this and a book differ, this wins.

## Making the character

- **Dark Sun as printed** (DS-RULES chs.1–3), with house rules §2. A
  single-class character starts at **3rd level** (DS-RULES p.21). A
  **multi-class** character starts with just enough XP for 2nd level in his
  most expensive class, the same XP in each class (DS-RULES, "Multi-classed
  Player Characters"): a ranger/preserver/psionicist has 2,500 in each, so
  2nd level in all three. Which races may take which combinations:
  DS-RULES p.39 (ranger for fighter: elves, half-elves, half-giants,
  halflings, thri-kreen; preserver or defiler for mage).
- **Ability scores:** [this game's method]. Our games have rolled the best
  of 1,000,000 sets of 4d4+4 in order (DS-RULES p.2), with the rule for
  "best" written at the top of the script and fixed before the roll
  (`tools/best-of-million-*.py`, `tools/athas-best-of-million.py` for a wild
  talent). A new build writes its own rule first.
- **Every roll** that made the character goes into `PLAYER/generation.md`,
  with its seed or its dice.
- **The tactical sheet:** once the sheet is done, write `PLAYER/tactical.md`
  from it (CLAUDE.md section 5).

## This game's own creation rules

None yet.

## Levels

- A level comes when the XP does, and lands at rest (table rules §1).
- Update the sheet and the tactical sheet together.
