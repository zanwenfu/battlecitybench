#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -c 4
#SBATCH --mem=4G
#SBATCH -t 15
cd ${BCB_WORK}/model-vs-script-2026-11-14
export BATTLE_CITY_SERVER=${BCB_WORK}/model-vs-script-2026-11-14/env/dist/server.mjs
PY=${BCB_WORK}/repo/.venv/bin/python
date
$PY -I results/2026-11-14-model-vs-script/tools/branch_run.py 4 results/2026-11-14-model-vs-script/outputs $1 --maps $2
echo "exit $?"
date
