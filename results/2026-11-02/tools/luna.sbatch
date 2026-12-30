#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -c 16
#SBATCH --mem=32G
#SBATCH -t 02:30:00
#SBATCH -J bcb-luna
#SBATCH -o luna.log
# gpt-6-luna (medium reasoning) through Amazon Bedrock's OpenAI-compatible endpoint, prompt v1.2 (look-ahead off),
# on the 125 games Haiku and Sonnet played: maps 1-4 x variations 6-13, maps 5-35 x variations 6-8.
# At most 25 games at once: the account's Bedrock limit is shared with the Taste study.
# First a 3-second warm-up game must answer cleanly and the projected cost must fit the $30 cap.
# The Bedrock key file (python/.env, read by run.py from its working folder) is deleted when this job ends, however it ends.
D=${BCB_WORK}
CODE=$D/code
trap 'rm -f "$CODE/python/.env"; echo "bedrock key file removed"' EXIT
trap 'exit 143' TERM INT
set -u
cd "$CODE/python"
unset ANTHROPIC_API_KEY ANTHROPIC_BASE_URL OPENAI_API_KEY OPENAI_BASE_URL
PY="$CODE/.venv/bin/python"
OUT="$D/repo/runs"
EP="https://bedrock-runtime.us-east-1.amazonaws.com/openai/v1"
COMMON=(--provider openai --model global.openai.gpt-6-luna --effort medium --base-url "$EP" --api-key-env AWS_BEARER_TOKEN_BEDROCK --max-output-tokens 4096)
echo "code $(git -C "$CODE" log --oneline -1 | cut -c1-7) on $(hostname), started $(date -u +%FT%TZ)"
rm -rf "$D/warm3"
"$PY" -m battle_city_bench.llm.sweep --label warm-luna "${COMMON[@]}" --stages 22 --seeds 6 --max-seconds 3 --max-cost 0.10 --out "$D/warm3" > "$D/warm3.txt" 2>&1
"$PY" "$D/warmcheck_luna.py" || { echo "STOPPED before the 125 games"; tail -5 "$D/warm3.txt"; exit 3; }
echo "starting 125 games $(date -u +%FT%TZ)"
"$PY" -u -m battle_city_bench.llm.sweep --label luna-v1.2-maps1-4 "${COMMON[@]}" --stages 1-4 --seeds 6-13 --parallel 7 \
    --max-cost 8 --out "$OUT" > "$OUT/luna-v1.2-maps1-4.txt" 2>&1 &
A=$!
"$PY" -u -m battle_city_bench.llm.sweep --label luna-v1.2-maps5-35 "${COMMON[@]}" --stages 5-35 --seeds 6-8 --parallel 18 \
    --max-cost 22 --out "$OUT" > "$OUT/luna-v1.2-maps5-35.txt" 2>&1 &
B=$!
wait $A; echo "maps 1-4 exit $?"
wait $B; echo "maps 5-35 exit $?"
echo "finished $(date -u +%FT%TZ)"
