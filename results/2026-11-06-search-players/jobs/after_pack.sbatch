#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -c 4
#SBATCH --mem=8G
#SBATCH -t 00:40:00
#SBATCH -J bcb-afterpack
#SBATCH -o search/%x-%j.log
# Free: adds the script games on variations 7 and 8 beside the packed search sets. No key anywhere.
set -eu
D=${BCB_WORK}; R=$D/paper-tables/results/2026-11-06-search-players
for v in 7 8; do
  (cd $D/rtdelay/seed$v/logs && tar -cJf $R/logs/script-v$v.tar.xz *.jsonl)
  cp $D/rtdelay/seed$v/per-game.jsonl $R/per-game/script-v$v.jsonl
done
ls $R/logs | wc -l; du -sh $R; echo finished
