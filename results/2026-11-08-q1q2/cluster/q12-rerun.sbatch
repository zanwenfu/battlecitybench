#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -c 8
#SBATCH --mem=24G
#SBATCH -t 02:00:00
#SBATCH -J bcb-q12-rerun
#SBATCH -o q12/%x-%j.log
# The 32 Opus hints-off games stopped at about 6:04 pm ET on 8 Nov (the first Anthropic key had about $130 left, too
# little for all 69; the user: "you should do the switching between two different keys ... assign like 70% runs to the
# second key"), played again from the start on the user's second key, with the same settings as q12.sbatch. Each group
# is one variation. A free practice run of the same three sweeps first.
set -u
D=${BCB_WORK}; PY=$D/code24/.venv/bin/python; CODE=$D/code35; W=$D/q12
KEYS=$D/keys/q12-rerun.env
trap 'rm -f "$KEYS"' EXIT
trap 'exit 143' TERM INT
unset ANTHROPIC_API_KEY ANTHROPIC_BASE_URL ANTHROPIC_WORKSPACE_ID OPENAI_API_KEY OPENAI_BASE_URL AWS_BEARER_TOKEN_BEDROCK TYPESAFE_API_KEY META_API_KEY
while IFS='=' read -r k v; do [ -n "$k" ] && export "$k=$v"; done < "$KEYS"
rm -f "$KEYS"; echo "key file read and removed"
cd "$CODE/python"; export PYTHONPATH=$PWD
echo "code $(git -C "$CODE" log --oneline -1 | cut -c1-7), server $(sha256sum "$CODE/env/dist/server.mjs" | cut -c1-16), on $(hostname), started $(date -u +%FT%TZ)"
OPUS="--provider anthropic --model claude-opus-5-5 --effort medium"
NH="--prompt-version 1.2-nohints"
S6=3,4,6,7,9,11,21,22,24,26,32,33
S7=2,5,6,8,9,11,19,22,26,33
S8=6,7,11,16,19,21,22,24,31,33
run() {  # OUT DRY
  local out=$1 dry=$2
  for spec in "q-opus-nh2-v6 27.20 45 $S6 6" "q-opus-nh2-v7 22.60 38 $S7 7" "q-opus-nh2-v8 22.60 38 $S8 8"; do
    set -- $spec
    "$PY" -u -m battle_city_bench.llm.sweep --label "$1" --estimate "$2" --hard-max-cost "$3" --parallel 12 --stages "$4" \
      --seeds "$5" $OPUS $NH --mode turn --decision-ticks 30 --max-seconds 180 --out "$out" $dry > "$out/$1.out" 2>&1 &
  done
  wait
}
mkdir -p $W/rerun-dry $W/paid2
run $W/rerun-dry --dry-run
n=$(grep -chE "^  ([0-9]+) of \1 games played to the end" $W/rerun-dry/*.out | awk '{s+=$1} END {print s}')
if [ "$n" != 3 ]; then echo "free practice failed: $n of 3 sweeps played every game; nothing paid"; exit 1; fi
echo "free practice passed $(date -u +%FT%TZ)"
run $W/paid2 ""
unset ANTHROPIC_API_KEY ANTHROPIC_WORKSPACE_ID
for f in $W/paid2/q-opus-nh2-*.out; do echo "== $(basename $f)"; grep -E "games played to the end|unusable replies|OVER|stopped|exited" $f; done
"$PY" -m battle_city_bench.llm.replay $W/paid2/*_q-opus-nh2-*.jsonl > $W/paid2/replay-rerun.txt 2>&1
echo "replay: $(grep -c 'reproduced exactly' $W/paid2/replay-rerun.txt) of $(ls $W/paid2/*_q-opus-nh2-*.jsonl | wc -l) exact"
echo "finished $(date -u +%FT%TZ)"
