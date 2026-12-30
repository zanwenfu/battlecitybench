#!/bin/zsh
# usage: run_arm.sh ARM  (e.g. none_r8); 105 games in 3 batches of 35 (one per variation), 10 s pause between
D=<temporary folder>
R=${BCB_REPO}/results/2026-12-08-partial-view-practice/runs
arm=$1
for v in 1 2 3; do
  echo "$(TZ=America/New_York date '+%H:%M:%S') batch $arm v$v; $(uptime | sed 's/.*load/load/')"
  logs=()
  for m in $(seq 1 35); do logs+=("$R/pv-${arm}_stage${m}_seed${v}.jsonl"); done
  nice -n 10 python3 -I -B $D/extract.py $D/diag_server.mjs $D/out/$arm "${logs[@]}" > $D/out/log_${arm}_v$v.txt 2>&1 || echo "FAILED $arm v$v"
  grep -c "" $D/out/log_${arm}_v$v.txt; grep PROBLEM $D/out/log_${arm}_v$v.txt | head -3
  sleep 10
done
