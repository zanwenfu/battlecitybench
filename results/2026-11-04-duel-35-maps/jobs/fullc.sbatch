#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -c 12
#SBATCH --mem=12G
#SBATCH -t 03:00:00
#SBATCH -J bcb-fullc
#SBATCH -o fullc.log
# Items 2-3 (user's yes, 2026-11-04 ~12:15 am ET): the duel (versus-4, mirrored rules, variation 6, 180 s, turn mode)
# among Haiku 5.5, gpt-6-luna and Jev on the 27 maps not yet played (162 games), and the hint test on the same 27 maps:
# Haiku against gpt-6-luna with prompt versus-2 and the mirrored rules (54 games; their versus-4 games are in d35-hl).
# 36 gpt-6-luna seats at once. Haiku bills Taste's Anthropic organization (workspace battle-city), gpt-6-luna the AWS
# credits (errata-bench's Bedrock key), Jev the user's TypeSafe credit. Caps sum to $16. The job reads its key file
# and deletes it at once.
KEYS=${BCB_WORK}/keys/fullc.env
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
"${DUEL[@]}" --stages $NEW27 --label d35-hl --versus "$D/vs-players-hl.json" --parallel 12 --max-cost 3 > "$OUT/d35-hl.txt" 2>&1 &
"${DUEL[@]}" --stages $NEW27 --label d35-lj --versus "$D/vs-players-lj.json" --parallel 12 --max-cost 3 > "$OUT/d35-lj.txt" 2>&1 &
"${DUEL[@]}" --stages $NEW27 --label d35-hj --versus "$D/vs-players-hj.json" --parallel 16 --max-cost 2 > "$OUT/d35-hj.txt" 2>&1 &
"$PY" -u -m battle_city_bench.llm.sweep --versus-prompt versus-2 --mirrored --seeds 6 --decision-ticks 30 --max-seconds 180 --out "$OUT" --stages $NEW27 --label v2n-hl --versus "$D/vs-players-hl.json" --parallel 12 --max-cost 8 > "$OUT/v2n-hl.txt" 2>&1 &
LABELS="d35-hl d35-lj d35-hj v2n-hl"
wait
for l in $LABELS; do echo "== $l"; tail -12 "$OUT/$l.txt"; done
"$PY" "$D/verify_labels.py" $LABELS
echo "finished $(date -u +%FT%TZ)"
