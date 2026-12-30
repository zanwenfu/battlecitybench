#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -c 16
#SBATCH --mem=64G
#SBATCH -t 04:00:00
#SBATCH -J bcb-final
#SBATCH -o final/%x-%j.log
# The final paid runs (the user's yes, 2026-11-08 about 11:07 pm ET: "yes to this final list", about $70 with the board
# reading; Claude through Amazon: "you can use claude from aws now instead of anthropic key"), code a7f85e0 (code38), turn
# mode, each model's exact settings of its earlier games; plan: research_notes/analysis_plan_confirm_2026-11-08.md,
# amendment.
#   Run A, hints off (prompt 1.2-nohints): Sonnet and Jev on the 23 maps not yet played without hints x variations 6-8.
#   Run B, limited bullets (prompt 1.2-ammo2, 30 bullets, one an answer): Sol, Sonnet, Haiku, Luna, GLM and Jev on the
#     23 maps x variation 6.
# Sonnet and Haiku go through Amazon Bedrock's Anthropic Messages route (the same request with Bedrock's model id; no
# Anthropic key is in this job). Every sweep plays one sample game first (map 2, variation 6); tools/gate.py then checks
# each (played to its end, replays exactly, no unusable answers, cost an answer within its bound, the cache read), and the
# rest start only if every sample passes. Sonnet runs at most 18 games at once: Bedrock reserves each request's 16,000
# output cap against the 6M tokens a minute of the account's Sonnet 5.5 limit. Every emergency stop lets its games finish.
# Run: sbatch final.sbatch all     (two free tests first: the whole flow with the stand-in, and the check broken on
#                                   purpose; any failure ends the job before a cent)
#      sbatch final.sbatch dry SUFFIX [extra gate options]
set -u
D=${BCB_WORK}; PY=$D/code24/.venv/bin/python; CODE=$D/code38; W=$D/final; SELF=$W/final.sbatch
MODE=$1
KEYS=$D/keys/final.env
if [ "$MODE" != dry ]; then trap 'rm -f "$KEYS"' EXIT; fi
trap 'exit 143' TERM INT
unset ANTHROPIC_API_KEY ANTHROPIC_BASE_URL ANTHROPIC_WORKSPACE_ID OPENAI_API_KEY OPENAI_BASE_URL AWS_BEARER_TOKEN_BEDROCK TYPESAFE_API_KEY META_API_KEY
if [ "$MODE" = all ]; then
  while IFS= read -r line; do [ -n "$line" ] && export "$line"; done < "$KEYS"  # whole lines: read with IFS='=' drops a key's trailing '='
  rm -f "$KEYS"; echo "key file read and removed"
  echo "free tests, started $(date -u +%FT%TZ)"
  NOKEYS="env -u AWS_BEARER_TOKEN_BEDROCK -u TYPESAFE_API_KEY"
  $NOKEYS bash "$SELF" dry dryp > $W/dry-p.log 2>&1 &
  $NOKEYS bash "$SELF" dry dryf --max-answers 1 > $W/dry-f.log 2>&1 &
  wait
  ok=1
  grep -q "^finished" $W/dry-p.log || { echo "FREE TEST: the pass run did not finish"; ok=0; }
  grep -q "^all samples passed" $W/dry-p.log || { echo "FREE TEST: the pass run's samples did not pass"; ok=0; }
  [ "$(grep -c 'games played to the end' $W/dry-p.log)" = 18 ] || { echo "FREE TEST: not 18 sweep reports"; ok=0; }
  [ "$(grep -cE '^  ([0-9]+) of \1 games played to the end' $W/dry-p.log)" = 18 ] || { echo "FREE TEST: a sweep did not play every game to its end"; ok=0; }
  grep -q "^replay: every game reproduced exactly (276 of 276)" $W/dry-p.log || { echo "FREE TEST: not all 276 practice games replayed exactly"; ok=0; }
  grep -q "^stopped before the rest" $W/dry-f.log || { echo "FREE TEST: the broken check did not stop the run"; ok=0; }
  ls $W/dry3-dryf/sweeps/r-* > /dev/null 2>&1 && { echo "FREE TEST: the rest started after a failed check"; ok=0; }
  if [ $ok -ne 1 ]; then unset AWS_BEARER_TOKEN_BEDROCK TYPESAFE_API_KEY; echo "free tests failed: nothing paid"; exit 1; fi
  echo "free tests passed $(date -u +%FT%TZ)"
  MODE=paid
elif [ "$MODE" = paid ]; then
  while IFS= read -r line; do [ -n "$line" ] && export "$line"; done < "$KEYS"  # whole lines: read with IFS='=' drops a key's trailing '='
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
CLA="--base-url https://bedrock-runtime.us-east-1.amazonaws.com/anthropic --api-key-env AWS_BEARER_TOKEN_BEDROCK"
SONNET="--provider anthropic --model claude-sonnet-5-5 --effort medium $CLA"
HAIKU="--provider anthropic --model claude-haiku-5-5 --effort medium $CLA"
SOL="--provider openai --model global.openai.gpt-6.1-sol --effort medium --max-output-tokens 2048 --cache-rules $BED"
LUNA="--provider openai --model global.openai.gpt-6-luna --effort medium --max-output-tokens 4096 --cache-rules $BED"
GLM="--provider openai --model zai.glm-5 --effort default --max-output-tokens 4096 $BED"
JEV="--provider typesafe --model jev-1.14.0 --effort default"
NH="--prompt-version 1.2-nohints"
AM="--prompt-version 1.2-ammo2 --ammo 30"
REST22=3,4,5,6,7,8,9,11,14,16,18,19,21,22,23,24,26,27,31,32,33,35
COMMON="--mode turn --decision-ticks 30 --max-seconds 180 --out $OUT $DRY"
sweep() {  # LABEL ESTIMATE STOP PARALLEL STAGES SEEDS ARGS...
  local label=$1$X est=$2 stop=$3 par=$4 stages=$5 seeds=$6; shift 6
  "$PY" -u -m battle_city_bench.llm.sweep --label "$label" --estimate "$est" --hard-max-cost "$stop" --parallel "$par" \
    --stages "$stages" --seeds "$seeds" "$@" $COMMON > "$OUT/$label.out" 2>&1
}

# One sample game for every sweep: map 2, variation 6.
sweep s-sonnet-nh 0.61 2.3 1 2 6 $SONNET $NH &
sweep s-jev-nh 0.02 0.1 1 2 6 $JEV $NH &
sweep s-sol-am 0.45 1.7 1 2 6 $SOL $AM &
sweep s-sonnet-am 0.49 2.1 1 2 6 $SONNET $AM &
sweep s-haiku-am 0.07 0.25 1 2 6 $HAIKU $AM &
sweep s-luna-am 0.05 0.2 1 2 6 $LUNA $AM &
sweep s-glm-am 0.53 2.4 1 2 6 $GLM $AM &
sweep s-jev-am 0.02 0.1 1 2 6 $JEV $AM &
wait
echo "samples done $(date -u +%FT%TZ)"
G=$CODE/results/2026-11-08-limited-bullets/tools/gate.py; fail=0
check() {  # LABEL BOUND [options]
  local label=$1$X bound=$2; shift 2
  "$PY" "$G" "$OUT" --labels "$label" --sample "$label" --max-cost-per-answer "$bound" --max-answers 360 "$@" $GATE_DRY $EXTRA > "$OUT/gate-$label.txt"
  local r=$?; echo "$label: $(tail -n 1 "$OUT/gate-$label.txt")"; grep FAIL "$OUT/gate-$label.txt"; [ $r -eq 0 ] || fail=1
}
check s-sonnet-nh 0.009
check s-jev-nh 0.001 --no-cache-check
check s-sol-am 0.0065
check s-sonnet-am 0.009
check s-haiku-am 0.002
check s-luna-am 0.002
check s-glm-am 0.011 --no-cache-check
check s-jev-am 0.001 --no-cache-check
if [ $fail -ne 0 ]; then
  unset AWS_BEARER_TOKEN_BEDROCK TYPESAFE_API_KEY
  echo "stopped before the rest $(date -u +%FT%TZ)"; echo "finished $(date -u +%FT%TZ)"; exit 1
fi
echo "all samples passed $(date -u +%FT%TZ)"
sweep r-sonnet-nh-a 26.90 100 12 $REST22 6-8 $SONNET $NH &
sweep r-sonnet-nh-b 0.85 3.2 2 2 7-8 $SONNET $NH &
sweep r-jev-nh-a 0.95 4.5 8 $REST22 6-8 $JEV $NH &
sweep r-jev-nh-b 0.04 0.2 2 2 7-8 $JEV $NH &
sweep r-sol-am 9.30 34 11 $REST22 6 $SOL $AM &
sweep r-sonnet-am 10.10 37 4 $REST22 6 $SONNET $AM &
sweep r-haiku-am 1.30 4.8 11 $REST22 6 $HAIKU $AM &
sweep r-luna-am 0.95 3.5 11 $REST22 6 $LUNA $AM &
sweep r-glm-am 10.20 40 11 $REST22 6 $GLM $AM &
sweep r-jev-am 0.55 2.5 6 $REST22 6 $JEV $AM &
wait
unset AWS_BEARER_TOKEN_BEDROCK TYPESAFE_API_KEY
echo "all sweeps done $(date -u +%FT%TZ)"
for f in "$OUT"/*.out; do echo "== $(basename "$f")"; grep -E "games played to the end|unusable replies|OVER|stopped|exited" "$f"; done
"$PY" -m battle_city_bench.llm.replay "$OUT"/*.jsonl > "$OUT/replay.txt" 2>&1
n=$(ls "$OUT"/*.jsonl | wc -l); e=$(grep -c "reproduced exactly" "$OUT/replay.txt")
if [ "$n" = "$e" ]; then echo "replay: every game reproduced exactly ($e of $n)"; else echo "replay: $e of $n exact"; grep -v "reproduced exactly" "$OUT/replay.txt" | head; fi
echo "finished $(date -u +%FT%TZ)"
