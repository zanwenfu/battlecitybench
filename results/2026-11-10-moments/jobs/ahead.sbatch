#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -J bcb-whatif
#SBATCH -c 16
#SBATCH --mem=12G
#SBATCH -t 30
#SBATCH -o moments-2026-11-11/ahead.log
cd ${BCB_WORK}/moments-2026-11-11
export BATTLE_CITY_SERVER=${BCB_WORK}/moments-2026-11-11/env/dist/server.mjs
date
${BCB_WORK}/repo/.venv/bin/python -I results/2026-11-10-moments/tools/ahead_whatif.py 16 Opus Sol Sonnet Haiku Luna GLM Jev
date
