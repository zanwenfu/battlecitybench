#!/bin/bash
# The free script test of the two new rules, on the laptop at low priority, one game at a time (no model, no key):
# every script with its rule on and off, on the 12 test maps x variation 6 (per-game-v6/) and on every map x practice
# variations 1-3 (per-game/); then every game replayed (replay.txt in each folder) and the logs packed.
#
#   bash results/2026-11-08-new-rules-2/tools/run_scripts.sh RUNS_DIR [v6|practice|both]
#
# RUNS_DIR receives the game logs (about 70 kB each). Run from the repository root, after `cd env && npm run build`.
set -euo pipefail
RUNS=$1
WHICH=${2:-both}
HERE=results/2026-11-08-new-rules-2
CELLS="hint-safe:still hint-safe:none mover:still mover:none chaser:hurt chaser:none taker:hurt taker:none avoider:hurt avoider:none"
run_set() {  # folder seeds stages
  local folder=$1 seeds=$2 stages=$3
  mkdir -p "$HERE/$folder" "$RUNS/$folder"
  for cell in $CELLS; do
    policy=${cell%%:*}
    rule=${cell##*:}
    nice -n 10 python3 $HERE/tools/play_rules.py python "$RUNS/$folder" "$HERE/$folder/$policy-$rule.jsonl" "$policy" "$rule" "$seeds" 1 "$stages"
  done
  (cd python && nice -n 10 python3 -m battle_city_bench.llm.replay "$RUNS/$folder"/*.jsonl) | sed "s|$RUNS/$folder/||" | sort > "$HERE/$folder/replay.txt"
  echo "$folder: $(grep -c 'reproduced exactly' "$HERE/$folder/replay.txt") of $(ls "$RUNS/$folder"/*.jsonl | wc -l | tr -d ' ') logs reproduced exactly"
  # COPYFILE_DISABLE: no macOS "._" metadata files in the archive.
  (cd "$RUNS/$folder" && ls *.jsonl | COPYFILE_DISABLE=1 tar -cJf - -T -) > "$HERE/logs-$folder.tar.xz"
}
if [ "$WHICH" != practice ]; then run_set per-game-v6 6 1,10,12,13,15,17,20,25,28,29,30,34; fi
if [ "$WHICH" != v6 ]; then run_set per-game 1-3 1-35; fi
nice -n 10 python3 $HERE/tools/summarize.py > /dev/null
echo "wrote $HERE/scripts.md"
