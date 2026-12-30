#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -c 8
#SBATCH --mem 16G
#SBATCH -t 300
#SBATCH -J bcb-talkb2
#SBATCH -o logs/b2-%j.log
# The talk test, batch 2: maps 13-35, variation 6, both arms, two Haiku 5.5 teammates through the user's Claude subscription.
# No API key: none is set here, and the player removes every API-key variable from each call.
# Batch 1 used 1.3 cores and 2.3 GB for 4 games at once, with no retries; this runs 8 at once (4 an arm).
unset ANTHROPIC_API_KEY ANTHROPIC_AUTH_TOKEN ANTHROPIC_BASE_URL CLAUDE_CODE_USE_BEDROCK CLAUDE_CODE_USE_VERTEX
export CLAUDE_CLI_TOKEN_FILE="$HOME/.claude-token/token"
export CLAUDE_CLI_PATH="$HOME/.local/bin/claude"
cd ${BCB_WORK}/talk-2026-11-14/python
PY=${BCB_WORK}/repo/.venv/bin/python
run() {
  $PY -m battle_city_bench.llm.sweep --label "talk-b2-$1" --provider claude-cli --model claude-haiku-5-5 --effort medium \
      --team same --prompt-version "$2" --stages 13-35 --seeds 6 --decision-ticks 30 --max-seconds 180 \
      --estimate "$3" --out ../runs/b2 --parallel 4 > "../logs/b2-$1.txt" 2>&1
}
run notalk 1.2 4.50 &
run talk 1.2-talk 5.50 &
wait
tail -32 ../logs/b2-notalk.txt; tail -32 ../logs/b2-talk.txt
