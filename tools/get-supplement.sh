#!/usr/bin/env bash
# get-supplement.sh: refresh this game's copy of James's `supplements`
# library: the setting text into GM-ONLY/supplements/, or the map renders
# into GM-ONLY/maps/. On the PC, between sessions only.
#
#   bash tools/get-supplement.sh --list     # setting folders in the library
#   bash tools/get-supplement.sh            # refresh this game's folders (game.conf)
#   bash tools/get-supplement.sh <folder>   # refresh one (e.g. Nibenay)
#   bash tools/get-supplement.sh maps       # refresh the map renders
#
# A setting folder's play set is what it copies: the files listed in its
# play-set.txt (PLAY.md is the entry point). The rest of the library (models,
# cohorts, spatial work, reviews) stays there. A refreshed folder replaces the
# old copy whole. "maps" copies the atlas renders this game uses (MAP_RENDERS
# in game.conf) over GM-ONLY/maps/; the player's map in PLAYER/maps/ is remade by hand.
# Each records its source commit in a SOURCE.md. Never prints a file's
# contents. Copies live in this repository so the phone (cloud sessions)
# never needs to reach the library during play.

set -u
ROOT="$(git -C "$(dirname "$0")" rev-parse --show-toplevel 2>/dev/null)" || {
  echo "STOP: not inside a game's repository."; exit 1; }
SUPPLEMENT_FOLDERS=""; MAP_RENDERS=""
[ -f "$ROOT/game.conf" ] && . "$ROOT/game.conf"
URL="https://github.com/goolsbyjames-scientist/Supplements"
WORK_DIR="$(mktemp -d)"
# A partial clone: only the folders asked for are downloaded.
git clone -q --depth 1 --filter=blob:none --sparse "$URL" "$WORK_DIR/sup" 2>/dev/null || {
  echo "NOT COPIED: the supplements repository could not be reached from here."; exit 1; }
COMMIT="$(git -C "$WORK_DIR/sup" log -1 --format='%h, %cs')"

# Setting folders are the ones with a play set.
folders() { git -C "$WORK_DIR/sup" ls-tree -r --name-only HEAD | grep -E '^[^/]+/play-set\.txt$' | cut -d/ -f1 | sort; }


case "${1:-}" in
  -h|--help) sed -n '2,18p' "$0"; exit 0 ;;
  --list) folders; exit 0 ;;
  maps)
    [ -n "$MAP_RENDERS" ] || { echo "NOT COPIED: game.conf lists no MAP_RENDERS."; exit 1; }
    git -C "$WORK_DIR/sup" sparse-checkout set $(printf '%s\n' "$MAP_RENDERS" | awk 'NF{print $1}' | xargs -n1 dirname | sort -u) || {
      echo "NOT COPIED: the map renders could not be fetched."; exit 1; }
    n=0
    mkdir -p "$ROOT/GM-ONLY/maps"
    while read -r src name; do
      [ -n "$src" ] || continue
      [ -f "$WORK_DIR/sup/$src" ] || { echo "MISSING in the library: $src"; continue; }
      cp "$WORK_DIR/sup/$src" "$ROOT/GM-ONLY/maps/$name" && n=$((n+1))
    done <<< "$MAP_RENDERS"
    {
      echo "# Where the map renders came from"
      echo
      echo "GM only. Written by tools/get-supplement.sh maps; don't edit by hand."
      echo
      echo "- Source: James's \`supplements\` repository (\`athas-atlas/\`), commit $COMMIT."
      echo "- Last refreshed: $(date -u +%Y-%m-%d)."
    } > "$ROOT/GM-ONLY/maps/SOURCE.md"
    echo "COPIED: $n render(s) into GM-ONLY/maps/."
    echo "SOURCE: supplements commit $COMMIT."
    echo "NOTE: if the city render changed, remake the player's copy in PLAYER/maps/ from it."
    exit 0 ;;
  "") LIST="${SUPPLEMENT_FOLDERS:-$(folders)}" ;;
  *) folders | grep -qx "$1" || { echo "NOT COPIED: no setting folder '$1' (try --list)."; exit 1; }
     LIST="$1" ;;
esac

git -C "$WORK_DIR/sup" sparse-checkout set $LIST || {
  echo "NOT COPIED: the setting folders could not be fetched."; exit 1; }
mkdir -p "$ROOT/GM-ONLY/supplements"
for name in $LIST; do
  SRC="$WORK_DIR/sup/$name"; DEST="$ROOT/GM-ONLY/supplements/$name"
  rm -rf "$DEST"; n=0; miss=0
  while IFS= read -r rel; do
    rel="${rel%$'\r'}"
    case "$rel" in ""|\#*) continue ;; esac
    if [ -f "$SRC/$rel" ]; then
      mkdir -p "$DEST/$(dirname "$rel")"
      cp "$SRC/$rel" "$DEST/$rel" && n=$((n+1))
    else
      echo "MISSING in the library: $name/$rel"; miss=$((miss+1))
    fi
  done < "$SRC/play-set.txt"
  echo "COPIED: $n file(s) into GM-ONLY/supplements/$name ($miss missing)."
done

{
  echo "# Where the supplements came from"
  echo
  echo "GM only. Written by tools/get-supplement.sh; don't edit by hand."
  echo
  echo "- Source: James's \`supplements\` repository, commit $COMMIT."
  echo "- Last refreshed: $(date -u +%Y-%m-%d)."
  echo "- Folders here: $(ls -1 "$ROOT/GM-ONLY/supplements" | grep -v '\.md$' | tr '\n' ' ')"
  echo "- Copied: each folder's play set (its play-set.txt). Everything else stays in the library."
} > "$ROOT/GM-ONLY/supplements/SOURCE.md"
echo "SOURCE: supplements commit $COMMIT."
