#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -c 16
#SBATCH --mem=16G
#SBATCH -t 00:40:00
#SBATCH -J bcb-advice
#SBATCH -o advice/%x-%j.log
# The real-time advice test (research_notes/analysis_plan_advice_test_2026-11-06.md): the locked prompt against prompt
# 1.2-noadvice, on the same maps, played at the same moment. Every game plays to its end; only the emergency stop stops games.
# Haiku bills the Anthropic API (the project's key, workspace ending gE5; never AWS), Sol and Luna the AWS credits with the
# rules cached. A paid run reads its key file and deletes it at once; "dry" plays the free stand-in with no key anywhere.
# Run: sbatch advice.sbatch MODEL BATCH MAPS_A MAPS_B ESTIMATE_PER_SWEEP STOP_PER_SWEEP [dry]
#   Round 1: current on MAPS_A and no advice on MAPS_B. Round 2: current on MAPS_B and no advice on MAPS_A. Four sweeps.
D=${BCB_WORK}
CODE=$D/code25
PY=$D/code24/.venv/bin/python  # the same SDK versions as the last paid games
M=$1; B=$2; A=$3; C=$4; E=$5; H=$6; DRY=${7:-}
KEYS=$D/keys/advice-$B-$M.env
trap 'rm -f "$KEYS"' EXIT
trap 'exit 143' TERM INT
set -u
cd "$CODE/python"
unset ANTHROPIC_API_KEY ANTHROPIC_BASE_URL ANTHROPIC_WORKSPACE_ID OPENAI_API_KEY OPENAI_BASE_URL AWS_BEARER_TOKEN_BEDROCK TYPESAFE_API_KEY
OUT="$D/advice/runs-$B"; EXTRA=(); mkdir -p "$OUT"
if ls "$OUT"/sweeps/adv-"$B"-"$M"-*.json > /dev/null 2>&1; then
  echo "batch $B already played $M here: pick another batch name"; exit 2
fi
if [ "$DRY" = "dry" ]; then
  EXTRA=(--dry-run)
  export AWS_BEARER_TOKEN_BEDROCK=not-a-real-key ANTHROPIC_API_KEY=not-a-real-key
else
  while IFS='=' read -r k v; do [ -n "$k" ] && export "$k=$v"; done < "$KEYS"
  rm -f "$KEYS"; echo "key file read and removed"
fi
BR=(--provider openai --base-url https://bedrock-runtime.us-east-1.amazonaws.com/openai/v1 --api-key-env AWS_BEARER_TOKEN_BEDROCK --cache-rules)
case "$M" in
  haiku) WHO=(--provider anthropic --model claude-haiku-5-5) ;;
  luna) WHO=("${BR[@]}" --model global.openai.gpt-6-luna --max-output-tokens 4096) ;;
  sol) WHO=("${BR[@]}" --model global.openai.gpt-6.1-sol --max-output-tokens 2048) ;;
  *) echo "unknown model $M"; exit 2 ;;
esac
COST=(); [ "$DRY" = "dry" ] || COST=(--estimate "$E" --hard-max-cost "$H")
sweep() {  # ARM ROUND MAPS VERSION
  "$PY" -u -m battle_city_bench.llm.sweep --mode realtime --decision-ticks 30 --max-seconds 180 --effort medium --seeds 6 --parallel 35 \
    --out "$OUT" "${EXTRA[@]}" "${WHO[@]}" "${COST[@]}" --stages "$3" --prompt-version "$4" --label "adv-$B-$M-$1-$2" > "$OUT/adv-$B-$M-$1-$2.txt" 2>&1
}
echo "advice-$B-$M: code $(git -C "$CODE" log --oneline -1 | cut -c1-7) on $(hostname), started $(date -u +%FT%TZ) $DRY"
sweep cur 1 "$A" 1.2 & sweep noa 1 "$C" 1.2-noadvice & wait
echo "round 1 done $(date -u +%FT%TZ)"
if grep -lE "STOPPED|exited|Traceback" "$OUT"/adv-"$B"-"$M"-*-1.txt; then
  echo "round 1 stopped or failed: round 2 isn't started"; exit 1
fi
sweep cur 2 "$C" 1.2 & sweep noa 2 "$A" 1.2-noadvice & wait
echo "round 2 done $(date -u +%FT%TZ)"
for f in "$OUT"/adv-"$B"-"$M"-*.txt; do echo "== $(basename "$f")"; grep -E "OVER THE ESTIMATE|STOPPED|games played|wins|kills|answers per game|real-time clock|exited" "$f" | cut -c1-170; done
"$PY" "$CODE/results/2026-11-06-advice-test/tools/check_arms.py" "$CODE" "$OUT" "$B" "$M" "$A,$C"
echo "check exit $?"
if [ "$DRY" = "dry" ]; then
  # A crash also exits non-zero, so this looks for the check's own finding.
  if "$PY" "$CODE/results/2026-11-06-advice-test/tools/check_arms.py" "$CODE" "$OUT" "$B" "$M" "$A,$C" --swap 2>&1 | grep -q "the rules aren't version"; then
    echo "swapped on purpose: the check found it, as it should"
  else
    echo "PROBLEM: the check didn't find the swapped versions"
  fi
fi
echo "finished $(date -u +%FT%TZ)"
