#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -c 4
#SBATCH --mem 8G
#SBATCH -t 45
#SBATCH -J bcb-jointsample
#SBATCH -o logs/joint-sample-%j.log
# One Haiku controlling both tanks (sample: map 1, variations 6-7): prompt 1.2-joint, Claude Haiku 5.5 through the user's Claude subscription.
# No API key: none is set here, and the player removes every API-key variable from each call.
unset ANTHROPIC_API_KEY ANTHROPIC_AUTH_TOKEN ANTHROPIC_BASE_URL CLAUDE_CODE_USE_BEDROCK CLAUDE_CODE_USE_VERTEX OPENAI_API_KEY AWS_BEARER_TOKEN_BEDROCK TYPESAFE_API_KEY
export CLAUDE_CLI_TOKEN_FILE="$HOME/.claude-token/token"
export CLAUDE_CLI_PATH="$HOME/.local/bin/claude"
cd ${BCB_WORK}/joint-2026-11-17/python
PY=${BCB_WORK}/repo/.venv/bin/python
echo "joint-sample: maps 1, variations 6-7, 2 at once, on $(hostname), started $(date)"
$PY -m battle_city_bench.llm.sweep --label "joint-sample" --provider claude-cli --model claude-haiku-5-5 --effort medium \
    --prompt-version 1.2-joint --stages 1 --seeds 6-7 --decision-ticks 30 --max-seconds 180 \
    --estimate 0.60 --out ../runs/joint-sample --parallel 2 > ../logs/joint-sample.txt 2>&1
echo "sweep exit $? at $(date)"
tail -20 ../logs/joint-sample.txt
