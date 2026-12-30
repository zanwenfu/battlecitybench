#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -c 8
#SBATCH --mem=16G
#SBATCH -t 01:30:00
#SBATCH -J bcb-reading
#SBATCH -o reading/%x-%j.log
# The board-reading test (the final list's third run, the user's yes of 2026-11-08 about 11:07 pm ET; at most $5), code
# in code40 (its COMMIT file names the commit); plan: research_notes/analysis_plan_reading_2026-11-08.md.
#   sbatch reading.sbatch sample   free: the tests, the 100 questions built and checked against the plan, every model
#                                  answered by the stand-in; then paid: the first 5 questions for each model, and stop
#                                  (the answers are read by hand before the rest)
#   sbatch --export=ALL,OPUS_E=..,OPUS_S=..,(SONNET, HAIKU, SOL, LUNA, GLM, JEV)_E/_S=.. reading.sbatch rest
#                                  paid: the other 95 questions for each model, each with its estimate (_E) and stop (_S)
set -u
D=${BCB_WORK}; PY=$D/code24/.venv/bin/python; CODE=$D/code40; W=$D/reading
STEP=$1
KEYS=$D/keys/reading.env
trap 'rm -f "$KEYS"' EXIT
trap 'exit 143' TERM INT
unset ANTHROPIC_API_KEY ANTHROPIC_BASE_URL ANTHROPIC_WORKSPACE_ID OPENAI_API_KEY OPENAI_BASE_URL AWS_BEARER_TOKEN_BEDROCK TYPESAFE_API_KEY META_API_KEY
cd "$CODE/python"; export PYTHONPATH=$PWD
R="$PY -u -m battle_city_bench.llm.reading"
MODELS="Opus Sonnet Haiku Sol Luna GLM Jev"
keys() {  # whole lines: read with IFS='=' drops a key's trailing '='
  while IFS= read -r line; do [ -n "$line" ] && export "$line"; done < "$KEYS"
  rm -f "$KEYS"; echo "key file read and removed"
}
echo "$STEP: code $(cat "$CODE/COMMIT"), server $(sha256sum "$CODE/env/dist/server.mjs" | cut -c1-16), on $(hostname), started $(date -u +%FT%TZ)"
if [ "$STEP" = sample ]; then
  "$PY" -m unittest tests.test_reading 2>&1 | tail -n 1 | grep -q "^OK" || { echo "FREE: the tests failed"; exit 1; }
  echo "free: tests passed"
  mkdir -p "$W/dry" "$W/sample"
  [ -e "$W/items.jsonl" ] && { echo "$W/items.jsonl exists: stop"; exit 2; }
  $R make --out "$W/items.jsonl" --first 50 --drive 50 --seed 1 || exit 1
  md5sum "$W/items.jsonl"
  "$PY" - "$W/items.jsonl" <<'EOF' || { echo "FREE: the questions don't match the plan"; exit 1; }
import collections, json, sys
items = [json.loads(line) for line in open(sys.argv[1], encoding="utf-8")]
kinds = collections.Counter((i["type"], "enemy" if i["truth"].startswith("enemy") else i["truth"]) for i in items)
first = [i for i in items if i["type"] == "first"]
cat = collections.Counter("enemy" if i["truth"].startswith("enemy") else "brick" if i["truth"] == "brick" else "other" for i in first)
ok = (len(items) == 100 and len(first) == 50 and cat == {"enemy": 17, "brick": 17, "other": 16}
      and kinds[("drive", "yes")] == 25 and kinds[("drive", "no")] == 25 and all(i["truth"] in i["options"] for i in items)
      and all("LINES OF FIRE" not in i["user"] and "DRIVING (" not in i["user"] for i in items))
print("questions:", sorted(kinds.items()), "check", "passed" if ok else "FAILED")
sys.exit(0 if ok else 1)
EOF
  for m in $MODELS; do
    $R ask --items "$W/items.jsonl" --model "$m" --out "$W/dry/answers-$m.jsonl" --dry-run > /dev/null || { echo "FREE: $m's stand-in run failed"; exit 1; }
    [ "$(wc -l < "$W/dry/answers-$m.jsonl")" = 100 ] || { echo "FREE: $m's stand-in run did not answer 100"; exit 1; }
  done
  echo "free: every model's stand-in answered 100 $(date -u +%FT%TZ)"
  keys
  s() { $R ask --items "$W/items.jsonl" --model "$1" --out "$W/sample/answers-$1.jsonl" --first-n 5 --parallel 1 \
          --estimate "$2" --hard-max-cost "$3" > "$W/sample/$1.out" 2>&1; }
  s Opus 0.12 0.50 & s Sonnet 0.03 0.15 & s Haiku 0.005 0.03 & s Sol 0.03 0.15 & s Luna 0.005 0.03 &
  s GLM 0.04 0.20 & s Jev 0.002 0.02 &
  wait
  unset AWS_BEARER_TOKEN_BEDROCK TYPESAFE_API_KEY
  for m in $MODELS; do echo "== $m"; grep -E '"asked"|"unusable"|"cost_usd"|"stopped"|over_estimate' "$W/sample/$m.out"; done
  $R score --items "$W/items.jsonl" "$W"/sample/answers-*.jsonl
elif [ "$STEP" = rest ]; then
  mkdir -p "$W/rest" "$W/all"
  keys
  r() { $R ask --items "$W/items.jsonl" --model "$1" --out "$W/rest/answers-$1.jsonl" --skip 5 --parallel 5 \
          --estimate "$2" --hard-max-cost "$3" > "$W/rest/$1.out" 2>&1; }
  r Opus "$OPUS_E" "$OPUS_S" & r Sonnet "$SONNET_E" "$SONNET_S" & r Haiku "$HAIKU_E" "$HAIKU_S" & r Sol "$SOL_E" "$SOL_S" &
  r Luna "$LUNA_E" "$LUNA_S" & r GLM "$GLM_E" "$GLM_S" & r Jev "$JEV_E" "$JEV_S" &
  wait
  unset AWS_BEARER_TOKEN_BEDROCK TYPESAFE_API_KEY
  for m in $MODELS; do
    echo "== $m"; grep -E '"asked"|"unusable"|"cost_usd"|"stopped"|over_estimate' "$W/rest/$m.out"
    cat "$W/sample/answers-$m.jsonl" "$W/rest/answers-$m.jsonl" > "$W/all/answers-$m.jsonl"
  done
  $R score --items "$W/items.jsonl" "$W"/all/answers-*.jsonl
else
  echo "first argument: sample or rest"; exit 2
fi
echo "finished $(date -u +%FT%TZ)"
