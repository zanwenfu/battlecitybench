#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -J bcb-rules
#SBATCH -c 16
#SBATCH --mem=16G
#SBATCH -t 60
#SBATCH -o moments-2026-11-11/rules.log
# The rule-change games (limited bullets 1.2-ammo2, 245 games; standing still 1.2-still and 1.2-still2, 84 each):
# extract, replay exactly, turn tables from the logged text (checked against a rebuild), then every kill traced and every
# lost life replayed. Free: no model is called. rules_compare.py runs after, on the laptop (seconds).
# On the laptop all three steps took about 2 s a game on one core (3 test games), so about 2 min here on 16.
cd ${BCB_WORK}/moments-2026-11-11
export BATTLE_CITY_SERVER=${BCB_WORK}/moments-2026-11-11/env/dist/server.mjs
PY=${BCB_WORK}/repo/.venv/bin/python
T=results/2026-11-10-moments/tools
O=results/2026-11-10-moments/outputs
date
sha256sum env/dist/server.mjs   # the build the games were played on starts 4596c5aca704455d
mkdir -p rules
$PY -I $T/rules_prepare.py 16 rules turns am st st2 | tee rules/prepare.txt
[ "${PIPESTATUS[0]}" = 0 ] || exit 1
# every rule game must replay exactly (rules_prepare raises otherwise) and every logged turn text match the rebuild
if grep "turn texts differ" rules/prepare.txt | grep -vq " 0 turn texts differ"; then echo "turn text check failed"; exit 1; fi
[ "$(grep -c 'replayed exactly' rules/prepare.txt)" = 21 ] || { echo "expected 21 model-rule sets"; exit 1; }
date
SPECS=""; for R in am st st2; do for P in Opus Sol Sonnet Haiku Luna GLM Jev; do SPECS="$SPECS $P-$R=rules/$P-$R"; done; done
$PY -I $T/kill_frames.py 16 $O $SPECS || exit 1
date
$PY -I $T/rules_deaths.py 16 $O $SPECS || exit 1
date
