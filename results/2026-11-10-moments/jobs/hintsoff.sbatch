#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -J bcb-whatif
#SBATCH -c 16
#SBATCH --mem=16G
#SBATCH -t 120
#SBATCH -o moments-2026-11-11/hintsoff.log
cd ${BCB_WORK}/moments-2026-11-11
export BATTLE_CITY_SERVER=${BCB_WORK}/moments-2026-11-11/env/dist/server.mjs
PY=${BCB_WORK}/repo/.venv/bin/python
T=results/2026-11-10-moments/tools
date
$PY -I $T/hintsoff.py 16 hintsoff turns || exit 1
date
NH=""; for P in Opus Sol Sonnet Haiku Luna GLM Jev; do NH="$NH $P-nh=hintsoff/$P-nh"; done
$PY -I $T/kill_frames.py 16 results/2026-11-10-moments/outputs $NH
date
$PY -I $T/death_whatif.py 16 results/2026-11-10-moments/outputs $NH
date
