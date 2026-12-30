#!/bin/bash
# One Luna batch on the laptop (the user's choice, 17 Nov ~3:47 PM ET, the cluster being full): a clean environment with
# only the short-lived Bedrock key (refreshed every 3 minutes into the key file), low priority.
# Usage: luna_batch.sh LABEL PROMPT_VERSION STAGES SEEDS ESTIMATE HARD PARALLEL
cd <temporary folder>
PV=""; [ "$2" != "1.2" ] && PV="--prompt-version $2"
exec env -i HOME=$HOME PATH=/Users/anonymous/.nvm/versions/node/v24.11.0/bin:/Users/anonymous/miniforge3/bin:/usr/bin:/bin LANG=en_US.UTF-8 \
  AWS_BEARER_TOKEN_BEDROCK="$(cat <temporary folder>)" AWS_BEARER_TOKEN_BEDROCK_FILE=<temporary folder> \
  nice -n 10 /Users/anonymous/miniforge3/bin/python3 -m battle_city_bench.llm.sweep --label "$1" --provider openai \
  --model global.openai.gpt-6-luna --effort medium --base-url https://bedrock-runtime.us-east-1.amazonaws.com/openai/v1 \
  --api-key-env AWS_BEARER_TOKEN_BEDROCK --max-output-tokens 4096 --cache-rules --team same --decision-ticks 30 \
  --max-seconds 180 $PV --stages "$3" --seeds "$4" --estimate "$5" --hard-max-cost "$6" --out ../runs/"$1" --parallel "$7"
