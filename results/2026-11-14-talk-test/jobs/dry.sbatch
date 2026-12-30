#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -c 4
#SBATCH --mem 8G
#SBATCH -t 15
#SBATCH -J bcb-talkdry
#SBATCH -o logs/dry-%j.log
# The free dry run of the talk test: both arms on maps 1-2 through the sweep, with stand-ins (no model, no token).
cd ${BCB_WORK}/talk-2026-11-14/python
PY=${BCB_WORK}/repo/.venv/bin/python
for v in 1.2 1.2-talk; do
  $PY -m battle_city_bench.llm.sweep --label talkdry-$v --provider claude-cli --model claude-haiku-5-5 --effort medium \
      --team same --prompt-version $v --stages 1-2 --seeds 6 --dry-run --out ../runs/dry --parallel 2 2>&1 | tail -12
done
