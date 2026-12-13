# Campaign template: versions

Newest first. A game takes a version with `bash tools/get-template.sh`,
between sessions, and adds a dated line to its own `rules/rules.md`.

| Version | Date | Changes |
|---|---|---|
| 1.1 | 13 Dec 2026 | **Fix:** `get-template.sh` 1.0 could empty the PC's own temp folder when it finished (its cleanup fell back to Windows' `TMP`). Never run 1.0's script. The tools' work folders are no longer named `TMP`. |
| 1.0 | 13 Dec 2026 | First version, built from Athas Human after its session 2. GM instructions made game-neutral (`CLAUDE.md`), with the game's own settings in `GAME.md` and `game.conf`. Athas Human's play rules became `rules/table-rules.md` (less its human rule). Creation and level rules are the game's own (`rules/character.md`). Supplements copied as each folder's play set; map renders refreshed from the atlas in the supplements repository. |
