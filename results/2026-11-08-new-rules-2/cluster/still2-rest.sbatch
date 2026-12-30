#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -c 16
#SBATCH --mem=32G
#SBATCH -t 02:00:00
#SBATCH -J bcb-still2-rest
#SBATCH -o still2/%x-%j.log
# The other 11 maps of still2.sbatch (prompt 1.2-still2, the user's yes of 8 Nov ~8 pm ET for all 7 models, about $48),
# with exactly its settings, estimates and emergency stops; the Anthropic models on the user's second key. still2.sbatch
# stopped at its check (8 Nov 8:18 pm ET): six samples passed every check, and Luna's passed every check but one, a single
# unusable answer of 129 ("cells": 0, which the answer format doesn't allow; the harness logged it and the tank stood still
# that turn, as in every run). Read by hand: the model's own slip, not the harness or the new turn line, so the rest runs.
# The job checks exactly that state of the seven check files before any game, then a free practice run of the same
# sweeps, then the paid sweeps into the samples' own folder (labels r-*, new there), then the replay of all 84 games.
set -u
D=${BCB_WORK}; PY=$D/code24/.venv/bin/python; CODE=$D/code37; W=$D/still2; OUT=$W/paid
KEYS=$D/keys/still2-rest.env
trap 'rm -f "$KEYS"' EXIT
trap 'exit 143' TERM INT
unset ANTHROPIC_API_KEY ANTHROPIC_BASE_URL ANTHROPIC_WORKSPACE_ID OPENAI_API_KEY OPENAI_BASE_URL AWS_BEARER_TOKEN_BEDROCK TYPESAFE_API_KEY META_API_KEY
while IFS='=' read -r k v; do [ -n "$k" ] && export "$k=$v"; done < "$KEYS"
rm -f "$KEYS"; echo "key file read and removed"
for m in opus sol sonnet haiku glm jev; do
  grep -q "^GATE PASSED" $OUT/gate-s-$m.txt || { echo "the $m sample did not pass its check: nothing run"; exit 1; }
done
if [ "$(grep -c '^  FAIL' $OUT/gate-s-luna.txt)" != 1 ] || ! grep -qx "  FAIL s-luna map 1: 1 unusable, refused or fallback answers" $OUT/gate-s-luna.txt; then
  echo "the Luna sample's check is not the one read by hand: nothing run"; exit 1
fi
if ls $OUT/sweeps/r-*.json > /dev/null 2>&1; then echo "$OUT has r- sweeps already: nothing run"; exit 1; fi
cd "$CODE/python"; export PYTHONPATH=$PWD
echo "code $(cat "$CODE/COMMIT"), server $(sha256sum "$CODE/env/dist/server.mjs" | cut -c1-16), on $(hostname), started $(date -u +%FT%TZ)"
BED="--base-url https://bedrock-runtime.us-east-1.amazonaws.com/openai/v1 --api-key-env AWS_BEARER_TOKEN_BEDROCK"
OPUS="--provider anthropic --model claude-opus-5-5 --effort medium"
SONNET="--provider anthropic --model claude-sonnet-5-5 --effort medium"
HAIKU="--provider anthropic --model claude-haiku-5-5 --effort medium"
SOL="--provider openai --model global.openai.gpt-6.1-sol --effort medium --max-output-tokens 2048 --cache-rules $BED"
LUNA="--provider openai --model global.openai.gpt-6-luna --effort medium --max-output-tokens 4096 --cache-rules $BED"
GLM="--provider openai --model zai.glm-5 --effort default --max-output-tokens 4096 $BED"
JEV="--provider typesafe --model jev-1.14.0 --effort default"
RULE="--prompt-version 1.2-still2"
C11=10,12,13,15,17,20,25,28,29,30,34
run() {  # OUT DRY
  local out=$1 dry=$2
  s() { local label=$1 est=$2 stop=$3 par=$4; shift 4
    "$PY" -u -m battle_city_bench.llm.sweep --label "$label" --estimate "$est" --hard-max-cost "$stop" --parallel "$par" \
      --stages $C11 --seeds 6 --mode turn --decision-ticks 30 --max-seconds 180 $RULE "$@" --out "$out" $dry > "$out/$label.out" 2>&1; }
  s r-opus 22.88 70 11 $OPUS &
  s r-sol 5.49 18.6 11 $SOL &
  s r-sonnet 6.00 22.9 11 $SONNET &
  s r-haiku 0.61 2.1 11 $HAIKU &
  s r-luna 0.50 2.0 11 $LUNA &
  s r-glm 6.45 25.9 11 $GLM &
  s r-jev 0.20 1.0 6 $JEV &
  wait
}
mkdir -p $W/rest-dry
(unset ANTHROPIC_API_KEY ANTHROPIC_WORKSPACE_ID AWS_BEARER_TOKEN_BEDROCK TYPESAFE_API_KEY; run $W/rest-dry --dry-run)
n=$(grep -chE "^  11 of 11 games played to the end" $W/rest-dry/*.out | awk '{s+=$1} END {print s}')
if [ "$n" != 7 ]; then unset ANTHROPIC_API_KEY ANTHROPIC_WORKSPACE_ID AWS_BEARER_TOKEN_BEDROCK TYPESAFE_API_KEY; echo "free practice failed: $n of 7 sweeps played every game; nothing paid"; exit 1; fi
grep -q '"prompt_version": "1.2-still2"' $(ls $W/rest-dry/*.jsonl | head -1) || { echo "free practice logged the wrong prompt: nothing paid"; exit 1; }
echo "free practice passed $(date -u +%FT%TZ)"
run $OUT ""
unset ANTHROPIC_API_KEY ANTHROPIC_WORKSPACE_ID AWS_BEARER_TOKEN_BEDROCK TYPESAFE_API_KEY
echo "all sweeps done $(date -u +%FT%TZ)"
for f in $OUT/r-*.out; do echo "== $(basename $f)"; grep -E "games played to the end|unusable replies|OVER|stopped|exited" $f; done
"$PY" -m battle_city_bench.llm.replay $OUT/*.jsonl > $OUT/replay.txt 2>&1
n=$(ls $OUT/*.jsonl | wc -l); e=$(grep -c "reproduced exactly" $OUT/replay.txt)
if [ "$n" = "$e" ]; then echo "replay: every game reproduced exactly ($e of $n)"; else echo "replay: $e of $n exact"; grep -v "reproduced exactly" $OUT/replay.txt | head; fi
echo "finished $(date -u +%FT%TZ)"
