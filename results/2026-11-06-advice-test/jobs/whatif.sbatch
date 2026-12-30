#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -c 16
#SBATCH --mem=24G
#SBATCH -t 02:00:00
#SBATCH -J bcb-advwhatif
#SBATCH -o advice/%x-%j.log
D=${BCB_WORK}
cd $D/code25/python
$D/code24/.venv/bin/python $D/advice/what_if.py $D/code25 $D/advice/what-if 15
echo finished $(date -u +%FT%TZ)
