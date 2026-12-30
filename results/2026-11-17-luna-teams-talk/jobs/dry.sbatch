#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -c 4
#SBATCH --mem 8G
#SBATCH -t 20
#SBATCH -J bcb-lunadry
#SBATCH -o logs/luna-dry-%j.log
# The free dry run of the Luna runs: the team (v1.2) and the channel (1.2-talk) on maps 1-2, variation 6, with stand-ins
# (no model, no key).
cd ${BCB_WORK}/luna-2026-11-17/python
PY=${BCB_WORK}/repo/.venv/bin/python
$PY -m battle_city_bench.llm.sweep --label "luna-dry-t" --provider openai --model global.openai.gpt-6-luna --effort medium --base-url https://bedrock-runtime.us-east-1.amazonaws.com/openai/v1 --api-key-env AWS_BEARER_TOKEN_BEDROCK --max-output-tokens 4096 --cache-rules --team same --decision-ticks 30 --max-seconds 180 \
    --stages 1-2 --seeds 6 --dry-run --out ../runs/luna-dry-t --parallel 2 > ../logs/luna-dry-t.txt 2>&1 &
$PY -m battle_city_bench.llm.sweep --label "luna-dry-k" --provider openai --model global.openai.gpt-6-luna --effort medium --base-url https://bedrock-runtime.us-east-1.amazonaws.com/openai/v1 --api-key-env AWS_BEARER_TOKEN_BEDROCK --max-output-tokens 4096 --cache-rules --team same --decision-ticks 30 --max-seconds 180 --prompt-version 1.2-talk \
    --stages 1-2 --seeds 6 --dry-run --out ../runs/luna-dry-k --parallel 2 > ../logs/luna-dry-k.txt 2>&1 &
wait
tail -12 ../logs/luna-dry-t.txt; tail -12 ../logs/luna-dry-k.txt
