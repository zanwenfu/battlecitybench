#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -c 16
#SBATCH --mem=64G
#SBATCH -t 03:00:00
#SBATCH -J bcb-q12
#SBATCH -o q12/%x-%j.log
# The paper's two questions, batches 1-3 (granted by the user on 2026-11-08, about 6 pm ET: "yes to cost", about $266
# expected for these batches), code ce656c3 (code35), turn mode, the same settings as each model's Table 1 games:
#   Q1, hints off (prompt 1.2-nohints): Opus and Sol on the 23 maps not yet played without hints x variations 6-8
#     (69 each); Sonnet, GLM and Jev on the 12 core maps x variations 6-8 (36 each).
#   Q2, limited bullets (prompt 1.2-ammo2, 30 bullets, one an answer): Opus, Sonnet, GLM and Jev on the 12 core maps x
#     variation 6 (12 each).
# Opus and Sol's hints-off games (proven settings) start at once. Every new pairing of a model and a prompt plays one
# sample game first (map 1, variation 6); tools/gate.py then checks each sample (played to its end, replays exactly, no
# unusable answers, cost an answer within its bound, the cache read for the Anthropic models), and the rest of the new
# pairings start only if every sample passes. Every emergency stop lets its games finish, except Opus without hints
# ($250 against $470 for 69 full-length games; its longest game without hints so far had 170 answers).
# Run: sbatch q12.sbatch all     (two free tests first: the whole flow with the stand-in, and the check broken on
#                                 purpose; any failure ends the job before a cent)
#      sbatch q12.sbatch dry SUFFIX [extra gate options]
set -u
D=${BCB_WORK}; PY=$D/code24/.venv/bin/python; CODE=$D/code35; W=$D/q12; SELF=$W/q12.sbatch
MODE=$1
KEYS=$D/keys/q12.env
if [ "$MODE" != dry ]; then trap 'rm -f "$KEYS"' EXIT; fi
trap 'exit 143' TERM INT
unset ANTHROPIC_API_KEY ANTHROPIC_BASE_URL ANTHROPIC_WORKSPACE_ID OPENAI_API_KEY OPENAI_BASE_URL AWS_BEARER_TOKEN_BEDROCK TYPESAFE_API_KEY META_API_KEY
if [ "$MODE" = all ]; then
  while IFS='=' read -r k v; do [ -n "$k" ] && export "$k=$v"; done < "$KEYS"
  rm -f "$KEYS"; echo "key file read and removed"
  echo "free tests, started $(date -u +%FT%TZ)"
  NOKEYS="env -u ANTHROPIC_API_KEY -u ANTHROPIC_WORKSPACE_ID -u AWS_BEARER_TOKEN_BEDROCK -u TYPESAFE_API_KEY"
  $NOKEYS bash "$SELF" dry dryp > $W/dry-p.log 2>&1 &
  $NOKEYS bash "$SELF" dry dryf --max-answers 1 > $W/dry-f.log 2>&1 &
  wait
  ok=1
  grep -q "^finished" $W/dry-p.log || { echo "FREE TEST: the pass run did not finish"; ok=0; }
  grep -q "^all samples passed" $W/dry-p.log || { echo "FREE TEST: the pass run's samples did not pass"; ok=0; }
  [ "$(grep -c 'games played to the end' $W/dry-p.log)" = 19 ] || { echo "FREE TEST: not 19 sweep reports"; ok=0; }
  [ "$(grep -cE '^  ([0-9]+) of \1 games played to the end' $W/dry-p.log)" = 19 ] || { echo "FREE TEST: a sweep did not play every game to its end"; ok=0; }
  grep -q "^replay: every game reproduced exactly" $W/dry-p.log || { echo "FREE TEST: a practice game did not replay exactly"; ok=0; }
  grep -q "^stopped before the rest" $W/dry-f.log || { echo "FREE TEST: the broken check did not stop the run"; ok=0; }
  ls $W/dry3-dryf/sweeps/r-* > /dev/null 2>&1 && { echo "FREE TEST: the rest started after a failed check"; ok=0; }
  if [ $ok -ne 1 ]; then unset ANTHROPIC_API_KEY ANTHROPIC_WORKSPACE_ID AWS_BEARER_TOKEN_BEDROCK TYPESAFE_API_KEY; echo "free tests failed: nothing paid"; exit 1; fi
  echo "free tests passed $(date -u +%FT%TZ)"
  MODE=paid
elif [ "$MODE" = paid ]; then
  while IFS='=' read -r k v; do [ -n "$k" ] && export "$k=$v"; done < "$KEYS"
  rm -f "$KEYS"; echo "key file read and removed"
fi
if [ "$MODE" = paid ]; then X=""; OUT=$W/paid; DRY=""; GATE_DRY=""; EXTRA=""
elif [ "$MODE" = dry ]; then X="-$2"; OUT=$W/dry3$X; DRY="--dry-run"; GATE_DRY="--no-cache-check"; EXTRA="${*:3}"
else echo "first argument: all, paid or dry"; exit 2; fi
cd "$CODE/python"; export PYTHONPATH=$PWD
mkdir -p "$OUT"
if ls "$OUT"/sweeps/*.json > /dev/null 2>&1; then echo "$OUT has sweeps already: pick another folder"; exit 2; fi
echo "$MODE: code $(git -C "$CODE" log --oneline -1 | cut -c1-7), server $(sha256sum "$CODE/env/dist/server.mjs" | cut -c1-16), on $(hostname), started $(date -u +%FT%TZ)"

BED="--base-url https://bedrock-runtime.us-east-1.amazonaws.com/openai/v1 --api-key-env AWS_BEARER_TOKEN_BEDROCK"
OPUS="--provider anthropic --model claude-opus-5-5 --effort medium"
SONNET="--provider anthropic --model claude-sonnet-5-5 --effort medium"
SOL="--provider openai --model global.openai.gpt-6.1-sol --effort medium --max-output-tokens 2048 --cache-rules $BED"
GLM="--provider openai --model zai.glm-5 --effort default --max-output-tokens 4096 $BED"
JEV="--provider typesafe --model jev-1.14.0 --effort default"
NH="--prompt-version 1.2-nohints"
AM="--prompt-version 1.2-ammo2 --ammo 30"
CORE11=10,12,13,15,17,20,25,28,29,30,34
OTHER23=2,3,4,5,6,7,8,9,11,14,16,18,19,21,22,23,24,26,27,31,32,33,35
COMMON="--mode turn --decision-ticks 30 --max-seconds 180 --out $OUT $DRY"
sweep() {  # LABEL ESTIMATE STOP PARALLEL STAGES SEEDS ARGS...
  local label=$1$X est=$2 stop=$3 par=$4 stages=$5 seeds=$6; shift 6
  "$PY" -u -m battle_city_bench.llm.sweep --label "$label" --estimate "$est" --hard-max-cost "$stop" --parallel "$par" \
    --stages "$stages" --seeds "$seeds" "$@" $COMMON > "$OUT/$label.out" 2>&1
}

# Proven pairings: start at once.
sweep q-opus-nh 156.24 250 69 $OTHER23 6-8 $OPUS $NH &
P_OPUS=$!
sweep q-sol-nh 28.80 96 35 $OTHER23 6-8 $SOL $NH &
P_SOL=$!
# New pairings: one sample game each.
sweep s-opus-am 1.87 6.4 1 1 6 $OPUS $AM &
sweep s-sonnet-am 0.49 2.1 1 1 6 $SONNET $AM &
sweep s-glm-am 0.53 2.4 1 1 6 $GLM $AM &
sweep s-jev-am 0.02 0.1 1 1 6 $JEV $AM &
sweep s-sonnet-nh 0.61 2.3 1 1 6 $SONNET $NH &
sweep s-glm-nh 0.65 2.6 1 1 6 $GLM $NH &
sweep s-jev-nh 0.02 0.1 1 1 6 $JEV $NH &
for p in $(jobs -p); do [ "$p" = "$P_OPUS" ] || [ "$p" = "$P_SOL" ] || wait "$p"; done
echo "samples done $(date -u +%FT%TZ)"
G=$W/gate.py; fail=0
check() {  # LABEL BOUND [options]
  local label=$1$X bound=$2; shift 2
  "$PY" "$G" "$OUT" --labels "$label" --sample "$label" --max-cost-per-answer "$bound" --max-answers 360 "$@" $GATE_DRY $EXTRA > "$OUT/gate-$label.txt"
  local r=$?; echo "$label: $(tail -n 1 "$OUT/gate-$label.txt")"; grep FAIL "$OUT/gate-$label.txt"; [ $r -eq 0 ] || fail=1
}
check s-opus-am 0.025
check s-sonnet-am 0.009
check s-glm-am 0.011 --no-cache-check
check s-jev-am 0.001 --no-cache-check
check s-sonnet-nh 0.009
check s-glm-nh 0.011 --no-cache-check
check s-jev-nh 0.001 --no-cache-check
if [ $fail -ne 0 ]; then
  echo "stopped before the rest $(date -u +%FT%TZ): Opus and Sol's hints-off games still play to their end"
  wait; unset ANTHROPIC_API_KEY ANTHROPIC_WORKSPACE_ID AWS_BEARER_TOKEN_BEDROCK TYPESAFE_API_KEY
  tail -n 14 "$OUT"/q-*.out; echo "finished $(date -u +%FT%TZ)"; exit 1
fi
echo "all samples passed $(date -u +%FT%TZ)"
sweep r-opus-am 20.60 70 11 $CORE11 6 $OPUS $AM &
sweep r-sonnet-am 5.40 23 11 $CORE11 6 $SONNET $AM &
sweep r-glm-am 5.80 26 11 $CORE11 6 $GLM $AM &
sweep r-jev-am 0.18 1.0 6 $CORE11 6 $JEV $AM &
sweep r-sonnet-nh-a 20.00 74 33 $CORE11 6-8 $SONNET $NH &
sweep r-sonnet-nh-b 1.20 4.5 2 1 7-8 $SONNET $NH &
sweep r-glm-nh-a 21.60 83 20 $CORE11 6-8 $GLM $NH &
sweep r-glm-nh-b 1.30 5.0 2 1 7-8 $GLM $NH &
sweep r-jev-nh-a 0.69 3.3 8 $CORE11 6-8 $JEV $NH &
sweep r-jev-nh-b 0.04 0.2 2 1 7-8 $JEV $NH &
wait
unset ANTHROPIC_API_KEY ANTHROPIC_WORKSPACE_ID AWS_BEARER_TOKEN_BEDROCK TYPESAFE_API_KEY
echo "all sweeps done $(date -u +%FT%TZ)"
for f in "$OUT"/*.out; do echo "== $(basename "$f")"; grep -E "games played to the end|unusable replies|OVER|stopped|exited" "$f"; done
"$PY" -m battle_city_bench.llm.replay "$OUT"/*.jsonl > "$OUT/replay.txt" 2>&1
n=$(ls "$OUT"/*.jsonl | wc -l); e=$(grep -c "reproduced exactly" "$OUT/replay.txt")
if [ "$n" = "$e" ]; then echo "replay: every game reproduced exactly ($e of $n)"; else echo "replay: $e of $n exact"; grep -v "reproduced exactly" "$OUT/replay.txt" | head; fi
echo "finished $(date -u +%FT%TZ)"
