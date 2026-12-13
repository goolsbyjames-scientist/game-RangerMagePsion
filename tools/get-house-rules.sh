#!/usr/bin/env bash
# get-house-rules.sh: copy James's shared AD&D 2nd Edition house rules from
# his `2ndEd-HouseRules` repository into rules/house-rules.md.
#
#   bash tools/get-house-rules.sh           # copy the latest version
#
# Rules change between sessions only: run this between sessions, never in
# play. It replaces rules/house-rules.md whole and prints the version line
# and the source commit. Then add a dated line to rules/rules.md's change
# list naming the version, and check rules.md for anything the new version
# now covers or contradicts.

set -u
ROOT="$(git -C "$(dirname "$0")" rev-parse --show-toplevel 2>/dev/null)" || {
  echo "STOP: not inside a game's repository."; exit 1; }
URL="https://github.com/goolsbyjames-scientist/2ndEd-HouseRules"
WORK_DIR="$(mktemp -d)"
trap 'rm -rf "$WORK_DIR"' EXIT
git clone -q --depth 1 "$URL" "$WORK_DIR/hr" 2>/dev/null || {
  echo "NOT COPIED: the house rules repository could not be reached from here."; exit 1; }
[ -f "$WORK_DIR/hr/house-rules.md" ] || {
  echo "NOT COPIED: no house-rules.md in that repository."; exit 1; }

COMMIT="$(git -C "$WORK_DIR/hr" log -1 --format='%h, %cs')"
mkdir -p "$ROOT/rules"
cp "$WORK_DIR/hr/house-rules.md" "$ROOT/rules/house-rules.md"
echo "COPIED: $(head -n 1 "$ROOT/rules/house-rules.md")"
echo "SOURCE: 2ndEd-HouseRules commit $COMMIT"
