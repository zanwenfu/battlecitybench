#!/bin/bash
# The coordination control on one rented machine (plan: research_notes/coordination_control_plan_2026-11-18.md). No model.
# Usage: run_cc.sh LABEL MAPS VARIATIONS "RULES" CORES
#   LABEL      a name for this batch (folders plans-LABEL/, runs-LABEL-*/ and games-LABEL-*.jsonl)
#   MAPS       like 1-35 or 2,4,13; VARIATIONS like 6-8 or 9
#   RULES      like "pair=60 open=top open=top,left" (armor needs both tanks within F frames; the eagle's wall open on
#              SIDES; none: the base game)
# Search teams (both holding fire): separate (3 futures an answer), joint (3 futures, pairs of each tank's 8 best),
# stronger separate (5 futures). Each game is searched, then played again through the normal harness and checked.
# Script teams heed, focus, guard and guard2 alongside, through the normal harness.
# CC_DIR: the working folder (default ~/cc); EXTRA: settings added to every search game (a test: EXTRA=turns=6).
W=${CC_DIR:-$HOME/cc}
LABEL=$1; MAPS=$2; VARS=$3; RULES=$4; CORES=$5
cd $W
export BATTLE_CITY_SERVER=$W/env/dist/server.mjs
PY=${PY:-python3.11}
C=results/2026-11-18-coordination-control/tools
list() { case "$1" in *-*) seq "${1%-*}" "${1#*-}";; *) echo "$1" | tr ',' '\n';; esac; }
tag() { case "$1" in none) echo none;; pair=*) echo "pair${1#pair=}";; open=*) echo "open-$(echo ${1#open=} | tr ',' '-')";; esac; }
setting() { case "$1" in none) echo "";; *) echo "$1";; esac; }
echo "$LABEL: maps [$MAPS] variations [$VARS] rules [$RULES] on $(hostname) with $CORES cores, started $(date)"
mkdir -p plans-$LABEL && rm -f plans-$LABEL/*.jsonl
for r in $RULES; do g=$(tag $r); s=$(setting $r); for m in $(list "$MAPS"); do for v in $(list "$VARS"); do
  echo "joint $m $v $W/plans-$LABEL/joint-$g-$m-$v.jsonl hold=1 $s $EXTRA"
  echo "separate $m $v $W/plans-$LABEL/strong-$g-$m-$v.jsonl k=5 hold=1 $s $EXTRA"
  echo "separate $m $v $W/plans-$LABEL/separate-$g-$m-$v.jsonl hold=1 $s $EXTRA"
done; done; done | sed "s/[[:space:]]*$//" > jobs-$LABEL.txt  # xargs -L joins a line ending in a blank to the next one
echo "search games: $(wc -l < jobs-$LABEL.txt)"
( for r in $RULES; do g=$(tag $r); for k in heed focus guard guard2; do
    nice -n 5 $PY -I $C/pair_scripts.py $W/python $W/runs-$LABEL-script-$k-$g $W/games-$LABEL-script-$k-$g.jsonl $k $r "$MAPS" "$VARS" 2
  done; done; echo "scripts done at $(date)" ) > scripts-$LABEL.log 2>&1 &
SCRIPTS=$!
xargs -P $CORES -L 1 nice -n 10 node $C/team_search_pair.mjs < jobs-$LABEL.txt
echo "search exit $? at $(date)"
for t in joint strong separate; do for r in $RULES; do g=$(tag $r)
  # only this rule's files: open-top-* would also take open-top-left-*, so the map and variation must follow the tag
  cat plans-$LABEL/$t-$g-[0-9]*-[0-9]*.jsonl > plans-$LABEL-$t-$g.jsonl 2>/dev/null
  echo "plans $t $g: $(wc -l < plans-$LABEL-$t-$g.jsonl)"
  $PY -I $C/pair_plans_to_logs.py $W/python $W/runs-$LABEL-$t-$g $W/plans-$LABEL-$t-$g.jsonl $W/games-$LABEL-$t-$g.jsonl $CORES
done; done
echo "harness exit $? at $(date)"
wait $SCRIPTS
cat scripts-$LABEL.log
echo "all done at $(date)"
