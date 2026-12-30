#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -c 4
#SBATCH --mem=4G
#SBATCH -t 00:45:00
#SBATCH -J bcb-soltrial
#SBATCH -o soltrial.log
# Item 1, the small trial before gpt-6.1-sol's full games (user's yes, 2026-11-04 ~12:15 am ET): gpt-6.1-sol (medium
# reasoning, Bedrock global profile, output cap 2,048 as in its single-player games) against Haiku 5.5, gpt-6-luna and
# Jev, and Opus 5.5 against it, on map 1, variation 6, both sides (8 games): the first 8 games of the full round. It
# measures Sol's cost a seat, answer time and unusable answers. Sol and gpt-6-luna bill the AWS credits (errata-bench's
# Bedrock key), Opus and Haiku Taste's Anthropic organization (workspace battle-city), Jev the user's TypeSafe credit.
# Caps sum to $6. The job reads its key file and deletes it at once.
KEYS=${BCB_WORK}/keys/soltrial.env
D=${BCB_WORK}
CODE=$D/code22
trap 'rm -f "$KEYS"' EXIT
trap 'exit 143' TERM INT
set -u
cd "$CODE/python"
unset ANTHROPIC_API_KEY ANTHROPIC_BASE_URL ANTHROPIC_WORKSPACE_ID OPENAI_API_KEY OPENAI_BASE_URL AWS_BEARER_TOKEN_BEDROCK TYPESAFE_API_KEY
while IFS='=' read -r k v; do [ -n "$k" ] && export "$k=$v"; done < "$KEYS"
rm -f "$KEYS"; echo "key file read and removed"
OUT="$D/repo/runs"
PY="$CODE/.venv/bin/python"
NEW27=2,5,6,7,9,10,11,13,14,16,17,18,19,20,21,23,24,25,26,27,28,29,30,31,32,33,35
REST34=3,4,8,12,15,22,34,$NEW27
DUEL=("$PY" -u -m battle_city_bench.llm.sweep --versus-prompt versus-4 --mirrored --seeds 6 --decision-ticks 30 --max-seconds 180 --out "$OUT")
echo "code $(git -C "$CODE" log --oneline -1 | cut -c1-7) on $(hostname), started $(date -u +%FT%TZ)"
"${DUEL[@]}" --stages 1 --label top-sh-t --versus "$D/vs-players-sh.json" --parallel 2 --max-cost 1.5 > "$OUT/top-sh-t.txt" 2>&1 &
"${DUEL[@]}" --stages 1 --label top-sl-t --versus "$D/vs-players-sl.json" --parallel 2 --max-cost 1.5 > "$OUT/top-sl-t.txt" 2>&1 &
"${DUEL[@]}" --stages 1 --label top-sj-t --versus "$D/vs-players-sj.json" --parallel 2 --max-cost 1.0 > "$OUT/top-sj-t.txt" 2>&1 &
"${DUEL[@]}" --stages 1 --label top-os-t --versus "$D/vs-players-os.json" --parallel 2 --max-cost 2.0 > "$OUT/top-os-t.txt" 2>&1 &
LABELS="top-sh-t top-sl-t top-sj-t top-os-t"
wait
for l in $LABELS; do echo "== $l"; tail -12 "$OUT/$l.txt"; done
"$PY" "$D/verify_labels.py" $LABELS
echo "finished $(date -u +%FT%TZ)"
