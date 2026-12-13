#!/usr/bin/env bash
# get-module.sh: copy a module from James's `modules` repository into this game.
#
#   bash tools/get-module.sh --list        # folders in the modules repository
#   bash tools/get-module.sh <folder>      # copy that module's text and maps
#
# Copies .md, .json, .csv, .txt and .png files only (no PDFs, simulators' code
# or art) into GM-ONLY/modules/<folder>/. It never prints a file's contents.
# In a cloud session this works only if the session can reach the modules
# repository; if not, James can drop the file into GM-ONLY/modules/inbox/.

set -u
ROOT="$(git -C "$(dirname "$0")" rev-parse --show-toplevel 2>/dev/null)" || {
  echo "STOP: not inside a game's repository."; exit 1; }
URL="https://github.com/goolsbyjames-scientist/modules"
WORK_DIR="$(mktemp -d)"
git clone -q --depth 1 "$URL" "$WORK_DIR/modules" 2>/dev/null || {
  echo "NOT COPIED: the modules repository could not be reached from here."; exit 1; }

case "${1:-}" in
  ""|-h|--help) sed -n '2,10p' "$0"; exit 1 ;;
  --list) ls -1 "$WORK_DIR/modules" | grep -v '^README' ; exit 0 ;;
esac

SRC="$WORK_DIR/modules/$1"
[ -d "$SRC" ] || { echo "NOT COPIED: no folder '$1' in the modules repository (try --list)."; exit 1; }
DEST="$ROOT/GM-ONLY/modules/$1"
n=0
while IFS= read -r f; do
  rel="${f#"$SRC"/}"
  mkdir -p "$DEST/$(dirname "$rel")"
  cp "$f" "$DEST/$rel" && n=$((n+1))
done < <(find "$SRC" -type f \( -name '*.md' -o -name '*.json' -o -name '*.csv' -o -name '*.txt' -o -name '*.png' \))
echo "COPIED: $n file(s) into GM-ONLY/modules/$1 (modules commit $(git -C "$WORK_DIR/modules" log -1 --format=%h))."
