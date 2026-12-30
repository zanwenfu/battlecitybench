#!/bin/bash
#SBATCH -p PARTITION
#SBATCH --mem=16G
#SBATCH -o holdfire-2026-11-17/logs/%x-%j.log
# Free: the two-tank search teams with the hold-fire rule (plan: research_notes/holdfire_control_plan_2026-11-17.md). No
# model, no key. Each game is searched, then played again through the normal harness and checked against the search's
# own result and by replay. The positive control's pc2.sbatch with the hold-fire player and its own workspace.
# Run: sbatch -c CORES -t MINUTES -J NAME hf.sbatch LABEL "ARMS" "MAPS" "VARIATIONS" CORES "SETTINGS"
unset ANTHROPIC_API_KEY OPENAI_API_KEY AWS_BEARER_TOKEN_BEDROCK TYPESAFE_API_KEY CLAUDE_CODE_OAUTH_TOKEN
W=${BCB_WORK}/holdfire-2026-11-17
LABEL=$1; ARMS=$2; MAPS=$3; VARS=$4; CORES=$5; SETTINGS=$6
cd $W
export BATTLE_CITY_SERVER=$W/env/dist/server.mjs
PY=${BCB_WORK}/repo/.venv/bin/python
T=results/2026-11-15-positive-control/tools
H=results/2026-11-17-holdfire-control/tools
list() { case "$1" in *-*) seq "${1%-*}" "${1#*-}";; *) echo $1 | tr ' ' '\n';; esac; }
echo "$LABEL: arms [$ARMS] maps [$MAPS] variations [$VARS] settings [$SETTINGS] on $(hostname) with $CORES cores, started $(date)"
mkdir -p plans-$LABEL && rm -f plans-$LABEL/*.jsonl
for a in $ARMS; do for m in $(list "$MAPS"); do for v in $(list "$VARS"); do echo "$a $m $v"; done; done; done |
  xargs -P $CORES -L 1 sh -c "node $H/team_search_hold.mjs \$0 \$1 \$2 $W/plans-$LABEL/\$0-\$1-\$2.jsonl $SETTINGS"
echo "search exit $? at $(date)"
cat plans-$LABEL/*.jsonl > plans-$LABEL.jsonl
echo "plans: $(wc -l < plans-$LABEL.jsonl)"
$PY -I $T/team_plans_to_logs.py $W/python $W/runs-$LABEL $W/plans-$LABEL.jsonl $W/games-$LABEL.jsonl $CORES
echo "harness exit $? at $(date)"
