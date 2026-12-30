#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -c 4
#SBATCH --mem 8G
#SBATCH -t 45
#SBATCH -J bcb-lunasample2
#SBATCH -o logs/luna-sample2-%j.log
# The Luna sample: map 1, variation 6, one team game (v1.2) and one game with the channel (1.2-talk).
# Paid from the AWS credit through Amazon Bedrock. The key is a short-lived Bedrock key in a private file, read here and
# never printed; no other key is set.
unset ANTHROPIC_API_KEY ANTHROPIC_AUTH_TOKEN ANTHROPIC_BASE_URL OPENAI_API_KEY TYPESAFE_API_KEY CLAUDE_CLI_TOKEN_FILE
KEYFILE="$HOME/.bedrock-key/key"
test -s "$KEYFILE" || { echo "no key file"; exit 1; }
export AWS_BEARER_TOKEN_BEDROCK="$(cat "$KEYFILE")"
# The key lasts only about 15 minutes (it is made from an `aws login` sign-in): the laptop replaces this file every
# 3 minutes, and the player reads it before every request.
export AWS_BEARER_TOKEN_BEDROCK_FILE="$KEYFILE"
cd ${BCB_WORK}/luna-2026-11-17/python
PY=${BCB_WORK}/repo/.venv/bin/python
$PY -m battle_city_bench.llm.sweep --label "luna-sample2-t" --provider openai --model global.openai.gpt-6-luna --effort medium --base-url https://bedrock-runtime.us-east-1.amazonaws.com/openai/v1 --api-key-env AWS_BEARER_TOKEN_BEDROCK --max-output-tokens 4096 --cache-rules --team same --decision-ticks 30 --max-seconds 180 \
    --stages 1 --seeds 6 --estimate 0.20 --hard-max-cost 0.30 --out ../runs/luna-sample2-t --parallel 1 > ../logs/luna-sample2-t.txt 2>&1 &
$PY -m battle_city_bench.llm.sweep --label "luna-sample2-k" --provider openai --model global.openai.gpt-6-luna --effort medium --base-url https://bedrock-runtime.us-east-1.amazonaws.com/openai/v1 --api-key-env AWS_BEARER_TOKEN_BEDROCK --max-output-tokens 4096 --cache-rules --team same --decision-ticks 30 --max-seconds 180 --prompt-version 1.2-talk \
    --stages 1 --seeds 6 --estimate 0.20 --hard-max-cost 0.30 --out ../runs/luna-sample2-k --parallel 1 > ../logs/luna-sample2-k.txt 2>&1 &
wait
tail -12 ../logs/luna-sample2-t.txt; tail -12 ../logs/luna-sample2-k.txt
