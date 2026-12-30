#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -J bcb-swap
#SBATCH -c 16
#SBATCH --mem=16G
#SBATCH -t 60
#SBATCH -o moments-2026-11-11/swap.log
# Is the one-answer swap test biased toward the original winner (research_notes/swap_check_plan_2026-11-13.md)? Free.
cd ${BCB_WORK}/moments-2026-11-11
export BATTLE_CITY_SERVER=$PWD/env/dist/server.mjs
unset ANTHROPIC_API_KEY OPENAI_API_KEY AWS_BEARER_TOKEN_BEDROCK TYPESAFE_API_KEY ANTHROPIC_BASE_URL
PY=${BCB_WORK}/repo/.venv/bin/python
date
mkdir -p swap_logs results/2026-11-13-swap-check/outputs && tar -xJf results/2026-11-05-duel-habit/logs/habit.tar.xz -C swap_logs || exit 1
$PY -I results/2026-11-13-swap-check/tools/swap_check.py swap_logs/runs-full results/2026-11-13-swap-check/outputs/swap_check.jsonl 16 \
  full-n10x-mixed full-n10x-control-stand full-n10x-control-drive full-n30x-mixed full-n30x-control-stand full-n30x-control-drive || exit 1
date
