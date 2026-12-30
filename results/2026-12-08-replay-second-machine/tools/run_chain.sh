#!/bin/bash
# Rebuild the A2 game list from scratch, every step in order, at low priority, one process at a time. Read-only on the
# repo (it reads the pinned commit through git archive, git show and git log) and on runs/; it writes only in WORK.
# Usage: run_chain.sh REPO COMMIT WORK DUKE_DIR RUNS_DIR BY_PATH
#   COMMIT    b992566ac56dff8ac8d3f732d656eb6afb7b6544 for the list of plan section 3
#   DUKE_DIR  holds keep-list.txt.gz and manifest-all.tsv.gz from the Duke archive (SHA-256 pinned in duke_scan.py)
#   BY_PATH   Amendment 4: run 1b's Duke copy check, outputs/run1b/out/job/duke_copies.tsv (SHA-256 pinned in
#             duke_only.py); its 70 UNMATCHED Duke logs join the list by their path. "none" rebuilds the list of 8 Dec.
set -euo pipefail
REPO=$1; COMMIT=$2; WORK=$3; DUKE=$4; RUNS=$5; BY_PATH=$6
T=$(cd "$(dirname "$0")" && pwd)
mkdir -p "$WORK"
step() { echo "== $1 ($(date -u +%H:%M:%SZ))"; shift; nice -n 10 python3 -I "$@"; }
step scan       "$T/scan.py" "$REPO" "$COMMIT" "$WORK/scan.jsonl"
step added      "$T/added.py" "$REPO" "$COMMIT" "$WORK/added.tsv"
step cover      "$T/cover.py" "$REPO" "$COMMIT" "$WORK"
step duke_scan  "$T/duke_scan.py" "$WORK" "$DUKE"
step duke_only  "$T/duke_only.py" "$WORK" "$BY_PATH"
step laptop     "$T/laptop_scan.py" "$WORK" "$RUNS"
step build_list "$T/build_list.py" "$WORK"
echo "== done ($(date -u +%H:%M:%SZ))"
