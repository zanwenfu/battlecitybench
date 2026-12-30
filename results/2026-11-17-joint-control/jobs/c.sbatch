#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -c 12
#SBATCH --mem 24G
#SBATCH -t 150
#SBATCH -J bcb-jointc
#SBATCH -o logs/joint-c-%j.log
# One Haiku controlling both tanks (batch C: maps 1-35, variation 8): prompt 1.2-joint, Claude Haiku 5.5 through the user's Claude subscription.
# No API key: none is set here, and the player removes every API-key variable from each call.
unset ANTHROPIC_API_KEY ANTHROPIC_AUTH_TOKEN ANTHROPIC_BASE_URL CLAUDE_CODE_USE_BEDROCK CLAUDE_CODE_USE_VERTEX OPENAI_API_KEY AWS_BEARER_TOKEN_BEDROCK TYPESAFE_API_KEY
export CLAUDE_CLI_TOKEN_FILE="$HOME/.claude-token/token"
export CLAUDE_CLI_PATH="$HOME/.local/bin/claude"
cd ${BCB_WORK}/joint-2026-11-17/python
PY=${BCB_WORK}/repo/.venv/bin/python
echo "joint-c: maps 1-35, variations 8, 24 at once, on $(hostname), started $(date)"
$PY -m battle_city_bench.llm.sweep --label "joint-c" --provider claude-cli --model claude-haiku-5-5 --effort medium \
    --prompt-version 1.2-joint --stages 1-35 --seeds 8 --decision-ticks 30 --max-seconds 180 \
    --estimate 7.20 --out ../runs/joint-c --parallel 24 > ../logs/joint-c.txt 2>&1
echo "sweep exit $? at $(date)"
tail -20 ../logs/joint-c.txt
