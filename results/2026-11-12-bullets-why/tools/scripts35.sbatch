#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -J bcb-scripts35
#SBATCH -c 16
#SBATCH --mem=12G
#SBATCH -t 40
#SBATCH -o moments-2026-11-11/scripts35.log
cd ${BCB_WORK}/moments-2026-11-11
export BATTLE_CITY_SERVER=${BCB_WORK}/moments-2026-11-11/env/dist/server.mjs
date
mkdir -p ${BCB_WORK}/moments-2026-11-11/scripts35_runs ${BCB_WORK}/moments-2026-11-11/results/2026-11-12-bullets-why/outputs
for P in thrifty hint-safe turret; do for A in 30-once none; do
  ${BCB_WORK}/repo/.venv/bin/python -I results/2026-11-08-limited-bullets/tools/play_ammo.py ${BCB_WORK}/moments-2026-11-11/python ${BCB_WORK}/moments-2026-11-11/scripts35_runs ${BCB_WORK}/moments-2026-11-11/results/2026-11-12-bullets-why/outputs/scripts35_${P}_${A}.jsonl $P $A 6-6 16 1-35
  echo "$P $A exit $?"
done; done
date
