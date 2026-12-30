#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -c 4
#SBATCH --mem=8G
#SBATCH -t 00:30:00
#SBATCH -J bcb-pack
#SBATCH -o search/%x-%j.log
# Free: packs finished search games the way every archived set is packed. No key anywhere.
# Run: sbatch pack.sbatch OUT_DIR LABEL:NAME...
set -eu
D=${BCB_WORK}; W=$D/search; OUT=$1; shift
"$D/code24/.venv/bin/python" "$W/package.py" "$W" "$OUT" b52a08c4cdf089e13b689e0e221a7b535093f513 "$@"
du -sh "$OUT"/*; echo finished
