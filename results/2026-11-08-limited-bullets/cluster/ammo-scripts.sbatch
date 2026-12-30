#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -c 16
#SBATCH --mem=16G
#SBATCH -t 03:00:00
#SBATCH -J bcb-ammo
#SBATCH -o ammo/%x-%j.log
# Free: the limited-bullets rule on scripts alone (no model, no key), commit 701d75a (code33). Three scripts x the normal
# game and four bullet counts x every map x practice variations 1-3, then every game's replay check.
set -u
D=${BCB_WORK}; CODE=$D/code33; P=$D/code24/.venv/bin/python; W=$D/ammo
unset ANTHROPIC_API_KEY OPENAI_API_KEY AWS_BEARER_TOKEN_BEDROCK TYPESAFE_API_KEY
cd "$CODE/python"; export PYTHONPATH=$PWD
echo "code $(git -C "$CODE" log --oneline -1 | cut -c1-7), server $(sha256sum "$CODE/env/dist/server.mjs" | cut -c1-16), on $(hostname), started $(date -u +%FT%TZ)"
TOOL=$CODE/results/2026-11-08-limited-bullets/tools/play_ammo.py
for ammo in none 20 30 45 60; do
  for policy in turret hint-safe thrifty; do
    "$P" "$TOOL" "$CODE/python" "$W/runs" "$W/per-game/$policy-$ammo.jsonl" "$policy" "$ammo" 1-3 16 1-35 2>&1 | tail -n 1
  done
done
echo "played $(date -u +%FT%TZ)"
ls $W/runs/*.jsonl | wc -l
"$P" -m battle_city_bench.llm.replay $W/runs/*.jsonl > $W/replay.txt; echo "replay exit code $?"; echo "exact: $(grep -c 'reproduced exactly' $W/replay.txt)"; echo "not exact: $(grep -vc 'reproduced exactly' $W/replay.txt)"
echo "finished $(date -u +%FT%TZ)"
