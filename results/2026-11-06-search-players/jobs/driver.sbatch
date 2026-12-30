#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -c 16
#SBATCH --mem=24G
#SBATCH -t 10:00:00
#SBATCH -J bcb-search
#SBATCH -o search/%x-%j.log
# Free: several sets of search games, one after another in one allocation, so as not to crowd the partition. No model and no key.
# Run: sbatch driver.sbatch LIST.txt   (each line: LABEL|PLAYER|MAPS|VARIATIONS|SETTINGS)
D=${BCB_WORK}; W=$D/search
unset ANTHROPIC_API_KEY OPENAI_API_KEY AWS_BEARER_TOKEN_BEDROCK TYPESAFE_API_KEY
list() { case "$1" in *-*) seq "${1%-*}" "${1#*-}";; *) echo $1 | tr ' ' '\n';; esac; }
echo "$1 on $(hostname), started $(date -u +%FT%TZ)"
while IFS='|' read -r LABEL PLAYER MAPS VARS SETTINGS; do
  [ -z "$LABEL" ] && continue
  cd "$W"; PLANS=$W/$LABEL-plans.jsonl; rm -f "$PLANS"
  for m in $(list "$MAPS"); do for v in $(list "$VARS"); do echo "$m $v"; done; done |
    xargs -P 16 -L 1 sh -c "node $W/search-v7.mjs $PLAYER \$0 \$1 $PLANS $SETTINGS"
  cd "$D/code24/python"; "$D/code24/.venv/bin/python" "$W/plans_to_logs.py" "$D/code24/python" "$W/runs-$LABEL" "$PLANS" "$W/$LABEL.jsonl" "$LABEL" 16
done < "$W/$1"
echo "finished $(date -u +%FT%TZ)"
