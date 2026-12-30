#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -J bcb-unseen
#SBATCH -c 16
#SBATCH --mem=12G
#SBATCH -t 40
#SBATCH -o moments-2026-11-11/unseen.log
cd ${BCB_WORK}/moments-2026-11-11
export BATTLE_CITY_SERVER=${BCB_WORK}/moments-2026-11-11/env/dist/server.mjs
date
${BCB_WORK}/repo/.venv/bin/python -I results/2026-11-12-duels-unseen/tools/unseen_run.py new ${BCB_WORK}/moments-2026-11-11/unseen_logs ${BCB_WORK}/moments-2026-11-11/results/2026-11-12-duels-unseen/outputs 16
echo "exit $?"
date
