#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -c 16
#SBATCH --mem=24G
#SBATCH -t 06:00:00
#SBATCH -J bcb-search
#SBATCH -o search/%x-%j.log
# Free: two players that try moves on copies of the game, with no model and no key. Then every game through the normal harness and its replay check.
# Run: sbatch search.sbatch LABEL PLAYER MAPS VARIATIONS [SETTINGS...]   (MAPS and VARIATIONS are lists like "1 5 9" or ranges like 1-35)
D=${BCB_WORK}; W=$D/search; LABEL=$1; PLAYER=$2; MAPS=$3; VARS=$4; shift 4; SETTINGS="$*"
unset ANTHROPIC_API_KEY OPENAI_API_KEY AWS_BEARER_TOKEN_BEDROCK TYPESAFE_API_KEY
cd "$W"; echo "$LABEL $PLAYER $MAPS x $VARS [$SETTINGS] on $(hostname), started $(date -u +%FT%TZ)"
list() { case "$1" in *-*) seq "${1%-*}" "${1#*-}";; *) echo $1 | tr ' ' '\n';; esac; }
PLANS=$W/$LABEL-plans.jsonl; rm -f "$PLANS"
for m in $(list "$MAPS"); do for v in $(list "$VARS"); do echo "$m $v"; done; done |
  xargs -P 16 -L 1 sh -c "node $W/search-v2.mjs $PLAYER \$0 \$1 $PLANS $SETTINGS"
echo "search finished $(date -u +%FT%TZ)"
cd "$D/code24/python"; "$D/code24/.venv/bin/python" "$W/plans_to_logs.py" "$D/code24/python" "$W/runs-$LABEL" "$PLANS" "$W/$LABEL.jsonl" "$LABEL" 16
echo "finished $(date -u +%FT%TZ)"
