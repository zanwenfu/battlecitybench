#!/bin/bash
#SBATCH -p PARTITION
#SBATCH --mem 16G
#SBATCH -o logs/power-%x-%j.log
# The Haiku team test with enough games (plan: research_notes/haiku_team_power_plan_2026-11-15.md): two Claude Haiku 5.5
# teammates, prompt v1.2 team rules (no talk), exactly as the talk test's no-talk arm, through the user's Claude
# subscription. No API key: none is set here, and the player removes every API-key variable from each call.
# Run: sbatch -c CORES -t MINUTES -J NAME haiku.sbatch LABEL STAGES SEEDS ESTIMATE PARALLEL
unset ANTHROPIC_API_KEY ANTHROPIC_AUTH_TOKEN ANTHROPIC_BASE_URL CLAUDE_CODE_USE_BEDROCK CLAUDE_CODE_USE_VERTEX OPENAI_API_KEY AWS_BEARER_TOKEN_BEDROCK TYPESAFE_API_KEY
export CLAUDE_CLI_TOKEN_FILE="$HOME/.claude-token/token"
export CLAUDE_CLI_PATH="$HOME/.local/bin/claude"
cd ${BCB_WORK}/talk-2026-11-14/python
PY=${BCB_WORK}/repo/.venv/bin/python
echo "$1: stages $2, variations $3, estimate \$$4, $5 at once, on $(hostname), started $(date)"
$PY -m battle_city_bench.llm.sweep --label "$1" --provider claude-cli --model claude-haiku-5-5 --effort medium \
    --team same --prompt-version 1.2 --stages "$2" --seeds "$3" --decision-ticks 30 --max-seconds 180 \
    --estimate "$4" --out "../runs/$1" --parallel "$5" > "../logs/$1.txt" 2>&1
echo "sweep exit $? at $(date)"
tail -40 "../logs/$1.txt"
