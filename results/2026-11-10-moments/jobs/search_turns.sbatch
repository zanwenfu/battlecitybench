#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -J bcb-whatif
#SBATCH -c 16
#SBATCH --mem=12G
#SBATCH -t 30
#SBATCH -o moments-2026-11-11/search_turns.log
cd ${BCB_WORK}/moments-2026-11-11
export BATTLE_CITY_SERVER=${BCB_WORK}/moments-2026-11-11/env/dist/server.mjs
date
for L in search-fair search-plans search-ahead search-rules; do
  mkdir -p searchlogs/$L && tar -xJf searchlogs/$L.tar.xz -C searchlogs/$L
  ${BCB_WORK}/repo/.venv/bin/python -I results/2026-11-10-moments/tools/search_turns.py 16 turns $L searchlogs/$L
done
date
