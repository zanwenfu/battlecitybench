#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -c 16
#SBATCH --mem=16G
#SBATCH -t 00:20:00
#SBATCH -J bcb-advcomp
#SBATCH -o advice/%x-%j.log
D=${BCB_WORK}
cd $D/code25
$D/code24/.venv/bin/python results/2026-11-06-advice-test/tools/compare_advice.py $D/code25 $1 $2 2>&1 | cut -c1-300
echo finished $(date -u +%FT%TZ)
