#!/usr/bin/env bash
# get-template.sh: update this game's template files from James's
# `campaign-template` repository. On the PC, between sessions only.
#
#   bash tools/get-template.sh --check   # the version here and the latest; changes nothing
#   bash tools/get-template.sh           # update to the latest version
#
# Copies only the paths in the template's TEMPLATE-FILES.txt (a path ending
# in / is a whole folder) over this game's copies. Never touches the game's
# own files (GAME.md, game.conf, rules/rules.md, rules/character.md,
# rules/house-rules.md, GM-ONLY/, PLAYER/ and the rest). Never deletes: a
# file in a template folder that the template no longer has is named, for
# the GM to remove by hand. Refuses while a session is in play or the game
# has unsaved changes. Never prints a file's contents.

set -u
URL="https://github.com/goolsbyjames-scientist/campaign-template"
# The work folder. Never name it TMP: on Windows that is the user's own temp
# folder, and the cleanup below would empty it.
WORK_DIR=""
cleanup() { case "$WORK_DIR" in */tmp.*) rm -rf -- "$WORK_DIR" ;; esac; }
trap cleanup EXIT

main() {
  local ROOT NEW OLD COMMIT line src dest n=0 stale=0 f rel
  ROOT="$(git -C "$(dirname "$0")" rev-parse --show-toplevel 2>/dev/null)" || {
    echo "STOP: not inside a game's repository."; return 1; }
  WORK_DIR="$(mktemp -d)" && [ -d "$WORK_DIR" ] || {
    echo "NOT UPDATED: no work folder could be made."; return 1; }
  git clone -q --depth 1 "$URL" "$WORK_DIR/t" 2>/dev/null || {
    echo "NOT UPDATED: the campaign template could not be reached from here."; return 1; }
  NEW="$(head -n 1 "$WORK_DIR/t/VERSION" | tr -d '\r')"
  OLD="$( [ -f "$ROOT/VERSION" ] && head -n 1 "$ROOT/VERSION" | tr -d '\r' || echo none)"
  COMMIT="$(git -C "$WORK_DIR/t" log -1 --format='%h, %cs')"

  if [ "${1:-}" = "--check" ]; then
    echo "HERE: template $OLD. LATEST: template $NEW (commit $COMMIT)."
    return 0
  fi
  case "${1:-}" in "") ;; *) sed -n '2,15p' "$0"; return 1 ;; esac

  if head -n 1 "$ROOT/GM-ONLY/state.md" 2>/dev/null | grep -q '^IN PLAY'; then
    echo "STOP: a session is in play (state.md). Update between sessions only."; return 1
  fi
  if [ -n "$(git -C "$ROOT" status --porcelain)" ]; then
    echo "STOP: this game has unsaved changes. Save first, so the update is its own commit."; return 1
  fi

  while IFS= read -r line; do
    line="${line%$'\r'}"
    case "$line" in ""|\#*) continue ;; esac
    src="$WORK_DIR/t/$line"; dest="$ROOT/$line"
    if [ "${line%/}" != "$line" ]; then
      [ -d "$src" ] || { echo "MISSING in the template: $line"; continue; }
      mkdir -p "$dest"
      cp -R "$src." "$dest"
      n=$((n + $(find "$src" -type f | wc -l)))
      while IFS= read -r f; do
        rel="${f#"$dest"}"
        [ -e "$src$rel" ] || { echo "NOT IN THE TEMPLATE (remove by hand if unwanted): $line$rel"; stale=$((stale+1)); }
      done < <(find "$dest" -type f ! -path '*/__pycache__/*')
    else
      [ -f "$src" ] || { echo "MISSING in the template: $line"; continue; }
      mkdir -p "$(dirname "$dest")"
      cp "$src" "$dest" && n=$((n+1))
    fi
  done < "$WORK_DIR/t/TEMPLATE-FILES.txt"

  echo "UPDATED: template $OLD -> $NEW (commit $COMMIT), $n file(s); $stale not in the template."
  echo "NEXT: read CHANGES.md for what changed; add a dated line to rules/rules.md; save as 'setup: template $NEW'."
}

main "$@"
exit $?
