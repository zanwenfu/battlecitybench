#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -c 12
#SBATCH --mem=10G
#SBATCH -t 03:00:00
#SBATCH -J bcb-solfull
#SBATCH -o solfull.log
# Item 1-2, gpt-6.1-sol's games after its trial passed (user's yes, 2026-11-04 ~12:15 am ET): the duel (versus-4,
# mirrored rules, variation 6, 180 s, turn mode), gpt-6.1-sol against Haiku 5.5, gpt-6-luna and Jev, and Opus 5.5
# against gpt-6.1-sol, on every map but map 1 (played in the trial), from both sides: 272 games. 23 Sol seats at once
# (about 1.6M of its 2M tokens a minute with the 2,048 output cap reserved), 6 gpt-6-luna seats. Sol and gpt-6-luna
# bill the AWS credits (errata-bench's Bedrock key), Opus and Haiku Taste's Anthropic organization (workspace
# battle-city), Jev the user's TypeSafe credit. Caps sum to $120. The job reads its key file and deletes it at once.
KEYS=${BCB_WORK}/keys/solfull.env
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
"${DUEL[@]}" --stages $REST34 --label top-sh --versus "$D/vs-players-sh.json" --parallel 6 --max-cost 24 > "$OUT/top-sh.txt" 2>&1 &
"${DUEL[@]}" --stages $REST34 --label top-sl --versus "$D/vs-players-sl.json" --parallel 6 --max-cost 24 > "$OUT/top-sl.txt" 2>&1 &
"${DUEL[@]}" --stages $REST34 --label top-sj --versus "$D/vs-players-sj.json" --parallel 3 --max-cost 22 > "$OUT/top-sj.txt" 2>&1 &
"${DUEL[@]}" --stages $REST34 --label top-os --versus "$D/vs-players-os.json" --parallel 8 --max-cost 50 > "$OUT/top-os.txt" 2>&1 &
LABELS="top-sh top-sl top-sj top-os"
wait
for l in $LABELS; do echo "== $l"; tail -12 "$OUT/$l.txt"; done
"$PY" "$D/verify_labels.py" $LABELS
echo "finished $(date -u +%FT%TZ)"
