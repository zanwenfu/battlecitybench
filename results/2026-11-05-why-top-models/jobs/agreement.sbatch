#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -c 2
#SBATCH --mem=16G
#SBATCH -t 01:00:00
#SBATCH -J bcb-agree
#SBATCH -o whytop/%x-%j.log
# Free: reads archived logs only; no model, no key.
D=${BCB_WORK}; W=$D/whytop
unset ANTHROPIC_API_KEY OPENAI_API_KEY AWS_BEARER_TOKEN_BEDROCK TYPESAFE_API_KEY
"$D/code24/.venv/bin/python" "$W/agreement.py" "$D/paper-tables" "$D/code24/python" "$W/agreement.md"
"$D/code24/.venv/bin/python" "$W/nothing_to_follow.py" "$D/paper-tables" "$D/code24/python" "$W/nothing_to_follow.md"
