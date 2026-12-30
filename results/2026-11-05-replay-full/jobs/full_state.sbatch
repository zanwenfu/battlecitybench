#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -c 16
#SBATCH --mem=32G
#SBATCH -t 04:00:00
#SBATCH -J bcb-fullstate
#SBATCH -o replayfull/%x-%j.log
# Free: replays every archived game and hashes the whole state. No model and no key. Run: sbatch full_state.sbatch TAG
D=${BCB_WORK}; TAG=$1; W=$D/replayfull; TMP=$W/tmp-$TAG; rm -rf "$TMP"; mkdir -p "$TMP"
cd "$D/code24/python"; echo "$TAG on $(hostname), started $(date -u +%FT%TZ)"
"$D/code24/.venv/bin/python" "$W/full_state.py" "$D/paper-tables/results" "$TMP" "$W/$TAG.jsonl" 16
rm -rf "$TMP"; echo "finished $(date -u +%FT%TZ)"
