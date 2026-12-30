#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -c 4
#SBATCH --mem 8G
#SBATCH -t 15
#SBATCH -J bcb-repdry
#SBATCH -o logs/rep-dry-%j.log
# The free dry run of the talk replication: the talk arm on maps 1-2, variations 7-8, through the sweep, with stand-ins
# (no model, no token).
cd ${BCB_WORK}/talk-2026-11-14/python
PY=${BCB_WORK}/repo/.venv/bin/python
$PY -m battle_city_bench.llm.sweep --label talkrepdry --provider claude-cli --model claude-haiku-5-5 --effort medium \
    --team same --prompt-version 1.2-talk --stages 1-2 --seeds 7-8 --dry-run --out ../runs/rep-dry --parallel 4 2>&1 | tail -14
