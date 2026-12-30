#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -c 16
#SBATCH --mem=32G
#SBATCH -t 02:00:00
#SBATCH -J bcb-still2
#SBATCH -o still2/%x-%j.log
# Standing still costs a life with the count-only turn line (prompt 1.2-still2: "Standing still: 2.5 s of 3 s.", without
# "If your tank doesn't move, it is destroyed in ..."), all 7 models on the 12 core maps x variation 6, the same settings as
# each model's Table 1 games. Granted by the user on 2026-11-08 at about 8 pm ET ("yes", about $48 expected for all 7).
# Code: master 1902d15, copied to code37 with the server build of code36 (sha256 4596c5aca704455d; no engine change).
# The full Python suite runs first and must pass. The Anthropic models on the user's second
# key. Two free tests first (the whole flow with the stand-in; the check broken on purpose), then one sample game per
# model (map 1), checked by gate.py (played to its end, replays exactly, no unusable answers, cost an answer within its
# bound, the cache read where it should be), then the other 11 maps only if all 7 pass. Every emergency stop covers every
# game running the full 3 minutes.
# Run: sbatch still2.sbatch all | paid | dry SUFFIX [extra gate options]
set -u
D=${BCB_WORK}; PY=$D/code24/.venv/bin/python; CODE=$D/code37; W=$D/still2; SELF=$W/still2.sbatch
MODE=$1
KEYS=$D/keys/still2.env
if [ "$MODE" != dry ]; then trap 'rm -f "$KEYS"' EXIT; fi
trap 'exit 143' TERM INT
unset ANTHROPIC_API_KEY ANTHROPIC_BASE_URL ANTHROPIC_WORKSPACE_ID OPENAI_API_KEY OPENAI_BASE_URL AWS_BEARER_TOKEN_BEDROCK TYPESAFE_API_KEY META_API_KEY
if [ "$MODE" = all ]; then
  while IFS='=' read -r k v; do [ -n "$k" ] && export "$k=$v"; done < "$KEYS"
  rm -f "$KEYS"; echo "key file read and removed"
  echo "free tests, started $(date -u +%FT%TZ)"
  (cd "$CODE/python" && env -u ANTHROPIC_API_KEY -u AWS_BEARER_TOKEN_BEDROCK -u TYPESAFE_API_KEY "$PY" -m unittest discover -s tests > $W/pytests.out 2> $W/pytests.err)
  grep -q "^OK" $W/pytests.err || { echo "FREE TEST: the Python suite failed: $(grep -E "^(Ran|FAILED)" $W/pytests.err | tr "\n" " ")"; unset ANTHROPIC_API_KEY ANTHROPIC_WORKSPACE_ID AWS_BEARER_TOKEN_BEDROCK TYPESAFE_API_KEY; exit 1; }
  echo "python suite: $(grep -E "^Ran" $W/pytests.err)"
  NOKEYS="env -u ANTHROPIC_API_KEY -u ANTHROPIC_WORKSPACE_ID -u AWS_BEARER_TOKEN_BEDROCK -u TYPESAFE_API_KEY"
  $NOKEYS bash "$SELF" dry dryp > $W/dry-p.log 2>&1 &
  $NOKEYS bash "$SELF" dry dryf --max-answers 1 > $W/dry-f.log 2>&1 &
  wait
  ok=1
  grep -q "^finished" $W/dry-p.log || { echo "FREE TEST: the pass run did not finish"; ok=0; }
  grep -q "^all samples passed" $W/dry-p.log || { echo "FREE TEST: the pass run's samples did not pass"; ok=0; }
  [ "$(grep -cE '^  ([0-9]+) of \1 games played to the end' $W/dry-p.log)" = 14 ] || { echo "FREE TEST: not 14 sweeps with every game to its end"; ok=0; }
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
echo "$MODE: code $(cat "$CODE/COMMIT"), server $(sha256sum "$CODE/env/dist/server.mjs" | cut -c1-16), on $(hostname), started $(date -u +%FT%TZ)"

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
COMMON="--seeds 6 --mode turn --decision-ticks 30 --max-seconds 180 $RULE --out $OUT $DRY"
sweep() {  # LABEL ESTIMATE STOP PARALLEL STAGES ARGS...
  local label=$1$X est=$2 stop=$3 par=$4 stages=$5; shift 5
  "$PY" -u -m battle_city_bench.llm.sweep --label "$label" --estimate "$est" --hard-max-cost "$stop" --parallel "$par" \
    --stages "$stages" "$@" $COMMON > "$OUT/$label.out" 2>&1
}
# One sample game per model (map 1).
sweep s-opus 2.08 6.4 1 1 $OPUS &
sweep s-sol 0.50 1.7 1 1 $SOL &
sweep s-sonnet 0.55 2.1 1 1 $SONNET &
sweep s-haiku 0.06 0.2 1 1 $HAIKU &
sweep s-luna 0.05 0.2 1 1 $LUNA &
sweep s-glm 0.59 2.4 1 1 $GLM &
sweep s-jev 0.02 0.1 1 1 $JEV &
wait
echo "samples done $(date -u +%FT%TZ)"
G=$W/gate.py; fail=0
check() {  # LABEL BOUND [options]
  local label=$1$X bound=$2; shift 2
  "$PY" "$G" "$OUT" --labels "$label" --sample "$label" --max-cost-per-answer "$bound" --max-answers 360 "$@" $GATE_DRY $EXTRA > "$OUT/gate-$label.txt"
  local r=$?; echo "$label: $(tail -n 1 "$OUT/gate-$label.txt")"; grep FAIL "$OUT/gate-$label.txt"; [ $r -eq 0 ] || fail=1
}
check s-opus 0.025
check s-sol 0.0065
check s-sonnet 0.009
check s-haiku 0.002
check s-luna 0.0015
check s-glm 0.011 --no-cache-check
check s-jev 0.001 --no-cache-check
if [ $fail -ne 0 ]; then
  unset ANTHROPIC_API_KEY ANTHROPIC_WORKSPACE_ID AWS_BEARER_TOKEN_BEDROCK TYPESAFE_API_KEY
  echo "stopped before the rest $(date -u +%FT%TZ)"; echo "finished $(date -u +%FT%TZ)"; exit 1
fi
echo "all samples passed $(date -u +%FT%TZ)"
sweep r-opus 22.88 70 11 $C11 $OPUS &
sweep r-sol 5.49 18.6 11 $C11 $SOL &
sweep r-sonnet 6.00 22.9 11 $C11 $SONNET &
sweep r-haiku 0.61 2.1 11 $C11 $HAIKU &
sweep r-luna 0.50 2.0 11 $C11 $LUNA &
sweep r-glm 6.45 25.9 11 $C11 $GLM &
sweep r-jev 0.20 1.0 6 $C11 $JEV &
wait
unset ANTHROPIC_API_KEY ANTHROPIC_WORKSPACE_ID AWS_BEARER_TOKEN_BEDROCK TYPESAFE_API_KEY
echo "all sweeps done $(date -u +%FT%TZ)"
for f in "$OUT"/*.out; do echo "== $(basename "$f")"; grep -E "games played to the end|unusable replies|OVER|stopped|exited" "$f"; done
"$PY" -m battle_city_bench.llm.replay "$OUT"/*.jsonl > "$OUT/replay.txt" 2>&1
n=$(ls "$OUT"/*.jsonl | wc -l); e=$(grep -c "reproduced exactly" "$OUT/replay.txt")
if [ "$n" = "$e" ]; then echo "replay: every game reproduced exactly ($e of $n)"; else echo "replay: $e of $n exact"; grep -v "reproduced exactly" "$OUT/replay.txt" | head; fi
echo "finished $(date -u +%FT%TZ)"
