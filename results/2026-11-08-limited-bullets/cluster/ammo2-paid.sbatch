#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -c 4
#SBATCH --mem=8G
#SBATCH -t 01:30:00
#SBATCH -J bcb-ammo2-paid
#SBATCH -o ammo/%x-%j.log
# Paid: the limited-bullets rule, version 2 (prompt 1.2-ammo2: 30 bullets, each answer fires at most one), Haiku (Anthropic
# key) and Luna (AWS credits), variation 6, commit ce656c3 (code35).
# Granted by the user on 2026-11-08 at 3:26 pm ET: "yes" to maps 1, 10, 12, 13 for both (8 games, about $0.50, emergency
# stop $1.40 in all: Haiku $0.80, Luna $0.60).
# The job reads its key file and deletes it at once.
# Run: sbatch ammo2-paid.sbatch TAG MAPS CODE_DIR HAIKU_ESTIMATE HAIKU_STOP LUNA_ESTIMATE LUNA_STOP PARALLEL
D=${BCB_WORK}; PY=$D/code24/.venv/bin/python
TAG=$1; MAPS=$2; CODE=$D/$3; HE=$4; HS=$5; LE=$6; LS=$7; PAR=$8
KEYS=$D/keys/ammo2-$TAG.env
trap 'rm -f "$KEYS"' EXIT
trap 'exit 143' TERM INT
set -u
cd "$CODE/python"; export PYTHONPATH=$PWD
unset ANTHROPIC_API_KEY ANTHROPIC_BASE_URL ANTHROPIC_WORKSPACE_ID OPENAI_API_KEY OPENAI_BASE_URL AWS_BEARER_TOKEN_BEDROCK TYPESAFE_API_KEY META_API_KEY
OUT=$D/ammo/paid2
mkdir -p "$OUT"
for L in "ammo30once-haiku-$TAG" "ammo30once-luna-$TAG"; do
  if [ -e "$OUT/sweeps/$L.json" ]; then echo "$L has been played: pick another tag"; exit 2; fi
done
while IFS='=' read -r k v; do [ -n "$k" ] && export "$k=$v"; done < "$KEYS"
rm -f "$KEYS"; echo "key file read and removed"
"$PY" -c "import battle_city_bench, anthropic, openai; print(battle_city_bench.__file__, anthropic.__version__, openai.__version__)"
echo "$TAG: maps $MAPS, code $(git -C "$CODE" log --oneline -1 | cut -c1-7), server $(sha256sum "$CODE/env/dist/server.mjs" | cut -c1-16), on $(hostname), started $(date -u +%FT%TZ)"
COMMON="--stages $MAPS --seeds 6 --mode turn --decision-ticks 30 --max-seconds 180 --prompt-version 1.2-ammo2 --ammo 30 --parallel $PAR --out $OUT"
"$PY" -u -m battle_city_bench.llm.sweep --label "ammo30once-haiku-$TAG" --provider anthropic --model claude-haiku-5-5 --effort medium \
  --estimate "$HE" --hard-max-cost "$HS" $COMMON > "$OUT/ammo30once-haiku-$TAG.out" 2>&1 &
"$PY" -u -m battle_city_bench.llm.sweep --label "ammo30once-luna-$TAG" --provider openai --model global.openai.gpt-6-luna --effort medium \
  --base-url https://bedrock-runtime.us-east-1.amazonaws.com/openai/v1 --api-key-env AWS_BEARER_TOKEN_BEDROCK --max-output-tokens 4096 --cache-rules \
  --estimate "$LE" --hard-max-cost "$LS" $COMMON > "$OUT/ammo30once-luna-$TAG.out" 2>&1 &
wait
unset ANTHROPIC_API_KEY ANTHROPIC_WORKSPACE_ID AWS_BEARER_TOKEN_BEDROCK
tail -n 20 "$OUT/ammo30once-haiku-$TAG.out" "$OUT/ammo30once-luna-$TAG.out"
"$PY" -m battle_city_bench.llm.replay "$OUT"/*_ammo30once-*-"$TAG"_*.jsonl | sed 's/.*paid2\///' | cut -c1-200
echo "finished $(date -u +%FT%TZ)"
