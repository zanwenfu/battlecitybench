#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -c 16
#SBATCH --mem=48G
#SBATCH -t 05:00:00
#SBATCH -J bcb-regret
#SBATCH -o search/%x-%j.log
# Free: judges every logged answer on copies of the game. No model and no key. Run: sbatch regret.sbatch LABEL [GAMES_PER_PLAYER]
D=${BCB_WORK}; W=$D/search; cd "$W"
unset ANTHROPIC_API_KEY OPENAI_API_KEY AWS_BEARER_TOKEN_BEDROCK TYPESAFE_API_KEY
echo "regret $1 on $(hostname), started $(date -u +%FT%TZ)"; rm -f "$W/$1.jsonl"
"$D/code24/.venv/bin/python" "$W/regret_all.py" "$D/paper-tables/results" "$W/regret.mjs" "$W/$1.jsonl" "$W/tmp-$1" 16 $2
rm -rf "$W/tmp-$1"; echo "finished $(date -u +%FT%TZ)"
