# Campaign template: versions

Newest first. A game takes a version with `bash tools/get-template.sh`,
between sessions, and adds a dated line to its own `rules/rules.md`.

| Version | Date | Changes |
|---|---|---|
| 1.3 | 13 Dec 2026 | **Commissioning modules.** `MODULE-SPEC.md` is now a prompt James pastes into another model (ChatGPT with GitHub): a brief (level, size by sessions, kind of place, what it's about), sources it reads (Supplements; the game repo's `books/`, table rules and player city guide, never `GM-ONLY/`; the modules repo, to avoid repeated names), six phases from concept to detail to a checked push into the `modules` repository, and a placement section so it can be moved. `CLAUDE.md` §2: when and how the GM offers a commission. |
| 1.2 | 13 Dec 2026 | **The tactical sheet** (`PLAYER/tactical.md`, game-owned): James's fight reference, kept in step with the sheet whenever a change touches it (`CLAUDE.md` §5). The session start reads it in place of the full sheet. New blank in `PLAYER/`; `rules/character.md`'s blank and `MIGRATING.md` say to write it. A game taking 1.2 writes its own from its sheet. |
| 1.1 | 13 Dec 2026 | **Fix:** `get-template.sh` 1.0 could empty the PC's own temp folder when it finished (its cleanup fell back to Windows' `TMP`). Never run 1.0's script. The tools' work folders are no longer named `TMP`. |
| 1.0 | 13 Dec 2026 | First version, built from Athas Human after its session 2. GM instructions made game-neutral (`CLAUDE.md`), with the game's own settings in `GAME.md` and `game.conf`. Athas Human's play rules became `rules/table-rules.md` (less its human rule). Creation and level rules are the game's own (`rules/character.md`). Supplements copied as each folder's play set; map renders refreshed from the atlas in the supplements repository. |
