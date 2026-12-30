#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -J bcb-rtstale
#SBATCH -c 16
#SBATCH --mem=24G
#SBATCH -t 60
#SBATCH -o moments-2026-11-11/rtstale.log
cd ${BCB_WORK}/moments-2026-11-11
export BATTLE_CITY_SERVER=$PWD/env/dist/server.mjs
PY=${BCB_WORK}/repo/.venv/bin/python
date
mkdir -p results/2026-11-13-rt-stale/outputs
$PY -I results/2026-11-13-rt-stale/tools/rt_stale.py 16 results/2026-11-13-rt-stale/outputs/rt_shots.jsonl rt35-opus rt35-sol rt35-sonnet rt35-haiku rt35-luna rt35-glm5 rt35-jev || exit 1
date
