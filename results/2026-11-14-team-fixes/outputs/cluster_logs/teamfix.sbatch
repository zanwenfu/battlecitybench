#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -c 4
#SBATCH --mem=6G
#SBATCH -t 25
cd ${BCB_WORK}/model-vs-script-2026-11-14
export BATTLE_CITY_SERVER=${BCB_WORK}/model-vs-script-2026-11-14/env/dist/server.mjs
PY=${BCB_WORK}/repo/.venv/bin/python
date
$PY -I results/2026-11-14-team-fixes/tools/team_pairs.py $PWD/python team_runs_$1 results/2026-11-14-team-fixes/outputs/team_pairs_$1.jsonl $1 4
echo "games exit $?"
$PY -I results/2026-11-14-group-additions/tools/ff_trace.py results/2026-11-14-team-fixes/outputs/ff_trace_$1.jsonl 4 team_runs_$1
echo "trace exit $?"
date
