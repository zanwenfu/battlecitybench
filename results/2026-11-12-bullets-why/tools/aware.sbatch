#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -J bcb-aware
#SBATCH -c 16
#SBATCH --mem=12G
#SBATCH -t 40
# The rule-aware scripts (research_notes/aware_script_plan_2026-11-12.md). Free: no model.
#   sbatch -o aware_practice.log aware.sbatch practice 1-3       sbatch -o aware_test.log aware.sbatch test 6-6
cd ${BCB_WORK}/moments-2026-11-11
W=$PWD
export BATTLE_CITY_SERVER=$W/env/dist/server.mjs
PY=${BCB_WORK}/repo/.venv/bin/python
TAG=$1; SEEDS=$2
date
mkdir -p $W/aware_runs $W/results/2026-11-12-bullets-why/outputs
for P in thrifty aware aware-last; do
  $PY -I results/2026-11-12-bullets-why/tools/play_aware.py $W/python $W/aware_runs $W/results/2026-11-12-bullets-why/outputs/aware_${TAG}_${P}.jsonl $P 30-once $SEEDS 16 1-35
  echo "$P exit $?"
done
date
