#!/bin/bash
# Run on the laptop once both cluster passes (jobs 13475874 and 13476330) have finished. Free: no model, no key.
# Fetches the two passes, their broken-on-purpose checks and job logs (a few MB), then compares all three passes and
# checks the bullets script games against their per-game summaries.
set -euo pipefail
R=${BCB_REPO}/results/2026-11-08-replay-newer
W=${BCB_WORK}/replay-newer
ssh -i ~/.ssh/cluster_key -o IdentitiesOnly=yes -o BatchMode=yes -o ConnectTimeout=20 user@cluster.example.org \
  "squeue -u user -n bcb-replay-newer -h | wc -l; ls $W/pass1.jsonl $W/pass2.jsonl; tail -n 1 $W/bcb-replay-newer-*.log" < /dev/null
ssh -i ~/.ssh/cluster_key -o IdentitiesOnly=yes -o BatchMode=yes -o ConnectTimeout=20 user@cluster.example.org \
  "cd $W && tar cf - pass1.jsonl pass2.jsonl break-pass1.md break-pass2.md bcb-replay-newer-*.log" < /dev/null | tar xf - -C "$R/outputs/"
python3 "$R/tools/compare_runs.py" "$R/manifest.json" "$R/outputs/compare.md" \
  cluster1="$R/outputs/pass1.jsonl" cluster2="$R/outputs/pass2.jsonl" laptop="$R/outputs/laptop.jsonl"
python3 "$R/tools/crosscheck.py" "$R/outputs/pass1.jsonl" "$R/../2026-11-08-limited-bullets" "$R/outputs/crosscheck.md"
xz -9 -f "$R/outputs/pass1.jsonl" "$R/outputs/pass2.jsonl"
