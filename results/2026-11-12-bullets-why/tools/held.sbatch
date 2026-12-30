#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -J bcb-held
#SBATCH -c 16
#SBATCH --mem=16G
#SBATCH -t 60
#SBATCH -o moments-2026-11-11/held.log
# Shown shots not taken, replayed with the shot taken (research_notes/held_shots_plan_2026-11-12.md). Free: no model.
# Step 1 writes the limited-bullets games out again and replays each exactly (rules_prepare.py raises otherwise).
cd ${BCB_WORK}/moments-2026-11-11
export BATTLE_CITY_SERVER=${BCB_WORK}/moments-2026-11-11/env/dist/server.mjs
PY=${BCB_WORK}/repo/.venv/bin/python
date
mkdir -p held_rules held_turns
$PY -I results/2026-11-10-moments/tools/rules_prepare.py 16 held_rules held_turns am | tee held_rules/prepare.txt
[ "${PIPESTATUS[0]}" = 0 ] || exit 1
date
O=results/2026-11-12-bullets-why/outputs
SPECS=""; for P in Opus Sol Sonnet Haiku Luna GLM; do SPECS="$SPECS $P-am=held_rules/$P-am $P"; done
$PY -I results/2026-11-12-bullets-why/tools/held_whatif.py 16 $O $SPECS || exit 1
date
