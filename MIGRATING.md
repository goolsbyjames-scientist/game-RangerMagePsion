# Bringing an existing game onto the template

For a game made before the template (Athas Human, Athas 5.0 and older).
Done once per game, on the PC, between sessions, by the GM with James. The
game keeps its own repository, its play and its character; only its shape
changes. Nothing here deletes play.

1. **Check.** `bash tools/save.sh start` must say READY, and `state.md` must
   not start with IN PLAY. Make a branch first if the game is precious:
   `git branch before-template`.
2. **Copy the template files in.** Clone `campaign-template` beside the
   game and copy every path in its `TEMPLATE-FILES.txt` over the game's
   (folders whole). This replaces CLAUDE.md, the tools, the books and the
   reference files. The game now has `tools/get-template.sh` for later
   updates.
3. **Write `GAME.md`** from the template's blank: the game's name, chat
   title and save prefix (from the old CLAUDE.md), home city, player guide,
   supplement folder, and any other setting files (for example
   `GM-ONLY/city.md` and `region.md`). Anything in the old CLAUDE.md that
   was this game's own and not in the new one goes under "This game's own
   GM instructions".
4. **Write `game.conf`** from the template's blank: `GAME_REPO` (the old
   save.sh's `REMOTE_OK`), the supplement folders and the map renders the
   game uses (the names now in `GM-ONLY/maps/`).
5. **Split the rules.** Compare the game's `rules/rules.md` with
   `rules/table-rules.md`. What the table rules already say comes out of
   rules.md. What is this game's own stays, under "This game's rules", and
   the header becomes the template blank's (the four rule files). Creation
   and level rules (a race rule, a kit ruling made for this character) go
   to `rules/character.md`, from the template's blank. Old change lines past
   about ten go to `rules/changes.md`. Add a dated line: "Moved onto the
   campaign template [version]; no rule changed" (or name what did).
6. **Fix references.** Grep the game's own files for `rules §` and point
   each at the right file (table rules §n, this game's rules, character
   rules §n). The sheet and `PLAYER/standing.md` usually carry a few.
   From template 1.2, make `PLAYER/tactical.md` from the sheet (the
   template's blank shows its shape).
7. **Refresh the libraries if James wants** (each a choice, said in the
   change list): `bash tools/get-house-rules.sh`, `bash tools/get-supplement.sh`
   (now copies only the play set), `bash tools/get-supplement.sh maps`.
8. **Save** as `setup: moved onto the campaign template [version]`, push,
   and start the next session as usual.
