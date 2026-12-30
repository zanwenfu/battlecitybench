#!/bin/bash
# The laptop part of A2 (plan section 5.3 and section 8, step 7). Free: no model, no key. The laptop is shared, so:
# one process at a time at low priority (nice -n 10), batches that each take under 2 minutes with a pause between them,
# and a batch starts only while no other game process of this project runs (it waits otherwise).
#
#   laptop_part.sh REPO SCRATCH OUTDIR EXPECTED_BUNDLES.tsv
#     SCRATCH  a folder outside the repo for the two codes and one temporary log (never runs/)
#     OUTDIR   where laptop.jsonl and laptop_breaks.jsonl go (the results folder's outputs/); the parts are written
#              to laptop_files.jsonl and laptop_models.jsonl (resumable) and joined into laptop.jsonl at the end;
#              this script's own console lines go to OUTDIR/laptop_part.log
#     EXPECTED_BUNDLES.tsv  data/expected_bundles.tsv of the inputs.tar the machines ran (build_inputs_a2.sh).
#              Required (Amendment 2): criterion 5 compares the laptop with run 2, so the laptop's servers must be the
#              same builds. Only the laptop dry run (A2_DRY_GAMES set) may leave it out.
#
# 1. The current code b992566 and d4f2c3b, from git archive, their servers built with the repo's locked esbuild; each
#    server must equal the build in EXPECTED_BUNDLES.tsv.
# 2. The 4 laptop files of 10 Nov, read in place in runs/: replayed twice with d4f2c3b (runs laptop-1 and laptop-2),
#    once with the current code (the project-rule check), and broken on purpose once per family-kind pair (5.4).
#    Another person's two games never leave the laptop, and no row names them (human-withheld).
# 3. The 2,118 model games in git with the current code, in batches, resumable: its hashes are compared with run 2's.
# 4. (Amendment 2) The name check: the other person's name, read in memory from the runs/ file names, must occur in no
#    file of OUTDIR (laptop_part.log included), in any case; only a count is printed.
set -uo pipefail
REPO=$1; SCR=$2; OUT=$3; EXP=${4:-}
A2=$REPO/results/2026-12-08-replay-second-machine
T=$A2/tools; LIST=$A2/game_list.tsv; RUNS=$REPO/runs; LOG=$OUT/laptop_part.log
CUR=b992566ac56dff8ac8d3f732d656eb6afb7b6544; D4F=d4f2c3bfd88998f314c1c23178904355cd1368bf
BATCH_S=100; PAUSE_S=60
if [ -z "$EXP" ] && [ -z "${A2_DRY_GAMES:-}" ]; then
  echo "STOP: EXPECTED_BUNDLES.tsv is required (the laptop's servers must be the machines' builds; criterion 5)"; exit 1
fi
[ -z "$EXP" ] || [ -s "$EXP" ] || { echo "STOP: no file $EXP"; exit 1; }
case $SCR in "$REPO"/*) echo "SCRATCH must be outside the repo"; exit 1;; esac
mkdir -p "$SCR" "$OUT"
P() { nice -n 10 python3 -I "$@"; }
with() { local c=${1:0:12}; shift; env A2_CODE_PY="$SCR/$c/python" BATTLE_CITY_SERVER="$SCR/$c/env/dist/server.mjs" nice -n 10 python3 -I "$@"; }

busy() {  # another game process of this project (a partial-view test, a sweep, the launcher, a game server)
  local p cwd
  pgrep -fl 'pv_report|pv_run|pv_|pvtest|per_log\.py|battle_city_bench\.llm|IdeaProject/battle-city-bench/env/dist/server\.mjs|battle-city-bench/play|team_search|arena_sweep' \
    | grep -v "^$$ " || true
  # A paced driver (the partial-view check's drive.py) pauses between chunks, when the pattern above finds nothing:
  # any Python process working in a partial-view folder of this project counts as busy too.
  for p in $(pgrep -if python); do
    cwd=$(lsof -a -p "$p" -d cwd -Fn 2>/dev/null | sed -n 's/^n//p')
    case $cwd in */IdeaProject/battle-city-bench/results/*partial-view*|*-Users-anonymous-IdeaProject-battle-city-bench/*/scratchpad/pv*)
      echo "$p cwd $cwd";; esac
  done
}
wait_free() {
  local b
  while :; do
    b=$(busy)
    [ -z "$b" ] && return 0
    echo "$(date -u +%H:%M:%SZ) waiting: another game process runs: $(echo "$b" | head -2 | cut -c1-120 | tr '\n' ' ')"
    sleep 60
  done
}

build() {  # COMMIT: unpack python/, env/, battle-city/ and build the server
  local d=$SCR/${1:0:12}
  [ -f "$d/env/dist/server.mjs" ] && return 0
  rm -rf "$d" && mkdir -p "$d"
  git -C "$REPO" archive --format=tar "$1" -- python env battle-city | tar -x -C "$d"
  (cd "$d/env" && nice -n 10 "$REPO/env/node_modules/.bin/esbuild" src/server.ts --bundle --platform=node --format=esm \
     --target=node18 --outfile=dist/server.mjs --log-level=warning) || exit 1
  local got; got=$(sha256sum "$d/env/dist/server.mjs" | cut -d' ' -f1)
  echo "server of ${1:0:12}: $got"
  if [ -n "$EXP" ] && [ "$(awk -v c="$1" '$1 == c { print $2 }' "$EXP")" != "$got" ]; then
    echo "STOP: the server of ${1:0:12} is not the build of build_inputs_a2.sh"; exit 1
  fi
}

main() {
# laptop_break_items.jsonl holds the runs/ paths, so it never outlives this script, whatever stops it
trap 'rm -f "$SCR/laptop_break_items.jsonl" "$SCR/tmp/changed.jsonl" "$SCR/tmp/game.jsonl"' EXIT
[ -n "${A2_DRY_GAMES:-}" ] && echo "DRY RUN: model games limited to those of $A2_DRY_GAMES"
[ -n "$EXP" ] || echo "DRY RUN: no EXPECTED_BUNDLES.tsv, so the servers are not compared with the machines' builds"
uptime; memory_pressure 2>/dev/null | tail -1
build "$CUR"; build "$D4F"

# 2. The 4 laptop files
if [ ! -s "$OUT/laptop_breaks.jsonl" ]; then
  wait_free
  rm -f "$OUT/laptop_files.jsonl"
  with "$D4F" "$T/laptop_replay.py" laptop4 "$RUNS" "$LIST" "$OUT/laptop_files.jsonl" laptop-1 played || exit 1
  with "$D4F" "$T/laptop_replay.py" laptop4 "$RUNS" "$LIST" "$OUT/laptop_files.jsonl" laptop-2 played || exit 1
  with "$CUR" "$T/laptop_replay.py" laptop4 "$RUNS" "$LIST" "$OUT/laptop_files.jsonl" laptop current || exit 1
  P "$T/laptop_replay.py" break-items "$RUNS" "$LIST" "$SCR/laptop_break_items.jsonl" || exit 1
  with "$D4F" "$T/break_check.py" "$SCR/laptop_break_items.jsonl" "$OUT/laptop_breaks.tmp" "$SCR/tmp" laptop || exit 1
  mv "$OUT/laptop_breaks.tmp" "$OUT/laptop_breaks.jsonl"
  rm -f "$SCR/laptop_break_items.jsonl"   # it holds the runs/ paths
  sleep "$PAUSE_S"
fi

# 3. The model games, batch by batch
while :; do
  wait_free
  with "$CUR" "$T/laptop_replay.py" models "$REPO" "$LIST" "$OUT/laptop_models.jsonl" "$SCR/tmp" "$BATCH_S"
  e=$?
  [ "$e" = 0 ] && break
  [ "$e" = 3 ] || { echo "STOP: batch exit $e"; exit 1; }
  sleep "$PAUSE_S"
done
cat "$OUT/laptop_files.jsonl" "$OUT/laptop_models.jsonl" > "$OUT/laptop.jsonl"
echo "laptop part done: $(grep -c '"role": "current"' "$OUT/laptop.jsonl") current-code rows, $(grep -c '"role": "played"' "$OUT/laptop.jsonl") rows of the laptop files with d4f2c3b"
}

# main runs with its console lines copied to laptop_part.log; the name check reads every output only after main has ended
main 2>&1 | tee -a "$LOG"; e=${PIPESTATUS[0]}
check=$(nice -n 10 python3 -I "$T/laptop_replay.py" name-check "$RUNS" "$LIST" "$OUT" 2>&1); ce=$?
echo "$check" | tee -a "$LOG"
[ "$ce" = 0 ] || { echo "STOP: the name check failed (above)" | tee -a "$LOG"; exit 1; }
exit "$e"
