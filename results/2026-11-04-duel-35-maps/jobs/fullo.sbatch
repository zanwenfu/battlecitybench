#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -c 12
#SBATCH --mem=14G
#SBATCH -t 03:00:00
#SBATCH -J bcb-fullo
#SBATCH -o fullo.log
# Items 1-2 (user's yes, 2026-11-04 ~12:15 am ET, "yes to items 1-4, and make sure you maximize the speed and minimize
# our cost"): the duel (versus-4, mirrored rules, variation 6, 180 s, turn mode) with Claude Opus 5.5 against Haiku 5.5,
# gpt-6-luna and Jev on every map but map 1 (played in the trial), from both sides: 204 games. 61 Opus seats at once
# (Taste's org: 5M input, 1M output tokens a minute), 16 gpt-6-luna seats. Opus and Haiku bill Taste's Anthropic
# organization (workspace battle-city), gpt-6-luna the AWS credits (errata-bench's Bedrock key), Jev the user's TypeSafe
# credit. Caps sum to $90. The job reads its key file and deletes it at once.
KEYS=${BCB_WORK}/keys/fullo.env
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
"${DUEL[@]}" --stages $REST34 --label top-oh --versus "$D/vs-players-oh.json" --parallel 25 --max-cost 30 > "$OUT/top-oh.txt" 2>&1 &
"${DUEL[@]}" --stages $REST34 --label top-ol --versus "$D/vs-players-ol.json" --parallel 16 --max-cost 30 > "$OUT/top-ol.txt" 2>&1 &
"${DUEL[@]}" --stages $REST34 --label top-oj --versus "$D/vs-players-oj.json" --parallel 20 --max-cost 30 > "$OUT/top-oj.txt" 2>&1 &
LABELS="top-oh top-ol top-oj"
wait
for l in $LABELS; do echo "== $l"; tail -12 "$OUT/$l.txt"; done
"$PY" "$D/verify_labels.py" $LABELS
echo "finished $(date -u +%FT%TZ)"
