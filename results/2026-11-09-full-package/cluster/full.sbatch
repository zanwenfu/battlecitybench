#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -c 16
#SBATCH --mem=64G
#SBATCH -t 04:00:00
#SBATCH -J bcb-full
#SBATCH -o full/%x-%j.log
# The extra Full package (the user's yes, 2026-11-09 about 2:20 am ET, about $250-270: "yes to Full, but make sure you are
# so careful and thoughtful that every single cent is spent correctly and wisely and necessarily"; then "finish the last
# credits from my anthropic key ... and the rest can go through aws"). Code 2e93407 (code42: python/ and env/ as at the
# current commit). Plan: results/2026-11-09-full-package/README.md. Every game uses its earlier games' exact settings
# (checked free, word for word, against 8 earlier games), except the route of Claude (Amazon Bedrock's Anthropic Messages
# route, the same request) and Sol's and Luna's cache marks (the same text):
#   1. Opus under limited bullets (1.2-ammo2, 30 bullets, one an answer), the 23 fresh maps x variation 6, on the user's
#      second Anthropic key (its last $51.73); what the key can't safely cover in batch 3 goes through Bedrock.
#   2. The duel round robin (versus-4, mirrored, fair pickups OFF as in the 700 games of 3-4 Nov, 180 s) completed with
#      Sonnet and GLM: 11 new pairs x 35 maps x both sides.
#   3. The free-for-all (Rule 2, arena-1, 60 s, 3 lives, 0.5 s a turn) on the 23 maps not yet played, the seats turning on
#      from the 12 games played, so that over all 35 games every model sits in every tank number 5 times.
#   4. One against two (Rule 1): Sol against Haiku and Luna on the 9 core maps not yet played, each map laid out exactly as
#      Sol against GLM and Jev was (pair order, ends, tank numbers).
# Three paid batches, each submitted only after the last one's results were read: samples (map 2 of every duel pair from
# both sides, one game of each other sweep), then half 1, then half 2. A batch refuses to start unless the batch before
# passed its check (tools/gate_full.py). Free practice first: "dry" plays all three batches with stand-ins and checks them;
# "refuse" proves a batch won't start without a passed check.
# After the samples (9 Nov, 3:20 am ET): the free-for-all's halves at 6 games at once, estimate $22 and stop $40 (the
# sample ran the full 60 s: $2.69, every model's cost an answer as before, more answers).
# After half 1 (9 Nov, about 4 am ET): GLM answered in 7.5 s (1.2 s on 8 Nov), so its pairs ran longest; half 2 plays
# Sonnet-GLM and Sonnet-Haiku 3 at once (was 2), GLM-Haiku and GLM-Jev 5 (was 3), still within Sonnet's tokens a minute.
# Run: sbatch full.sbatch dry | refuse | samples | half1 | half2 K2N K2EST K2STOP
#   (half2: Opus's first K2N maps of the last 11 on the second key with estimate K2EST and stop K2STOP; the rest Bedrock)
set -u
D=${BCB_WORK}; PY=$D/code24/.venv/bin/python; CODE=$D/code42; W=$D/full
PHASE=$1
trap 'exit 143' TERM INT
unset ANTHROPIC_API_KEY ANTHROPIC_BASE_URL ANTHROPIC_WORKSPACE_ID OPENAI_API_KEY OPENAI_BASE_URL AWS_BEARER_TOKEN_BEDROCK TYPESAFE_API_KEY META_API_KEY
BCB_KEY2=""; BCB_WS2=""
read_keys() {  # whole lines (read with IFS='=' drops a key's trailing '='); the Anthropic key stays unexported
  local keys=$1 line
  [ -f "$keys" ] || { echo "no key file"; exit 2; }
  while IFS= read -r line; do
    case "$line" in
      AWS_BEARER_TOKEN_BEDROCK=*|TYPESAFE_API_KEY=*) export "$line" ;;
      BCB_KEY2=*|BCB_WS2=*) declare -g "$line" ;;
    esac
  done < "$keys"
  rm -f "$keys"; echo "key file read and removed"
  [ -n "${AWS_BEARER_TOKEN_BEDROCK:-}" ] && [ -n "${TYPESAFE_API_KEY:-}" ] || { echo "a key is missing: nothing paid"; exit 2; }
  [ "$2" = no-key2 ] || { [ -n "$BCB_KEY2" ] && [ -n "$BCB_WS2" ]; } || { echo "the second Anthropic key is missing: nothing paid"; exit 2; }
  echo "keys: AWS ...${AWS_BEARER_TOKEN_BEDROCK: -4}, TypeSafe ...${TYPESAFE_API_KEY: -4}, Anthropic 2 ...${BCB_KEY2: -4}"
}
cd "$CODE/python"; export PYTHONPATH=$PWD
G=$W/gate_full.py; PL=$W/players
NEW23=2,3,4,5,6,7,8,9,11,14,16,18,19,21,22,23,24,26,27,31,32,33,35
FFA28=25,28,29,30,34,$NEW23        # the 5 maps played last (rotations 0-4) first, skipped, so the seats turn on from there
R1_12=1,10,12,13,15,17,20,25,28,29,30,34
OPUS_H1=3,4,5,6,7,8,9,11,14,16,18; OPUS_H2=(19 21 22 23 24 26 27 31 32 33 35)
DUEL_H1=1,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,18; DUEL_H2=19,20,21,22,23,24,25,26,27,28,29,30,31,32,33,34,35
CLA="--base-url https://bedrock-runtime.us-east-1.amazonaws.com/anthropic --api-key-env AWS_BEARER_TOKEN_BEDROCK"
OPUS="--provider anthropic --model claude-opus-5-5 --effort medium"
AM="--prompt-version 1.2-ammo2 --ammo 30 --seeds 6 --mode turn --decision-ticks 30 --max-seconds 180"
VS="--versus-prompt versus-4 --mirrored --no-fair-pickups --seeds 6 --mode turn --decision-ticks 30 --max-seconds 180"
AR="--seeds 6 --mode turn --decision-ticks 30 --max-seconds 60 --lives 3"
# The 11 pairs: name, then each batch's games at once, then estimates (logged dollars) for 2 and for 34 games: mean 22
# answers a seat a game at each model's measured cost an answer (Opus 0.0155, Sonnet 0.0054, GLM 0.0062, Sol 0.0044,
# Luna 0.0008, Haiku 0.0006, Jev 0.0003). Sonnet's games at once are capped by its 6M tokens a minute on Bedrock, which
# reserves each request's 16,000-token output cap: about 195 answers a minute in the duels, 48 in the free-for-all.
PAIRS="sonnet-opus:3:0.92:15.6 sonnet-sol:3:0.43:7.3 sonnet-luna:5:0.27:4.6 sonnet-haiku:3:0.26:4.5 sonnet-jev:2:0.25:4.3
sonnet-glm5:3:0.51:8.7 glm5-opus:4:0.95:16.2 glm5-sol:3:0.47:7.9 glm5-luna:5:0.31:5.2 glm5-haiku:5:0.30:5.1 glm5-jev:5:0.29:4.9"

if [ "$PHASE" = dry ]; then
  DRY="--dry-run"; ROOT=$W/dry; FF=$PL/ffa-dry.json; RR=$PL/rule1-dry.json; GSEATS="--no-cache-check"
  [ -e "$ROOT" ] && { echo "$ROOT exists: remove it first"; exit 2; }
elif [ "$PHASE" = refuse ]; then
  ROOT=$W/refuse; rm -rf "$ROOT"; mkdir -p "$ROOT/samples"; echo "GATE FAILED: on purpose" > "$ROOT/samples/gate.txt"
elif [ "$PHASE" = samples ] || [ "$PHASE" = half1 ] || [ "$PHASE" = half2 ]; then
  DRY=""; ROOT=$W/paid; FF=$PL/ffa.json; RR=$PL/rule1.json; GSEATS="--seats"
else echo "first argument: dry, refuse, samples, half1 or half2"; exit 2; fi
mkdir -p "$ROOT"
echo "$PHASE: code $(cat "$CODE/COMMIT"), server $(sha256sum "$CODE/env/dist/server.mjs" | cut -c1-16), on $(hostname), started $(date -u +%FT%TZ)"

waitall() {  # every sweep of the batch, not the spending guard (which never ends by itself)
  local p
  for p in $(jobs -p); do [ "$p" = "${GUARD:-}" ] || wait "$p"; done
}
passed() { [ "$(tail -n 1 "$ROOT/$1/gate.txt" 2>/dev/null)" = "GATE PASSED" ]; }
start() {  # BATCH: refuse unless the batch before passed its check and this one hasn't been played
  local b=$1 before=$2
  if [ -n "$before" ] && ! passed "$before"; then echo "REFUSED: $before has not passed its check"; return 1; fi
  if ls "$ROOT/$b"/sweeps/*.json > /dev/null 2>&1; then echo "REFUSED: $b has been played"; return 1; fi
  mkdir -p "$ROOT/$b"; return 0
}
duels() {  # BATCH STAGES WHICH(2=samples,3=halves)
  local b=$1 stages=$2 col=$3 p name par est hard
  for p in $PAIRS; do
    IFS=: read -r name par e2 e34 <<< "$p"
    if [ "$col" = 2 ]; then est=$e2; par=2; hard=$(awk -v e="$e2" 'BEGIN{printf "%.2f", e + (e > 0.6 ? 5 : 3)}')
    else est=$e34; hard=$(awk -v e="$e34" 'BEGIN{printf "%.2f", 2 * e}'); fi
    "$PY" -u -m battle_city_bench.llm.sweep --label "f-$b-$name" --versus "$PL/duel-$name.json" --stages "$stages" $VS \
      --parallel "$par" --estimate "$est" --hard-max-cost "$hard" --out "$ROOT/$b" $DRY > "$ROOT/$b/f-$b-$name.out" 2>&1 &
  done
}
arena() {  # BATCH GAME LABEL PLAYERS STAGES SKIP SAMPLE PARALLEL EST HARD [more]
  local b=$1 game=$2 label=$3 players=$4 stages=$5 skip=$6 sample=$7 par=$8 est=$9 hard=${10}; shift 10
  "$PY" -u -m battle_city_bench.llm.arena_sweep --label "f-$b-$label" --game "$game" --players "$players" --stages "$stages" \
    --skip "$skip" --sample "$sample" $AR --parallel "$par" --estimate "$est" --hard-max-cost "$hard" --out "$ROOT/$b" $DRY "$@" \
    > "$ROOT/$b/f-$b-$label.out" 2>&1 &
}
opus_key2() {  # BATCH STAGES PARALLEL EST HARD: the second Anthropic key, given to this sweep alone
  local b=$1 stages=$2 par=$3 est=$4 hard=$5
  if [ -n "$DRY" ]; then
    "$PY" -u -m battle_city_bench.llm.sweep --label "f-$b-k2-opus-am" $OPUS $AM --stages "$stages" --parallel "$par" \
      --estimate "$est" --hard-max-cost "$hard" --out "$ROOT/$b" $DRY > "$ROOT/$b/f-$b-k2-opus-am.out" 2>&1 &
  else
    env -u AWS_BEARER_TOKEN_BEDROCK -u TYPESAFE_API_KEY ANTHROPIC_API_KEY="$BCB_KEY2" ANTHROPIC_WORKSPACE_ID="$BCB_WS2" \
      "$PY" -u -m battle_city_bench.llm.sweep --label "f-$b-k2-opus-am" $OPUS $AM --stages "$stages" --parallel "$par" \
      --estimate "$est" --hard-max-cost "$hard" --out "$ROOT/$b" > "$ROOT/$b/f-$b-k2-opus-am.out" 2>&1 &
  fi
}
guard() {  # BATCH JOBSTOP: end the whole job if the AWS-paid spend (logged) passes JOBSTOP; the key's sweep has its own stop
  local b=$1 stop=$2 s
  [ -n "$DRY" ] && return
  while sleep 30; do
    s=$("$PY" -c "import sys, glob; from pathlib import Path; from battle_city_bench.llm.sweep import _spent
print(round(_spent([Path(p) for p in glob.glob(sys.argv[1] + '/*.jsonl') if '-k2-' not in p]), 3))" "$ROOT/$b")
    echo "$(date -u +%T) $s" >> "$ROOT/$b/spent-aws.txt"
    if awk -v s="$s" -v m="$stop" 'BEGIN{exit !(s > m)}'; then echo "JOB STOP: AWS spend \$$s passed \$$stop"; scancel "$SLURM_JOB_ID"; fi
  done
}
check() {  # BATCH [gate options]: every sweep of the batch, then its game counts
  local b=$1; shift
  local labels; labels=$(cd "$ROOT/$b/sweeps" && ls *.json | sed 's/\.json$//' | tr '\n' ' ')
  for f in "$ROOT/$b"/*.out; do echo "== $(basename "$f")"; grep -E "games played to the end|OVER|STOPPED|exited|Traceback|Error" "$f" | head -5; done
  "$PY" "$G" "$ROOT/$b" --labels $labels "$@" > "$ROOT/$b/gate.txt" 2>&1
  echo "$b: $(tail -n 1 "$ROOT/$b/gate.txt")"; grep FAIL "$ROOT/$b/gate.txt" | head -20
  "$PY" -c "import json, glob, collections, sys
c = collections.Counter()
for p in glob.glob(sys.argv[1] + '/sweeps/*.json'):
    m = json.load(open(p)); c[m['label']] = len(m['games'])
print(sys.argv[2] + ': games by sweep', dict(sorted(c.items())), 'in all', sum(c.values()))" "$ROOT/$b" "$b"
}

samples() {
  start samples "" || exit 1
  [ -z "$DRY" ] && { guard samples 10 & GUARD=$!; }
  duels samples 2 2
  arena samples free-for-all ffa "$FF" $FFA28 5 1 1 1.70 5
  arena samples one-against-two r1 "$RR" $R1_12 6 2 2 0.55 2 --pair-orders alternate
  opus_key2 samples 2 1 1.00 5
  waitall; [ -n "${GUARD:-}" ] && kill $GUARD; GUARD=""
  echo "samples done $(date -u +%FT%TZ)"
  check samples $GSEATS
}
half() {  # 1 or 2
  local h=$1 b=half$1 before; before=$([ "$1" = 1 ] && echo samples || echo half1)
  start $b $before || exit 1
  [ -z "$DRY" ] && { guard $b 140 & GUARD=$!; }
  if [ "$h" = 1 ]; then
    duels $b $DUEL_H1 3
    arena $b free-for-all ffa "$FF" $FFA28 6 11 6 22.00 40
    arena $b one-against-two r1 "$RR" $R1_12 8 8 4 2.20 5 --pair-orders alternate
    opus_key2 $b $OPUS_H1 11 21.30 30
  else
    duels $b $DUEL_H2 3
    arena $b free-for-all ffa "$FF" $FFA28 17 11 6 22.00 40
    arena $b one-against-two r1 "$RR" $R1_12 16 8 4 2.20 5 --pair-orders alternate
    local n=${K2N:-11} k2 bed
    k2=$(IFS=,; echo "${OPUS_H2[*]:0:$n}"); bed=$(IFS=,; echo "${OPUS_H2[*]:$n}")
    [ -n "$k2" ] && opus_key2 $b "$k2" "$n" "$K2EST" "$K2STOP"
    if [ -n "$bed" ]; then
      local m=$((11 - n))
      "$PY" -u -m battle_city_bench.llm.sweep --label "f-$b-bed-opus-am" $OPUS $CLA $AM --stages "$bed" --parallel "$m" \
        --estimate "$(awk -v m=$m 'BEGIN{printf "%.2f", 1.94 * m}')" --hard-max-cost "$(awk -v m=$m 'BEGIN{printf "%.2f", 3.2 * m}')" \
        --out "$ROOT/$b" $DRY > "$ROOT/$b/f-$b-bed-opus-am.out" 2>&1 &
    fi
  fi
  waitall; [ -n "${GUARD:-}" ] && kill $GUARD; GUARD=""
  echo "$b done $(date -u +%FT%TZ)"
  if [ -n "$DRY" ]; then check $b $GSEATS --replay-first 1; else check $b $GSEATS; fi
}

case "$PHASE" in
  dry)
    K2N=8; K2EST=15.50; K2STOP=21.00
    samples; half 1; half 2
    echo "dry: game counts must be samples 26 (22 duels + 1 + 2 + 1), half1 404 and half2 404 (374 duels + 11 + 8 + 11)" ;;
  refuse)
    DRY="--dry-run"; FF=$PL/ffa-dry.json; RR=$PL/rule1-dry.json; GSEATS="--no-cache-check"
    half 1; echo "refuse: the batch should have been refused above" ;;
  samples) read_keys "$D/keys/full-samples.env" ""; samples ;;
  half1) read_keys "$D/keys/full-half1.env" ""; half 1 ;;
  half2) K2N=$2; K2EST=$3; K2STOP=$4; read_keys "$D/keys/full-half2.env" "$([ "$K2N" = 0 ] && echo no-key2)"; half 2 ;;
esac
unset AWS_BEARER_TOKEN_BEDROCK TYPESAFE_API_KEY; BCB_KEY2=""; BCB_WS2=""
echo "finished $(date -u +%FT%TZ)"
