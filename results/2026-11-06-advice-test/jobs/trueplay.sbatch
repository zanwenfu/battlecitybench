#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -c 16
#SBATCH --mem=24G
#SBATCH -t 01:30:00
#SBATCH -J bcb-advplay
#SBATCH -o advice/%x-%j.log
D=${BCB_WORK}
cd $D/code25/python
$D/code24/.venv/bin/python $D/advice/true_play.py $D/code25 $D/advice/true-play $D/paper-tables/results/2026-11-06-search-players/logs 15
echo finished $(date -u +%FT%TZ)
