#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -c 16
#SBATCH --mem=32G
#SBATCH -t 02:00:00
#SBATCH -J bcb-q12-rest
#SBATCH -o q12/%x-%j.log
# The rest of batches 1-3 (q12.sbatch held them at its check, 8 Nov ~6 pm ET, because the first Anthropic key was short of
# credit): Sonnet, GLM and Jev hints off, and Opus, Sonnet, GLM and Jev under limited bullets, with exactly q12.sbatch's
# settings, estimates and emergency stops; the Anthropic models on the user's second key. Submitted only after the
# seven sample games passed the real check (q12/paid/gate-s-*.txt, "REAL RESULT: PASSED", read by hand), and the job
# checks those lines again before any game. A free practice run of the same sweeps first.
set -u
D=${BCB_WORK}; PY=$D/code24/.venv/bin/python; CODE=$D/code35; W=$D/q12
KEYS=$D/keys/q12-rest.env
trap 'rm -f "$KEYS"' EXIT
trap 'exit 143' TERM INT
unset ANTHROPIC_API_KEY ANTHROPIC_BASE_URL ANTHROPIC_WORKSPACE_ID OPENAI_API_KEY OPENAI_BASE_URL AWS_BEARER_TOKEN_BEDROCK TYPESAFE_API_KEY META_API_KEY
while IFS='=' read -r k v; do [ -n "$k" ] && export "$k=$v"; done < "$KEYS"
rm -f "$KEYS"; echo "key file read and removed"
passed=$(grep -l "^REAL RESULT: PASSED" $W/paid/gate-s-*.txt 2>/dev/null | wc -l)
if [ "$passed" != 7 ]; then echo "only $passed of 7 samples passed the real check: nothing run"; exit 1; fi
cd "$CODE/python"; export PYTHONPATH=$PWD
echo "code $(git -C "$CODE" log --oneline -1 | cut -c1-7), server $(sha256sum "$CODE/env/dist/server.mjs" | cut -c1-16), on $(hostname), started $(date -u +%FT%TZ)"
BED="--base-url https://bedrock-runtime.us-east-1.amazonaws.com/openai/v1 --api-key-env AWS_BEARER_TOKEN_BEDROCK"
OPUS="--provider anthropic --model claude-opus-5-5 --effort medium"
SONNET="--provider anthropic --model claude-sonnet-5-5 --effort medium"
GLM="--provider openai --model zai.glm-5 --effort default --max-output-tokens 4096 $BED"
JEV="--provider typesafe --model jev-1.14.0 --effort default"
NH="--prompt-version 1.2-nohints"
AM="--prompt-version 1.2-ammo2 --ammo 30"
C11=10,12,13,15,17,20,25,28,29,30,34
run() {  # OUT DRY
  local out=$1 dry=$2
  s() { local label=$1 est=$2 stop=$3 par=$4 stages=$5 seeds=$6; shift 6
    "$PY" -u -m battle_city_bench.llm.sweep --label "$label" --estimate "$est" --hard-max-cost "$stop" --parallel "$par" \
      --stages "$stages" --seeds "$seeds" "$@" --mode turn --decision-ticks 30 --max-seconds 180 --out "$out" $dry > "$out/$label.out" 2>&1; }
  s r-opus-am 20.60 70 11 $C11 6 $OPUS $AM &
  s r-sonnet-am 5.40 23 11 $C11 6 $SONNET $AM &
  s r-glm-am 5.80 26 11 $C11 6 $GLM $AM &
  s r-jev-am 0.18 1.0 6 $C11 6 $JEV $AM &
  s r-sonnet-nh-a 20.00 74 33 $C11 6-8 $SONNET $NH &
  s r-sonnet-nh-b 1.20 4.5 2 1 7-8 $SONNET $NH &
  s r-glm-nh-a 21.60 83 20 $C11 6-8 $GLM $NH &
  s r-glm-nh-b 1.30 5.0 2 1 7-8 $GLM $NH &
  s r-jev-nh-a 0.69 3.3 8 $C11 6-8 $JEV $NH &
  s r-jev-nh-b 0.04 0.2 2 1 7-8 $JEV $NH &
  wait
}
mkdir -p $W/rest-dry $W/paid3
run $W/rest-dry --dry-run
n=$(grep -chE "^  ([0-9]+) of \1 games played to the end" $W/rest-dry/*.out | awk '{s+=$1} END {print s}')
if [ "$n" != 10 ]; then echo "free practice failed: $n of 10 sweeps played every game; nothing paid"; exit 1; fi
echo "free practice passed $(date -u +%FT%TZ)"
run $W/paid3 ""
unset ANTHROPIC_API_KEY ANTHROPIC_WORKSPACE_ID AWS_BEARER_TOKEN_BEDROCK TYPESAFE_API_KEY
for f in $W/paid3/*.out; do echo "== $(basename $f)"; grep -E "games played to the end|unusable replies|OVER|stopped|exited" $f; done
"$PY" -m battle_city_bench.llm.replay $W/paid3/*.jsonl > $W/paid3/replay.txt 2>&1
echo "replay: $(grep -c 'reproduced exactly' $W/paid3/replay.txt) of $(ls $W/paid3/*.jsonl | wc -l) exact"
echo "finished $(date -u +%FT%TZ)"
