#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -c 8
#SBATCH --mem=8G
#SBATCH -t 01:00:00
#SBATCH -J bcb-rtlow
#SBATCH -o rtlow/%x-%j.log
# Real time at low effort (user's yes to the sample, 2026-11-05 ~8:35 pm ET): does the collapse come from real time itself or from the
# medium setting? Same prompt and games as Table 6, reasoning at low. Opus and Haiku bill the Anthropic API (Taste's organization, workspace
# battle-city; never AWS), gpt-6.1-sol and gpt-6-luna the AWS credits with the rules cached. Every game plays to its end; only the emergency
# stop stops games. A paid run reads its key file and deletes it at once; "dry" plays the free stand-in with no key anywhere.
# Run: sbatch rtlow.sbatch BATCH STAGES SEEDS PARALLEL OPUS_EST OPUS_STOP SOL_EST SOL_STOP HAIKU_EST HAIKU_STOP LUNA_EST LUNA_STOP [dry]
D=${BCB_WORK}
CODE=$D/code24
B=$1; STAGES=$2; SEEDS=$3; PAR=$4; OE=$5; OS=$6; SE=$7; SS=$8; HE=$9; HS=${10}; LE=${11}; LS=${12}; DRY=${13:-}
KEYS=$D/keys/rtlow-$B.env
trap 'rm -f "$KEYS"' EXIT
trap 'exit 143' TERM INT
set -u
cd "$CODE/python"
unset ANTHROPIC_API_KEY ANTHROPIC_BASE_URL ANTHROPIC_WORKSPACE_ID OPENAI_API_KEY OPENAI_BASE_URL AWS_BEARER_TOKEN_BEDROCK TYPESAFE_API_KEY
OUT="$D/repo/runs"; EXTRA=()
if [ "$DRY" = "dry" ]; then
  OUT="$D/rtlow/free-$B"; rm -rf "$OUT"; mkdir -p "$OUT"; EXTRA=(--dry-run)
  export AWS_BEARER_TOKEN_BEDROCK=not-a-real-key ANTHROPIC_API_KEY=not-a-real-key
else
  while IFS='=' read -r k v; do [ -n "$k" ] && export "$k=$v"; done < "$KEYS"
  rm -f "$KEYS"; echo "key file read and removed"
fi
PY="$CODE/.venv/bin/python"
S=("$PY" -u -m battle_city_bench.llm.sweep --mode realtime --decision-ticks 30 --max-seconds 180 --effort low --stages "$STAGES" --seeds "$SEEDS" --parallel "$PAR" --out "$OUT" "${EXTRA[@]}")
BR=(--provider openai --base-url https://bedrock-runtime.us-east-1.amazonaws.com/openai/v1 --api-key-env AWS_BEARER_TOKEN_BEDROCK --cache-rules)
echo "rtlow-$B: code $(git -C "$CODE" log --oneline -1 | cut -c1-7) on $(hostname), started $(date -u +%FT%TZ) $DRY"
# ONLY="opus haiku" in the environment plays just those models.
want() { [ -z "${ONLY:-}" ] || [[ " $ONLY " == *" $1 "* ]]; }
est() { [ "$DRY" = "dry" ] || echo "--estimate $1 --hard-max-cost $2"; }
want opus && "${S[@]}" --provider anthropic --model claude-opus-5-5 --label "rtl-$B-opus" $(est "$OE" "$OS") > "$OUT/rtl-$B-opus.txt" 2>&1 &
want sol && "${S[@]}" "${BR[@]}" --model global.openai.gpt-6.1-sol --max-output-tokens 2048 --label "rtl-$B-sol" $(est "$SE" "$SS") > "$OUT/rtl-$B-sol.txt" 2>&1 &
want haiku && "${S[@]}" --provider anthropic --model claude-haiku-5-5 --label "rtl-$B-haiku" $(est "$HE" "$HS") > "$OUT/rtl-$B-haiku.txt" 2>&1 &
want luna && "${S[@]}" "${BR[@]}" --model global.openai.gpt-6-luna --max-output-tokens 4096 --label "rtl-$B-luna" $(est "$LE" "$LS") > "$OUT/rtl-$B-luna.txt" 2>&1 &
wait
for f in "$OUT"/rtl-"$B"-*.txt; do echo "== $(basename "$f")"; grep -E "OVER THE ESTIMATE|STOPPED|games played|wins|kills|answers per game|real-time clock|exited" "$f" | cut -c1-170; done
"$PY" "$CODE/../rtlow/check_same_text.py" "$CODE" "$OUT" "$B"
echo "finished $(date -u +%FT%TZ)"
