#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -c 4
#SBATCH --mem=4G
#SBATCH -t 15
cd ${BCB_WORK}/model-vs-script-2026-11-14
export BATTLE_CITY_SERVER=${BCB_WORK}/model-vs-script-2026-11-14/env/dist/server.mjs
PY=${BCB_WORK}/repo/.venv/bin/python
date
$PY -I results/2026-11-14-stronger-script/tools/play_hunt.py $PWD/python hunt_runs/$3 results/2026-11-14-stronger-script/outputs/$3/games_$2.jsonl "$1" $3 4
echo "exit $?"
date
