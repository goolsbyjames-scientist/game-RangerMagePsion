# Commissioning a module from another model

**For James.** The GM gives you this prompt with the blanks filled in
(CLAUDE.md section 2, "Commissioning"). To run it:

1. Open a chat with a capable model that can read and write your GitHub
   (ChatGPT with the GitHub connector, for one). Paste everything below
   the line.
2. Let it work through the phases. Say "continue" when it stops between
   them. Don't read what it writes.
3. When it has pushed the folder to the `modules` repository, tell the GM
   at the next session: "new module: <folder>". The GM copies it in
   (`tools/get-module.sh <folder>`) and places it between sessions.

The GM also writes a module outline in this shape when the game needs a
module before one can be commissioned (CLAUDE.md section 2).

---

Write a self-contained adventure module for **AD&D 2nd Edition, Dark Sun
(Athas)**, in phases, and push it to GitHub when done. A GM (another AI)
will run it for **one player character, solo**. The player never reads the
module: write it for the GM only.

**The brief** (blanks left empty are yours to choose):
- **Character:** [level and classes, e.g. "a multi-class of about level 3
  in each, with psionics"], possibly with one or two hired companions.
- **Size:** [one session (15–25 KB) / two or three sessions (up to 40 KB) /
  a longer place of four to six sessions (up to 80 KB)].
- **Where:** [a kind of place, e.g. "a city quarter", "ruins outside the
  walls", "the forest", "the scrub"; and a region, e.g. "near Nibenay"].
- **About:** [whatever James asked for, in his words; or "your choice"].

**Sources** (read with your GitHub access; the repositories are private):
- `goolsbyjames-scientist/Supplements`: the setting. Start at
  `README.md`, then `Nibenay/PLAY.md` and its tags; search by heading, and
  don't read the large files whole. Facts tagged C are canon; A, B, N and D
  you may use.
- `goolsbyjames-scientist/[GAME_REPO]`: read only `books/` (the rulebooks
  as text; start at `books/INDEX.md` and search), `rules/table-rules.md`
  (how these games play: the dying cities in §6) and `PLAYER/nibenay.md`.
  **Don't open `GM-ONLY/`.**
- `goolsbyjames-scientist/modules`: the existing modules. List the folder
  names, and search for the NPC names you choose, so none repeat.

**Keep it relocatable.** Write it for the kind of place it needs, not a
fixed spot: the GM will pin it on the campaign map. Add a short
**Placement** section: what the place needs (water, cover, distance from a
city), which regions it suits, and what to change to move it to another
city-state.

**Work in these phases**, one per reply. If a phase won't fit in one
reply, stop and ask James to say "continue".

1. **Concept.** The premise in a paragraph; who is there and why they have
   lasted (water, food, what they want); the stakes; the prize; how it
   ends: success, partial success, failure, and what each changes.
2. **Shape.** Two or three ways in the character could meet in or near a
   city (a job with danger money, a rumour, a person in need, a map,
   tracks); at least three findings (what lives there, how many, the
   ground, the light) and where or from whom each is learned, so the
   player can choose spells and powers; an outline of the areas or scenes.
3. **Opposition.** Hard, uncertain fights: groups, ranged attackers,
   spellcasters or psionicists, ambush, ground that favours the defenders,
   foes who retreat and regroup. Full 2e statistics for each (AC, HD, hp,
   THAC0, attacks, damage, special abilities, morale, XP value), citing
   book and page for every monster, spell and psionic power from `books/`.
   What each group does when alarmed.
4. **Detail.** Keyed areas, each holding a choice, a danger or a find;
   anything else is a line of description. Treasure worth the danger, and
   not only coin: magic items, tools, steel, water rights, a place, a
   person who will owe him. Anything magical is guarded by opposition that
   could take a strong character below half his hit points in one bad
   round.
5. **Check and trim.** Experience: each foe's XP value and a story award
   for each goal (DMG pp.46–48). Check every statistic and citation
   against `books/`, and every setting fact against the supplements; fix
   what disagrees. Cut to the size in the brief. Suggest one or two
   follow-on adventures the outcome could open.
6. **Push.** Create one folder in `goolsbyjames-scientist/modules`, named
   for the module in lower-case-with-hyphens, holding `README.md` (where to
   start, the brief, a one-paragraph summary) and the module as one or a
   few markdown files. Maps as PNG are welcome. Commit and push to `main`,
   then give James the folder name.

**Keep it lean:** no state-tracking files, simulators, save procedures or
session protocols, and no instructions to the GM AI about how to run a
game: the campaign has its own. Stay true to Dark Sun canon; no
world-ending stakes.
