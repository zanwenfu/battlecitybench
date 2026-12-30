#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -c 16
#SBATCH --mem 32G
#SBATCH -t 120
#SBATCH -J bcb-lunak6
#SBATCH -o logs/luna-k6-%j.log
# Luna batch k6: Luna with the channel (1.2-talk), maps 2-35, variation 6.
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
$PY -m battle_city_bench.llm.sweep --label "luna-k6" --provider openai --model global.openai.gpt-6-luna --effort medium --base-url https://bedrock-runtime.us-east-1.amazonaws.com/openai/v1 --api-key-env AWS_BEARER_TOKEN_BEDROCK --max-output-tokens 4096 --cache-rules --team same --decision-ticks 30 --max-seconds 180 --prompt-version 1.2-talk \
    --stages 2-35 --seeds 6 --estimate 4.50 --hard-max-cost 6.00 --out ../runs/luna-k6 --parallel 20 > ../logs/luna-k6.txt 2>&1
echo "sweep exit $? at $(date)"
tail -20 ../logs/luna-k6.txt
