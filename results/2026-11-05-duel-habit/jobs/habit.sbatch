#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -c 16
#SBATCH --mem=16G
#SBATCH -t 01:00:00
#SBATCH -J bcb-habit
#SBATCH -o habit/%x-%j.log
# Free: two duel scripts with no model. No key anywhere. Run: sbatch habit.sbatch LABEL MAPS SEEDS PARALLEL
D=${BCB_WORK}; W=$D/habit; export BCB_RUNS=$W/runs-$1; mkdir -p "$BCB_RUNS/sweeps"; cd "$D/code24/python"
unset ANTHROPIC_API_KEY OPENAI_API_KEY AWS_BEARER_TOKEN_BEDROCK TYPESAFE_API_KEY
echo "habit $1 on $(hostname), started $(date -u +%FT%TZ)"
"$D/code24/.venv/bin/python" "$W/habit_duels.py" "$D/code24/results/2026-11-04-duel-35-maps/tools" "$1" "$2" "$3" "$4" 2>&1
echo "finished $(date -u +%FT%TZ)"
