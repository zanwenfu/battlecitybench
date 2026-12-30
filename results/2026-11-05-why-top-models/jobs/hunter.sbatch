#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -c 16
#SBATCH --mem=16G
#SBATCH -t 01:00:00
#SBATCH -J bcb-hunter
#SBATCH -o whytop/%x-%j.log
# Free: scripts with no model. No key anywhere. Run: sbatch hunter.sbatch LABEL VARIATIONS
D=${BCB_WORK}; W=$D/whytop; cd "$D/code24/python"
unset ANTHROPIC_API_KEY OPENAI_API_KEY AWS_BEARER_TOKEN_BEDROCK TYPESAFE_API_KEY
echo "hunter $1 on $(hostname), started $(date -u +%FT%TZ)"
for p in hunt hunt-fire; do
  "$D/code24/.venv/bin/python" "$W/hunter.py" "$D/code24/python" "$D/code24/results/2026-11-04-baselines/tools" "$W/runs-$1" "$W/$1-$p.jsonl" "$p" "$2" 16
done
echo "finished $(date -u +%FT%TZ)"
