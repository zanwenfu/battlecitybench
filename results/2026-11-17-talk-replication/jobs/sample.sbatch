#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -c 8
#SBATCH --mem 16G
#SBATCH -t 45
#SBATCH -J bcb-repsample
#SBATCH -o logs/rep-sample-%j.log
# The talk replication (sample): maps 1, variations 7-8, the talk arm only, two Haiku 5.5 teammates through the
# user's Claude subscription. No API key: none is set here, and the player removes every API-key variable from each call.
unset ANTHROPIC_API_KEY ANTHROPIC_AUTH_TOKEN ANTHROPIC_BASE_URL CLAUDE_CODE_USE_BEDROCK CLAUDE_CODE_USE_VERTEX
export CLAUDE_CLI_TOKEN_FILE="$HOME/.claude-token/token"
export CLAUDE_CLI_PATH="$HOME/.local/bin/claude"
cd ${BCB_WORK}/talk-2026-11-14/python
PY=${BCB_WORK}/repo/.venv/bin/python
$PY -m battle_city_bench.llm.sweep --label "talkrep-sample" --provider claude-cli --model claude-haiku-5-5 --effort medium \
    --team same --prompt-version 1.2-talk --stages 1 --seeds 7-8 --decision-ticks 30 --max-seconds 180 \
    --estimate 0.40 --out ../runs/rep-sample --parallel 2 > ../logs/rep-sample.txt 2>&1
tail -20 ../logs/rep-sample.txt
