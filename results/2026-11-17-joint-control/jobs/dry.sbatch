#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -c 2
#SBATCH --mem 4G
#SBATCH -t 20
#SBATCH -J bcb-jointdry
#SBATCH -o logs/joint-dry-%j.log
# The free dry run of one Haiku controlling both tanks: maps 1-2, variation 6, through the batch tool, with the stand-in
# (no model, no token).
cd ${BCB_WORK}/joint-2026-11-17/python
PY=${BCB_WORK}/repo/.venv/bin/python
$PY -m battle_city_bench.llm.sweep --label joint-dry --provider claude-cli --model claude-haiku-5-5 --effort medium \
    --prompt-version 1.2-joint --stages 1-2 --seeds 6 --decision-ticks 30 --max-seconds 180 --dry-run \
    --out ../runs/joint-dry --parallel 2 2>&1 | tail -14
