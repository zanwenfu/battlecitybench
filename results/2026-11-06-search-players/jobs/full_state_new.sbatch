#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -c 16
#SBATCH --mem=32G
#SBATCH -t 02:00:00
#SBATCH -J bcb-fullstate
#SBATCH -o replayfull/%x-%j.log
# Free: the whole-state replay of the search games only. No model and no key. Run: sbatch full_state_new.sbatch TAG
D=${BCB_WORK}; TAG=$1; W=$D/replayfull; TMP=$W/tmp-$TAG; rm -rf "$TMP"; mkdir -p "$TMP"
R=$W/search-only; mkdir -p "$R"; ln -sfn "$D/paper-tables/results/2026-11-06-search-players" "$R/2026-11-06-search-players"
cd "$D/code24/python"; echo "$TAG on $(hostname), started $(date -u +%FT%TZ)"
"$D/code24/.venv/bin/python" "$W/full_state.py" "$R" "$TMP" "$W/$TAG.jsonl" 16
rm -rf "$TMP"; echo "finished $(date -u +%FT%TZ)"
