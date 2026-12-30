#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -c 8
#SBATCH --mem 16G
#SBATCH -t 150
#SBATCH -J bcb-talkb1
#SBATCH -o logs/b1-%j.log
# The talk test, batch 1: maps 2-12, variation 6, both arms, two Haiku 5.5 teammates through the user's Claude subscription.
# No API key: none is set here, and the player removes every API-key variable from each call.
unset ANTHROPIC_API_KEY ANTHROPIC_AUTH_TOKEN ANTHROPIC_BASE_URL CLAUDE_CODE_USE_BEDROCK CLAUDE_CODE_USE_VERTEX
export CLAUDE_CLI_TOKEN_FILE="$HOME/.claude-token/token"
export CLAUDE_CLI_PATH="$HOME/.local/bin/claude"
cd ${BCB_WORK}/talk-2026-11-14/python
PY=${BCB_WORK}/repo/.venv/bin/python
run() {
  $PY -m battle_city_bench.llm.sweep --label "talk-b1-$1" --provider claude-cli --model claude-haiku-5-5 --effort medium \
      --team same --prompt-version "$2" --stages 2-12 --seeds 6 --decision-ticks 30 --max-seconds 180 \
      --estimate 2.50 --out ../runs/b1 --parallel 2 > "../logs/b1-$1.txt" 2>&1
}
run notalk 1.2 &
run talk 1.2-talk &
wait
tail -20 ../logs/b1-notalk.txt; tail -20 ../logs/b1-talk.txt
