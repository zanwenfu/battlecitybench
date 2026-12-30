#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -c 4
#SBATCH --mem=8G
#SBATCH -t 01:00:00
#SBATCH -J bcb-ammo-dry
#SBATCH -o ammo/%x-%j.log
# Free: the full Python suite on commit 701d75a (code33), then the exact sweep a paid limited-bullets batch would run, with
# the stand-in that never moves (no model, no key), on the 12 core maps x variation 6 at 30 bullets, and its replay check.
set -u
D=${BCB_WORK}; CODE=$D/code33; P=$D/code24/.venv/bin/python; W=$D/ammo
unset ANTHROPIC_API_KEY OPENAI_API_KEY AWS_BEARER_TOKEN_BEDROCK TYPESAFE_API_KEY ANTHROPIC_BASE_URL
cd "$CODE/python"; export PYTHONPATH=$PWD
echo "code $(git -C "$CODE" log --oneline -1 | cut -c1-7), on $(hostname), started $(date -u +%FT%TZ)"
"$P" -m unittest discover -s tests 2>&1 | tail -n 4
mkdir -p $W/dry
"$P" -m battle_city_bench.llm.sweep --label ammo30-dry --stages 1,10,12,13,15,17,20,25,28,29,30,34 --seeds 6 \
  --prompt-version 1.2-ammo --ammo 30 --dry-run --parallel 4 --out $W/dry 2>&1 | tail -n 25
ls $W/dry/*.jsonl | wc -l
"$P" -m battle_city_bench.llm.replay $W/dry/*.jsonl > $W/dry-replay.txt; echo "replay exit code $?"; echo "exact: $(grep -c 'reproduced exactly' $W/dry-replay.txt)"
"$P" -m battle_city_bench.llm.run --print-prompt --prompt-version 1.2-ammo --ammo 30 > $W/print-prompt.txt 2>&1; echo "print-prompt exit code $?"
echo "finished $(date -u +%FT%TZ)"
