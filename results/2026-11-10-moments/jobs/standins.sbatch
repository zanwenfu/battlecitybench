#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -J bcb-whatif
#SBATCH -c 16
#SBATCH --mem=16G
#SBATCH -t 90
#SBATCH -o moments-2026-11-11/standins.log
cd ${BCB_WORK}/moments-2026-11-11
export BATTLE_CITY_SERVER=${BCB_WORK}/moments-2026-11-11/env/dist/server.mjs
PY=${BCB_WORK}/repo/.venv/bin/python
T=results/2026-11-10-moments/tools
date
$PY -I $T/prepare_players.py 16 standins turns turret=baseline-turret idle=baseline-idle hint-careful=baseline-hint-safe hint-literal=baseline-hint hint-home=baseline-guard || exit 1
date
S=""; for P in turret idle hint-careful hint-literal hint-home; do S="$S $P=standins/$P"; done
$PY -I $T/kill_frames.py 16 results/2026-11-10-moments/outputs $S
date
$PY -I $T/death_whatif.py 16 results/2026-11-10-moments/outputs $S
date
