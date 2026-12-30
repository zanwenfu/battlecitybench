#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -c 4
#SBATCH --mem=8G
#SBATCH -t 01:00:00
#SBATCH -J bcb-ammo-paid
#SBATCH -o ammo/%x-%j.log
# Paid: the limited-bullets rule (prompt 1.2-ammo, 30 bullets), granted by the user on 2026-11-08 at 2:47 am ET ("yes" to one game each
# for Haiku and Luna on map 1, variation 6, about $0.20, emergency stop $0.50). Haiku bills the Anthropic key, Luna the AWS credits.
# The job reads its key file and deletes it at once. Run: sbatch ammo-paid.sbatch TAG MAPS
D=${BCB_WORK}; CODE=$D/code33; PY=$D/code24/.venv/bin/python
TAG=$1; MAPS=$2
KEYS=$D/keys/ammo-$TAG.env
trap 'rm -f "$KEYS"' EXIT
trap 'exit 143' TERM INT
set -u
cd "$CODE/python"; export PYTHONPATH=$PWD
unset ANTHROPIC_API_KEY ANTHROPIC_BASE_URL ANTHROPIC_WORKSPACE_ID OPENAI_API_KEY OPENAI_BASE_URL AWS_BEARER_TOKEN_BEDROCK TYPESAFE_API_KEY
OUT=$D/ammo/paid
mkdir -p "$OUT"
for L in "ammo30-haiku-$TAG" "ammo30-luna-$TAG"; do
  if [ -e "$OUT/sweeps/$L.json" ]; then echo "$L has been played: pick another tag"; exit 2; fi
done
while IFS='=' read -r k v; do [ -n "$k" ] && export "$k=$v"; done < "$KEYS"
rm -f "$KEYS"; echo "key file read and removed"
"$PY" -c "import battle_city_bench, anthropic, openai; print(battle_city_bench.__file__, anthropic.__version__, openai.__version__)"
echo "$TAG: code $(git -C "$CODE" log --oneline -1 | cut -c1-7), server $(sha256sum "$CODE/env/dist/server.mjs" | cut -c1-16), on $(hostname), started $(date -u +%FT%TZ)"
COMMON="--stages $MAPS --seeds 6 --mode turn --decision-ticks 30 --max-seconds 180 --prompt-version 1.2-ammo --ammo 30 --parallel 1 --out $OUT"
"$PY" -u -m battle_city_bench.llm.sweep --label "ammo30-haiku-$TAG" --provider anthropic --model claude-haiku-5-5 --effort medium \
  --estimate 0.08 --hard-max-cost 0.20 $COMMON > "$OUT/ammo30-haiku-$TAG.out" 2>&1 &
"$PY" -u -m battle_city_bench.llm.sweep --label "ammo30-luna-$TAG" --provider openai --model global.openai.gpt-6-luna --effort medium \
  --base-url https://bedrock-runtime.us-east-1.amazonaws.com/openai/v1 --api-key-env AWS_BEARER_TOKEN_BEDROCK --max-output-tokens 4096 --cache-rules \
  --estimate 0.12 --hard-max-cost 0.30 $COMMON > "$OUT/ammo30-luna-$TAG.out" 2>&1 &
wait
unset ANTHROPIC_API_KEY ANTHROPIC_WORKSPACE_ID AWS_BEARER_TOKEN_BEDROCK
tail -n 14 "$OUT/ammo30-haiku-$TAG.out" "$OUT/ammo30-luna-$TAG.out"
"$PY" -m battle_city_bench.llm.replay "$OUT"/*_ammo30-*-"$TAG"_*.jsonl | sed 's/.*paid\///' | cut -c1-200
echo "finished $(date -u +%FT%TZ)"
