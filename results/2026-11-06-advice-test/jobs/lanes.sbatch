#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -c 16
#SBATCH --mem=16G
#SBATCH -t 00:40:00
#SBATCH -J bcb-advlanes
#SBATCH -o advice/%x-%j.log
D=${BCB_WORK}
cd $D/code25/python
$D/code24/.venv/bin/python $D/advice/lanes.py $D/code25 $D/advice/lanes 15
echo finished $(date -u +%FT%TZ)
