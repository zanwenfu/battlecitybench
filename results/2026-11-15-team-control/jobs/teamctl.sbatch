#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -c 8
#SBATCH --mem=8G
#SBATCH -t 45
#SBATCH -J bcb-teamctl
#SBATCH -o logs/teamctl-%j.log
# Two script teams whose rule should pay (guard and hunt; focus fire by convention), 35 games each, no model.
# Plan: research_notes/team_control_plan_2026-11-15.md (B). The free 2-map check passed first.
cd ${BCB_WORK}/model-vs-script-2026-11-14
export BATTLE_CITY_SERVER=$PWD/env/dist/server.mjs
PY=${BCB_WORK}/repo/.venv/bin/python
date
for k in guard focus; do
  rm -rf team_runs_$k
  $PY -I results/2026-11-15-team-control/tools/team_control_pairs.py $PWD/python team_runs_$k results/2026-11-15-team-control/outputs/team_pairs_$k.jsonl $k 4
  echo "$k games exit $?"
done
$PY -I results/2026-11-15-team-control/tools/check_pairs.py $PWD/python team_runs_guard team_runs_focus > results/2026-11-15-team-control/outputs/check_all.txt 2>&1
echo "check exit $?"
for k in guard focus; do
  $PY -I results/2026-11-14-group-additions/tools/ff_trace.py results/2026-11-15-team-control/outputs/ff_trace_$k.jsonl 4 team_runs_$k
  echo "trace $k exit $?"
done
date
