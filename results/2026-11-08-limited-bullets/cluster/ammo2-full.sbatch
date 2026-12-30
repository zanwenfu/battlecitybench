#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -c 8
#SBATCH --mem=16G
#SBATCH -t 02:00:00
#SBATCH -J bcb-ammo2-full
#SBATCH -o ammo/%x-%j.log
# The limited-bullets rule, version 2 (prompt 1.2-ammo2: 30 bullets, each answer fires at most one), the rest of the test,
# commit ce656c3 (code35), variation 6, all in one job:
#   batch 1, at once: Haiku (Anthropic key) and Luna (AWS credits) on the other 8 test maps; Sol (AWS credits) on maps 1
#     and 10 as a sample;
#   then tools/gate.py (copied to $D/ammo/gate.py; it is newer than the code): every game played to its end and replays exactly; Sol: no unusable answers, the cached rules read,
#     at most $0.0065 an answer and 200 answers a game. Any failure ends the job before batch 2;
#   batch 2: Sol on the other 10 test maps.
# Granted by the user on 2026-11-08 at about 4:00 pm ET ("now yes, go"; the $1,100 limit set aside for now: "don't worry
# about the 1100 budget first"). Every emergency stop covers every game running the full 3 minutes.
# Run: sbatch ammo2-full.sbatch all    (the two free tests below, checked, then paid; any failure ends it before a cent)
#      sbatch ammo2-full.sbatch paid
#      sbatch ammo2-full.sbatch dry SUFFIX [extra gate options]   (free: the stand-in, no key, its own folder)
# "all" exists because the cluster was full (8 Nov, 4 pm ET: the earliest start about 8 pm), so the free tests and the
# paid run share one place in the queue: "dry dryp" must play both batches and pass the gate; "dry dryf --max-answers 1"
# (the gate broken on purpose) must stop before batch 2.
set -u
D=${BCB_WORK}; PY=$D/code24/.venv/bin/python; CODE=$D/code35; SELF=$D/ammo/ammo2-full.sbatch
MODE=$1
KEYS=$D/keys/ammo2-full.env
# Only the paid run owns the key file (a free test removing it on exit would leave the paid run without keys).
if [ "$MODE" != dry ]; then trap 'rm -f "$KEYS"' EXIT; fi
trap 'exit 143' TERM INT
unset ANTHROPIC_API_KEY ANTHROPIC_BASE_URL ANTHROPIC_WORKSPACE_ID OPENAI_API_KEY OPENAI_BASE_URL AWS_BEARER_TOKEN_BEDROCK TYPESAFE_API_KEY META_API_KEY
KEYS_READ=""
if [ "$MODE" = all ]; then
  while IFS='=' read -r k v; do [ -n "$k" ] && export "$k=$v"; done < "$KEYS"
  rm -f "$KEYS"; KEYS_READ=1; echo "key file read and removed"
  echo "free tests, started $(date -u +%FT%TZ)"
  NOKEYS="env -u ANTHROPIC_API_KEY -u ANTHROPIC_WORKSPACE_ID -u AWS_BEARER_TOKEN_BEDROCK"
  $NOKEYS bash "$SELF" dry dryp > $D/ammo/dry3-dryp.log 2>&1 &
  $NOKEYS bash "$SELF" dry dryf --max-answers 1 > $D/ammo/dry3-dryf.log 2>&1 &
  wait
  P=$D/ammo/dry3-dryp; F=$D/ammo/dry3-dryf; ok=1
  grep -q "^finished" $D/ammo/dry3-dryp.log || { echo "FREE TEST: the pass run did not finish"; ok=0; }
  [ "$(tail -n 1 $P/gate.txt 2>/dev/null)" = "GATE PASSED" ] || { echo "FREE TEST: the pass run's gate did not pass"; ok=0; }
  for s in haiku-b luna-b sol-a sol-b; do
    grep -qE "^  ([0-9]+) of \1 games played to the end" $P/ammo30once-$s-dryp.out || { echo "FREE TEST: $s did not play every game to its end"; ok=0; }
  done
  [ "$(grep -c 'reproduced exactly' $D/ammo/dry3-dryp.log)" = 10 ] || { echo "FREE TEST: batch 2 did not replay 10 of 10 exactly"; ok=0; }
  grep -q "^stopped before batch 2" $D/ammo/dry3-dryf.log || { echo "FREE TEST: the broken gate did not stop the run"; ok=0; }
  [ "$(tail -n 1 $F/gate.txt 2>/dev/null | cut -c1-11)" = "GATE FAILED" ] || { echo "FREE TEST: the broken gate did not fail"; ok=0; }
  [ ! -e $F/sweeps/ammo30once-sol-b-dryf.json ] || { echo "FREE TEST: batch 2 started after a failed gate"; ok=0; }
  if [ $ok -ne 1 ]; then unset ANTHROPIC_API_KEY ANTHROPIC_WORKSPACE_ID AWS_BEARER_TOKEN_BEDROCK; echo "free tests failed: nothing paid"; exit 1; fi
  echo "free tests passed $(date -u +%FT%TZ)"
  MODE=paid
fi
if [ "$MODE" = paid ]; then X=""; OUT=$D/ammo/paid2; DRY=""; GATE_OPTS=""
elif [ "$MODE" = dry ]; then X="-$2"; OUT=$D/ammo/dry3$X; DRY="--dry-run"; GATE_OPTS="--no-cache-check --max-answers 400 ${*:3}"
else echo "first argument: all, paid or dry"; exit 2; fi
cd "$CODE/python"; export PYTHONPATH=$PWD
H=ammo30once-haiku-b$X; L=ammo30once-luna-b$X; S1=ammo30once-sol-a$X; S2=ammo30once-sol-b$X
mkdir -p "$OUT"
for label in $H $L $S1 $S2; do
  if [ -e "$OUT/sweeps/$label.json" ]; then echo "$label has been played: pick another suffix"; exit 2; fi
done
if [ "$MODE" = paid ] && [ -z "$KEYS_READ" ]; then
  while IFS='=' read -r k v; do [ -n "$k" ] && export "$k=$v"; done < "$KEYS"
  rm -f "$KEYS"; echo "key file read and removed"
fi
echo "$MODE: code $(git -C "$CODE" log --oneline -1 | cut -c1-7), server $(sha256sum "$CODE/env/dist/server.mjs" | cut -c1-16), on $(hostname), started $(date -u +%FT%TZ)"
COMMON="--seeds 6 --mode turn --decision-ticks 30 --max-seconds 180 --prompt-version 1.2-ammo2 --ammo 30 --out $OUT $DRY"
BEDROCK="--provider openai --effort medium --base-url https://bedrock-runtime.us-east-1.amazonaws.com/openai/v1 --api-key-env AWS_BEARER_TOKEN_BEDROCK --cache-rules"
EIGHT=15,17,20,25,28,29,30,34
"$PY" -u -m battle_city_bench.llm.sweep --label $H --provider anthropic --model claude-haiku-5-5 --effort medium \
  --stages $EIGHT --parallel 8 --estimate 0.50 --hard-max-cost 1.55 $COMMON > "$OUT/$H.out" 2>&1 &
"$PY" -u -m battle_city_bench.llm.sweep --label $L --model global.openai.gpt-6-luna --max-output-tokens 4096 $BEDROCK \
  --stages $EIGHT --parallel 8 --estimate 0.42 --hard-max-cost 1.45 $COMMON > "$OUT/$L.out" 2>&1 &
"$PY" -u -m battle_city_bench.llm.sweep --label $S1 --model global.openai.gpt-6.1-sol --max-output-tokens 2048 $BEDROCK \
  --stages 1,10 --parallel 2 --estimate 1.20 --hard-max-cost 4.40 $COMMON > "$OUT/$S1.out" 2>&1 &
wait
echo "batch 1 done $(date -u +%FT%TZ)"
tail -n 16 "$OUT/$H.out" "$OUT/$L.out" "$OUT/$S1.out"
"$PY" "$D/ammo/gate.py" "$OUT" --labels $H $L $S1 --sample $S1 $GATE_OPTS > "$OUT/gate.txt"
GATE=$?
tail -n 1 "$OUT/gate.txt"; grep FAIL "$OUT/gate.txt"
if [ $GATE -ne 0 ]; then
  unset ANTHROPIC_API_KEY ANTHROPIC_WORKSPACE_ID AWS_BEARER_TOKEN_BEDROCK
  echo "stopped before batch 2 $(date -u +%FT%TZ)"; exit 1
fi
"$PY" -u -m battle_city_bench.llm.sweep --label $S2 --model global.openai.gpt-6.1-sol --max-output-tokens 2048 $BEDROCK \
  --stages 12,13,15,17,20,25,28,29,30,34 --parallel 10 --estimate 6.00 --hard-max-cost 22.00 $COMMON > "$OUT/$S2.out" 2>&1
unset ANTHROPIC_API_KEY ANTHROPIC_WORKSPACE_ID AWS_BEARER_TOKEN_BEDROCK
echo "batch 2 done $(date -u +%FT%TZ)"
tail -n 20 "$OUT/$S2.out"
"$PY" -m battle_city_bench.llm.replay $("$PY" -c "import json,sys; print(' '.join(sys.argv[2] + '/' + g['log'] for g in json.load(open(sys.argv[1]))['games']))" "$OUT/sweeps/$S2.json" "$OUT") \
  | sed "s|$OUT/||" | cut -c1-200
echo "finished $(date -u +%FT%TZ)"
