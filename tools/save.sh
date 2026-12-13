#!/usr/bin/env bash
# save.sh: saving a game between this PC and the phone. Part of the
# campaign template: the game's own settings (its repository's name) are in
# game.conf at the top of the repository.
#
# The phone runs games as Claude Code *cloud sessions*: a Linux machine with a
# fresh copy of this repository. GitHub's `main` branch is the save. Whatever
# isn't pushed there is lost to the other place, and a cloud machine left
# idle can be thrown away. This script is the one way to save. It never
# prints a file name or anything else from a file, because on the phone what
# a command prints can be read by the player.
#
#   bash tools/save.sh start              # session start, both places
#   bash tools/save.sh save "<subject>"   # a save, both places
#   bash tools/save.sh merge <branch>     # fold a stranded save into main
#   bash tools/save.sh hook-start         # cloud only: SessionStart hook
#   bash tools/save.sh hook-stop          # cloud only: Stop hook (autosave)
#
# In a cloud session `save` pushes to main itself. On this PC it only commits
# and says to push: James approves each push here (his settings ask first).
#
# Commit subjects show in the GitHub app, so `save` accepts only these:
#   <campaign>: session <n>                       e.g. a scene save
#   <campaign>: session <n>, <day> <Month>        e.g. athas-freed-mul: session 3, 16 Octavus
#   <campaign>: prep | <campaign>: merge save
#   tools: ... | rules: ... | docs: ... | setup: ...   (work on the workspace itself)

set -u

ROOT="$(git -C "$(dirname "$0")" rev-parse --show-toplevel 2>/dev/null)" || {
  echo "NOT SAVED: not inside a game's repository."; exit 1; }
g() { git -C "$ROOT" "$@"; }

GAME_REPO=""
[ -f "$ROOT/game.conf" ] && . "$ROOT/game.conf"
REMOTE_OK="$GAME_REPO"
IN_CLOUD=false
[ "${CLAUDE_CODE_REMOTE:-}" = "true" ] && IN_CLOUD=true

# A short id for this session, used to tell this chat's own saves from
# another chat's. The cloud may provide one; otherwise the branch name.
session_id() {
  local id="${CLAUDE_CODE_REMOTE_SESSION_ID:-}"
  [ -n "$id" ] || id="$(g branch --show-current 2>/dev/null)"
  [ -n "$id" ] || id="$(hostname 2>/dev/null)"
  id="${id##*/}"
  id="${id: -12}"
  printf '%s' "${id#"${id%%[!-]*}"}"   # no leading dashes
}

check_remote() {
  local url
  [ -n "$REMOTE_OK" ] || {
    echo "NOT SAVED: game.conf doesn't name this game's repository (GAME_REPO)."; return 1; }
  url="$(g remote get-url origin 2>/dev/null)" || {
    echo "NOT SAVED: this repository has no 'origin' on GitHub yet."; return 1; }
  if ! printf '%s' "$url" | grep -Eqi "$REMOTE_OK"; then
    echo "STOP: 'origin' is not the $REMOTE_OK repository. Wrong folder?"
    return 1
  fi
}

busy() {  # a merge or rebase left half-done: never commit on top of that
  local gd
  gd="$(g rev-parse --git-dir)"
  case "$gd" in /*|?:*) ;; *) gd="$ROOT/$gd" ;; esac
  [ -e "$gd/MERGE_HEAD" ] || [ -d "$gd/rebase-merge" ] || [ -d "$gd/rebase-apply" ]
}

dirty_count() { g status --porcelain | wc -l | tr -d ' '; }

valid_subject() {
  [ "$(printf '%s' "$1" | wc -l | tr -d ' ')" = "0" ] || return 1   # one line only
  printf '%s' "$1" | grep -Eq \
    '^([a-z0-9-]+: (session [0-9]+(, [0-9]{1,2} [A-Z][a-z]+)?|prep|merge save)|(tools|rules|docs|setup): .{1,72})$'
}

commit_all() {  # $1 = subject; commits only if something changed
  g add -A 2>/dev/null   # (its warnings name files)
  if g diff --cached --quiet; then return 1; fi
  g commit -q -m "$1" -m "Save-Id: $(session_id)"
}

# Push HEAD to main. If main moved, decide whether it's this chat's own
# earlier save or another game's; never overwrite another game.
push_main() {
  g push -q origin HEAD:main 2>/dev/null && return 0
  g fetch -q origin main 2>/dev/null || { echo "NOT SAVED: GitHub could not be reached. The save is kept on this machine; say 'save' again in a minute."; return 1; }
  local mine others
  mine="$(session_id)"
  # One "id:<Save-Id>" line per commit main has and this copy lacks. A commit
  # with no Save-Id (made by hand) counts as another game's.
  others="$(g log --format='id:%(trailers:key=Save-Id,valueonly,separator=)' HEAD..origin/main \
            | grep '^id:' | grep -vx "id:$mine" | grep -c .)"
  if [ "$others" = "0" ] && g rebase -q origin/main 2>/dev/null; then
    g push -q origin HEAD:main 2>/dev/null && return 0
  fi
  busy && g rebase --abort 2>/dev/null
  local b="save/$(date -u +%Y%m%d-%H%M)-$mine"
  if g push -q origin "HEAD:refs/heads/$b" 2>/dev/null; then
    echo "SPLIT: another game saved to main since this one started. This chat's play is safe on branch $b, not on main. Stop playing in this chat; the next session folds it in."
  else
    echo "NOT SAVED: main has moved and GitHub refused a side branch too. Keep this chat open and tell James."
  fi
  return 1
}

stranded() {  # remote branches holding commits that main lacks
  local b n when
  for b in $(g for-each-ref --format='%(refname:short)' refs/remotes/origin); do
    case "$b" in origin/main|origin/HEAD|origin) continue ;; esac
    n="$(g rev-list --count "origin/main..$b" 2>/dev/null || echo 0)"
    [ "$n" = "0" ] && continue
    when="$(g log -1 --format=%ci "$b")"
    echo "STRANDED SAVE: branch ${b#origin/} has $n commit(s) main lacks (newest $when). Fold it in with: bash tools/save.sh merge ${b#origin/}"
  done
}

case "${1:-}" in

start)
  check_remote || exit 1
  if busy; then echo "STOP: a merge or rebase is half-done in this copy. Tell James before playing."; exit 1; fi
  g fetch -q --prune origin 2>/dev/null || { echo "STOP: GitHub could not be reached, so the last save can't be checked. Tell James before playing."; exit 1; }
  d="$(dirty_count)"
  ahead="$(g rev-list --count origin/main..HEAD)"
  behind="$(g rev-list --count HEAD..origin/main)"
  if [ "$d" != "0" ]; then
    echo "UNSAVED: this copy holds $d changed file(s) never saved. A session here ended without saving: tell James before playing."
    exit 1
  fi
  if [ "$behind" != "0" ] && [ "$ahead" = "0" ]; then
    g merge -q --ff-only origin/main || { echo "STOP: could not bring this copy up to the last save."; exit 1; }
  elif [ "$behind" != "0" ]; then
    echo "SPLIT: this copy and the save on GitHub have both moved. Tell James before playing."
    exit 1
  elif [ "$ahead" != "0" ]; then
    echo "NOTE: this copy has $ahead saved commit(s) not yet on GitHub. Push them first: git push origin HEAD:main"
  fi
  stranded
  echo "READY: last save $(g log -1 --format='%h, %ci (%s)')."
  ;;

save)
  subject="${2:-}"
  if ! valid_subject "$subject"; then
    echo "NOT SAVED: commit subject not allowed. Use '<campaign>: session <n>' or '<campaign>: session <n>, <day> <Month>' (or prep / merge save). It shows in the GitHub app: never describe what happened."
    exit 1
  fi
  check_remote || exit 1
  if busy; then echo "NOT SAVED: a merge or rebase is half-done. Tell James."; exit 1; fi
  commit_all "$subject" || true
  if [ "$IN_CLOUD" = true ]; then
    push_main || exit 1
    echo "SAVED to main: $(g log -1 --format=%h)."
  else
    if [ "$(g rev-list --count origin/main..HEAD 2>/dev/null || echo 1)" = "0" ]; then
      echo "ALREADY SAVED: main on GitHub matches this copy ($(g log -1 --format=%h))."
    else
      echo "COMMITTED $(g log -1 --format=%h). Now push it (James approves): git push origin HEAD:main"
    fi
  fi
  ;;

merge)
  b="${2:-}"; b="${b#origin/}"
  [ -n "$b" ] || { echo "Usage: bash tools/save.sh merge <branch>"; exit 1; }
  check_remote || exit 1
  if [ "$(dirty_count)" != "0" ]; then echo "STOP: save this copy first."; exit 1; fi
  g fetch -q origin "$b" main 2>/dev/null || { echo "STOP: could not fetch $b."; exit 1; }
  g merge -q --ff-only origin/main 2>/dev/null || {
    echo "STOP: this copy has moved away from main; run start first."; exit 1; }
  if ! g merge -q --no-edit -m "merge save" -m "Save-Id: $(session_id)" "origin/$b" >/dev/null 2>&1; then
    g merge --abort 2>/dev/null
    echo "CONFLICT: that save and main changed the same lines. Nothing merged. Tell James in one line; a GM at the PC can merge it by hand."
    exit 1
  fi
  if [ "$IN_CLOUD" = true ]; then
    push_main || exit 1
    echo "MERGED and saved to main: $(g log -1 --format=%h)."
  else
    echo "MERGED locally. Now push it (James approves): git push origin HEAD:main"
  fi
  ;;

hook-start)  # cloud only; what it prints is given to the GM as context
  [ "$IN_CLOUD" = true ] || exit 0
  out="$(bash "$0" start 2>&1)"
  echo "Session-start check (tools/save.sh): $out"
  exit 0
  ;;

hook-stop)  # cloud only; runs after every reply
  [ "$IN_CLOUD" = true ] || exit 0
  check_remote >/dev/null || exit 0
  busy && { echo '{"systemMessage":"Autosave skipped: a merge or rebase is half-done."}'; exit 0; }
  if commit_all "autosave" || [ "$(g rev-list --count origin/main..HEAD 2>/dev/null || echo 1)" != "0" ]; then
    msg="$(push_main 2>&1)" || {
      printf '{"systemMessage":"%s"}\n' "$(printf '%s' "${msg:-Autosave did not reach GitHub.}" | tr '"\n' "' ")"
      exit 0; }
  fi
  exit 0
  ;;

*)
  sed -n '2,22p' "$0"
  exit 1
  ;;
esac
