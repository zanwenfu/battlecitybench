#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -J bcb-whatif
#SBATCH -c 16
#SBATCH --mem=12G
#SBATCH -t 60
#SBATCH -o moments-2026-11-11/death.log
cd ${BCB_WORK}/moments-2026-11-11
export BATTLE_CITY_SERVER=${BCB_WORK}/moments-2026-11-11/env/dist/server.mjs
date
${BCB_WORK}/repo/.venv/bin/python -I results/2026-11-10-moments/tools/death_whatif.py 16 results/2026-11-10-moments/outputs Opus Sol Sonnet Haiku Luna GLM Jev search-fair=searchlogs/search-fair search-plans=searchlogs/search-plans search-rules=searchlogs/search-rules search-ahead=searchlogs/search-ahead
date
