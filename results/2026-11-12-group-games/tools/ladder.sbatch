#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -J bcb-ladder
#SBATCH -c 16
#SBATCH --mem=12G
#SBATCH -t 30
#SBATCH -o moments-2026-11-11/ladder.log
cd ${BCB_WORK}/moments-2026-11-11
export BATTLE_CITY_SERVER=${BCB_WORK}/moments-2026-11-11/env/dist/server.mjs
date
${BCB_WORK}/repo/.venv/bin/python -I results/2026-11-12-group-games/tools/ladder_play.py results/2026-11-12-group-games/outputs/ladder_check.jsonl 16 check
echo "check exit $?"
${BCB_WORK}/repo/.venv/bin/python -I results/2026-11-12-group-games/tools/ladder_play.py results/2026-11-12-group-games/outputs/ladder.jsonl 16
echo "exit $?"
date
