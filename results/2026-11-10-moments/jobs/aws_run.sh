#!/bin/bash
# The stand-in and rule-change jobs (standins.sbatch, rules.sbatch) run on one temporary AWS machine (c7i.4xlarge, 16
# cores) while the Duke cluster was full (11 Nov 2026, the user's yes to about $1-2 of AWS credit). Same commands as the
# two job scripts; workspace ~/w with the repo's folder layout. Free otherwise: no model is called.
set -u
cd ~/w
export BATTLE_CITY_SERVER=$HOME/w/env/dist/server.mjs
PY=python3.12
T=results/2026-11-10-moments/tools
O=results/2026-11-10-moments/outputs
mkdir -p $O turns
date; sha256sum env/dist/server.mjs; node --version; $PY --version
# stand-ins (standins.sbatch)
$PY -I $T/prepare_players.py 16 standins turns turret=baseline-turret idle=baseline-idle hint-careful=baseline-hint-safe hint-literal=baseline-hint hint-home=baseline-guard > standins.log 2>&1 || { echo "stand-in prepare failed"; tail -20 standins.log; }
S=""; for P in turret idle hint-careful hint-literal hint-home; do S="$S $P=standins/$P"; done
$PY -I $T/kill_frames.py 16 $O $S >> standins.log 2>&1
$PY -I $T/death_whatif.py 16 $O $S >> standins.log 2>&1
date; cat standins.log
# rule changes (rules.sbatch)
mkdir -p rules
$PY -I $T/rules_prepare.py 16 rules turns am st st2 > rules/prepare.txt 2>&1 || { echo "rules prepare failed"; tail -20 rules/prepare.txt; exit 1; }
if grep "turn texts differ" rules/prepare.txt | grep -vq " 0 turn texts differ"; then echo "turn text check failed"; exit 1; fi
[ "$(grep -c 'replayed exactly' rules/prepare.txt)" = 21 ] || { echo "expected 21 model-rule sets"; exit 1; }
SPECS=""; for R in am st st2; do for P in Opus Sol Sonnet Haiku Luna GLM Jev; do SPECS="$SPECS $P-$R=rules/$P-$R"; done; done
$PY -I $T/kill_frames.py 16 $O $SPECS > rules.log 2>&1 || { echo "rules kills failed"; tail rules.log; exit 1; }
$PY -I $T/rules_deaths.py 16 $O $SPECS >> rules.log 2>&1 || { echo "rules deaths failed"; tail rules.log; exit 1; }
date; cat rules/prepare.txt rules.log
echo ALL DONE
