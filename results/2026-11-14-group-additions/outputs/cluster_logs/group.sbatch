#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -c 4
#SBATCH --mem=6G
#SBATCH -t 20
cd ${BCB_WORK}/model-vs-script-2026-11-14
export BATTLE_CITY_SERVER=${BCB_WORK}/model-vs-script-2026-11-14/env/dist/server.mjs
PY=${BCB_WORK}/repo/.venv/bin/python
date
$PY -I results/2026-11-14-group-additions/tools/team_script_games.py $PWD/python team_script_runs results/2026-11-14-group-additions/outputs/team_script_games.jsonl 4
echo "games exit $?"
$PY -I results/2026-11-14-group-additions/tools/ff_trace.py results/2026-11-14-group-additions/outputs/ff_trace.jsonl 4 team_script_runs
echo "trace exit $?"
date
