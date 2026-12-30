#!/bin/bash
# One one-Haiku batch on the laptop (the user's choice, 17 Nov ~3:47 PM ET): the harness's command-line player with the
# user's subscription token file, Claude Code 2.1.325 (as on the cluster), a private Claude Code config folder, a clean
# environment with no API key, low priority.
# Usage: joint_batch.sh LABEL STAGES SEEDS ESTIMATE PARALLEL
cd <temporary folder>
mkdir -p <temporary folder> && chmod 700 <temporary folder>
exec env -i HOME=$HOME PATH=/Users/anonymous/.nvm/versions/node/v24.11.0/bin:/Users/anonymous/miniforge3/bin:/usr/bin:/bin LANG=en_US.UTF-8 \
  CLAUDE_CLI_TOKEN_FILE=$HOME/.config/claude-code-oauth-token CLAUDE_CLI_PATH=$HOME/.local/share/claude/versions/2.1.325 \
  CLAUDE_CONFIG_DIR=<temporary folder> \
  nice -n 10 /Users/anonymous/miniforge3/bin/python3 -m battle_city_bench.llm.sweep --label "$1" --provider claude-cli \
  --model claude-haiku-5-5 --effort medium --prompt-version 1.2-joint --stages "$2" --seeds "$3" --decision-ticks 30 \
  --max-seconds 180 --estimate "$4" --out ../runs/"$1" --parallel "$5"
