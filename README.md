# Campaign template

James's template for solo AD&D 2nd Edition games on Athas, run by Claude as
GM. Every game is its own repository made from this one. The version is in
`VERSION`; what each version changed is in `CHANGES.md`.

## The libraries

A game is built from four libraries, each its own repository, plus its own
play:

| Library | Holds | A game's copy |
|---|---|---|
| `campaign-template` (this) | how the GM runs a game: GM instructions, table rules, tools, books | the files in `TEMPLATE-FILES.txt` |
| `2ndEd-HouseRules` | James's shared AD&D 2e rules | `rules/house-rules.md` |
| `Supplements` | the setting (Nibenay) and the atlas maps | `GM-ONLY/supplements/`, `GM-ONLY/maps/` |
| `modules` | adventures | `GM-ONLY/modules/` |

A game never edits its copies. Its own changes go in its own files:
`GAME.md` (its GM instructions and settings), `rules/rules.md` (its rules),
`GM-ONLY/world.md` (what play made). So the difference between two games is
a few lines: which template version, which house rules version, which
supplements commit, and each game's own rules.md.

**Changes flow one way.** A library changes, and a game takes the new
version only when James asks, between sessions. When something changed in
one game should go to every game, James says so and it is written into the
library (a table rule or GM instruction here, a game rule in the house
rules, a setting fact in the supplements), with a new version.

## Starting a new game

1. On GitHub, **Use this template** → create a repository (private), named
   with a prefix so games group together, e.g. `game-athas-mul`.
2. In a session on that repository, tell the GM: "new game". The GM:
   - fills in `GAME.md` and `game.conf` (the repository's name goes in
     `GAME_REPO`), and rewrites this README for the game;
   - runs `bash tools/get-house-rules.sh`, `bash tools/get-supplement.sh`
     and `bash tools/get-supplement.sh maps` (on the PC: the phone can't
     reach the libraries), and makes the player's city map and guide;
   - builds the character with James (`rules/character.md`);
   - copies modules in (`bash tools/get-module.sh <folder>`) and places the
     first ones on the board;
   - writes the first line of `rules/rules.md`'s change list (template,
     house rules and supplements versions) and saves.
3. Then play: "let's play".

## Updating a game to a newer template

Between sessions, on the PC, in the game's folder:

    bash tools/get-template.sh --check    # which version is here, which is latest
    bash tools/get-template.sh            # update

It copies only the template's files, never the game's own, and refuses
while a session is in play or the game has unsaved changes. Then add a
dated line to the game's `rules/rules.md` and save.

## Changing the template

Change the files here, raise `VERSION` (1.0 → 1.1 for a small change, 2.0
when games need more than `get-template.sh` to follow), add a line to
`CHANGES.md`, and push. A file that moves from a game into the template, or
out of it, changes `TEMPLATE-FILES.txt`; say in `CHANGES.md` what a game
must do by hand. Games that came before the template: `MIGRATING.md`.
