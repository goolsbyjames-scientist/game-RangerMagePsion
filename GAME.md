# This game

The game's own settings, loaded into CLAUDE.md every turn: keep it short.
A template update never touches this file.

- **Game:** Ranger Mage Psion. Chat title: `Ranger Mage Psion — s<n>`.
  Save subject prefix: `rmp` (as in `rmp: session 4`).
- **Player:** James. **Character:** `PLAYER/sheet.md`.
- **Home city:** Nibenay. The player's guide to it: `PLAYER/nibenay.md`.
  The GM's maps: `GM-ONLY/maps/MAPS.md`. Its supplement:
  `GM-ONLY/supplements/Nibenay/` (start at `PLAY.md`).
- **Other setting files:** `GM-ONLY/forest-ridge.md`: the Forest Ridge
  below the Rain Steps (s9), lean; grown from play.

## This game's own GM instructions

Anything written here wins over CLAUDE.md.

- **What she would know, James hears** (James, s7). Before any choice, if
  Savia would know something James doesn't (how a foe hunts and when it
  sets up, how long a thing takes, what a custom or a craft implies, what
  an act will cost), say it in "What Savia understands", unasked. Her Int,
  ranger lore, Hunting and Tracking are knowledge, not rolls. A time an NPC
  gives ("at dusk") comes with its window in minutes.
- **Foes know only what they could** (James, s7). Every opponent acts on
  its own senses, skills, scouting, experience and what it was told, never
  on the GM's knowledge. The fight check notes, for each foe, what it knows
  of her and how it learned it. A foe that can't know where she is doesn't
  aim there, guard there or plan for her.
- **Dice in montages** (James, s10). In a montage the GM rolls James's
  checks openly with `python3` and shows each number; in a scene James
  rolls his own.
- **Fight maps** (James, s10). Every fight gets a map: draw it with
  `maps/mapkit.py` to `PLAYER/maps/` when the fight starts and each round
  positions change, send it, and give its GitHub link.
- **Spells by name** (James, s10). The status line and round lines name
  the spells in memory (`spells: Shield ×2, Sleep · Invisibility ×2`),
  never just a count; the tactical sheet's "In memory now" line is kept
  current.
- **Encounters: surprise and distance** (s10, the wasps). Before round 1
  of any encounter, roll surprise for each side (d10, 1–3, DMG Table 57's
  modifiers) and the encounter distance (DMG Table 58) openly, and say the
  range before initiative.
