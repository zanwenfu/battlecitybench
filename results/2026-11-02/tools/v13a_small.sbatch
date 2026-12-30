#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -c 16
#SBATCH --mem=24G
#SBATCH -t 01:00:00
#SBATCH -J bcb-v13a-small
#SBATCH -o v13a-small.log
# Prompt v1.3a (the own-tank look-ahead in turn mode) against v1.2, small sample, Haiku 5.5 medium, all 24 games at once:
# maps 1-4 x variations 6-8, and maps 5,8,10,12,13,16,17,22,24,28,31,34 x variation 6 (v1.2 played all of these).
# The API key file is deleted when this job ends, however it ends.
D=${BCB_WORK}
CODE=$D/code
trap 'rm -f "$CODE/.env"; echo "key file removed"' EXIT
trap 'exit 143' TERM INT
set -u
cd "$CODE/python"
unset ANTHROPIC_API_KEY ANTHROPIC_BASE_URL OPENAI_API_KEY OPENAI_BASE_URL AWS_BEARER_TOKEN_BEDROCK
PY="$CODE/.venv/bin/python"
OUT="$D/repo/runs"
echo "code $(git -C "$CODE" log --oneline -1 | cut -c1-7) on $(hostname), started $(date -u +%FT%TZ)"
"$PY" -u -m battle_city_bench.llm.sweep --label v1.3a-small-a --turn-lookahead --stages 1-4 --seeds 6-8 --parallel 12 \
    --max-cost 1.50 --out "$OUT" > "$OUT/v1.3a-small-a.txt" 2>&1 &
A=$!
"$PY" -u -m battle_city_bench.llm.sweep --label v1.3a-small-b --turn-lookahead --stages 5,8,10,12,13,16,17,22,24,28,31,34 --seeds 6 \
    --parallel 12 --max-cost 1.50 --out "$OUT" > "$OUT/v1.3a-small-b.txt" 2>&1 &
B=$!
wait $A; echo "a exit $?"
wait $B; echo "b exit $?"
echo "finished $(date -u +%FT%TZ)"
