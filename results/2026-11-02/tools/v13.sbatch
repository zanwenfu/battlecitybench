#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -c 32
#SBATCH --mem=64G
#SBATCH -t 01:30:00
#SBATCH -J bcb-v13
#SBATCH -o v13.log
# Prompt v1.3, Haiku 5.5 medium, on the 125 games Haiku played with v1.2. Stage 1: the 24 sample games all at once
# (also warms the cache). The gate stops here if v1.3 is worse than v1.2 on them. Stage 2: the other 101 all at once
# (measured: about 1,600 requests/min, 3M uncached input and 0.9M output tokens/min, under 13,000 / 10M / 2M).
# The API key file is deleted when this job ends, however it ends.
D=${BCB_WORK}
CODE=$D/code13
trap 'rm -f "$CODE/.env"; echo "key file removed"' EXIT
trap 'exit 143' TERM INT
set -u
cd "$CODE/python"
unset ANTHROPIC_API_KEY ANTHROPIC_BASE_URL OPENAI_API_KEY OPENAI_BASE_URL AWS_BEARER_TOKEN_BEDROCK
PY="$CODE/.venv/bin/python"
OUT="$D/repo/runs"
S="$PY -u -m battle_city_bench.llm.sweep --prompt-version 1.3 --out $OUT"
echo "code $(git -C "$CODE" log --oneline -1 | cut -c1-7) on $(hostname), started $(date -u +%FT%TZ)"
$S --label v1.3-small-a --stages 1-4 --seeds 6-8 --parallel 12 --max-cost 1.30 > "$OUT/v1.3-small-a.txt" 2>&1 &
A=$!
$S --label v1.3-small-b --stages 5,8,10,12,13,16,17,22,24,28,31,34 --seeds 6 --parallel 12 --max-cost 1.30 > "$OUT/v1.3-small-b.txt" 2>&1 &
B=$!
wait $A; echo "small-a exit $?"
wait $B; echo "small-b exit $?"
"$PY" "$D/gate_v13.py" || { echo "STOPPED after the 24 sample games $(date -u +%FT%TZ)"; exit 3; }
echo "starting the other 101 games $(date -u +%FT%TZ)"
$S --label v1.3-rest-a --stages 1-4 --seeds 9-13 --parallel 20 --max-cost 2.40 > "$OUT/v1.3-rest-a.txt" 2>&1 &
A=$!
$S --label v1.3-rest-b --stages 5-35 --seeds 7-8 --parallel 62 --max-cost 5.40 > "$OUT/v1.3-rest-b.txt" 2>&1 &
B=$!
$S --label v1.3-rest-c --stages 6,7,9,11,14,15,18,19,20,21,23,25,26,27,29,30,32,33,35 --seeds 6 --parallel 19 --max-cost 1.60 \
    > "$OUT/v1.3-rest-c.txt" 2>&1 &
C=$!
wait $A; echo "rest-a exit $?"
wait $B; echo "rest-b exit $?"
wait $C; echo "rest-c exit $?"
echo "finished $(date -u +%FT%TZ)"
