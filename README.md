# Ranger Mage Psion

James's solo AD&D 2nd Edition game on Athas, centred on Nibenay, with Claude
as GM. Built 13 Dec 2026 from James's campaign template 1.1 (`VERSION`;
what each version changed: `CHANGES.md`).

## Playing on the phone

Claude app, Code tab, new session: repository **game-RangerMagePsion**,
branch **main**, permission mode Accept edits or Auto (not Plan). First
message: **let's play**. The GM saves to GitHub as you go; "save" saves at
once.

## What's where

| | |
|---|---|
| `CLAUDE.md`, `GAME.md` | how the GM runs the game; `GAME.md` is this game's own part |
| `rules/` | this game's rules (`rules.md`), the table rules, James's house rules, and character rules |
| `PLAYER/` | your side: the sheet, journal, jobs and leads, standing, Nibenay and its map |
| `MODULE-SPEC.md` | how to have another model write a module for this game |
| `GM-ONLY/` | the GM's files, the modules and the supplements. Don't open it: it spoils the game |
| `books/` | the rulebooks as searchable text |

## Updating

Between sessions, on the PC: `bash tools/get-template.sh` (template),
`bash tools/get-house-rules.sh`, `bash tools/get-supplement.sh` (and
`maps`). Each is a choice, noted in `rules/rules.md`'s change list.
