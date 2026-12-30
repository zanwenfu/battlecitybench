#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -c 12
#SBATCH --mem=10G
#SBATCH -t 03:00:00
#SBATCH -J bcb-hintvs
#SBATCH -o hintvs.log
# Item 4b (user's yes, 2026-11-04 ~12:15 am ET): the hint-following scripted tank (follows the versus-4 eagle hints
# literally) against the models, duel, mirrored rules, variation 6, 180 s, from both sides: Haiku 5.5, Jev and
# gpt-6-luna on all 35 maps (210 games), Opus 5.5 and gpt-6.1-sol on maps 1, 3, 4, 8, 12, 15, 22, 34 (32 games). Do the
# hints alone win the duel? Haiku and Opus bill Taste's Anthropic organization (workspace battle-city), gpt-6-luna and
# Sol the AWS credits (errata-bench's Bedrock key), Jev the user's TypeSafe credit. Caps sum to $16. The job reads its
# key file and deletes it at once.
D=${BCB_WORK}
CODE=$D/code22
KEYS=$D/keys/hintvs.env
trap 'rm -f "$KEYS"' EXIT
trap 'exit 143' TERM INT
set -u
cd "$CODE/python"
unset ANTHROPIC_API_KEY ANTHROPIC_BASE_URL ANTHROPIC_WORKSPACE_ID OPENAI_API_KEY OPENAI_BASE_URL AWS_BEARER_TOKEN_BEDROCK TYPESAFE_API_KEY
while IFS='=' read -r k v; do [ -n "$k" ] && export "$k=$v"; done < "$KEYS"
rm -f "$KEYS"; echo "key file read and removed"
OUT="$D/repo/runs"
PY="$CODE/.venv/bin/python"
H=("$PY" -u "$D/scripted_duels.py" vs)
echo "code $(git -C "$CODE" log --oneline -1 | cut -c1-7) on $(hostname), started $(date -u +%FT%TZ)"
"${H[@]}" hf-h "$D/vs-players-h.json" 1-35 6 16 3 > "$OUT/hf-h.txt" 2>&1 &
"${H[@]}" hf-j "$D/vs-players-j.json" 1-35 6 16 2 > "$OUT/hf-j.txt" 2>&1 &
wait
"${H[@]}" hf-l "$D/vs-players-luna.json" 1-35 6 10 3 > "$OUT/hf-l.txt" 2>&1 &
"${H[@]}" hf-o "$D/vs-players-o.json" 1,3,4,8,12,15,22,34 6 8 6 > "$OUT/hf-o.txt" 2>&1 &
"${H[@]}" hf-s "$D/vs-players-s.json" 1,3,4,8,12,15,22,34 6 4 2 > "$OUT/hf-s.txt" 2>&1 &
wait
LABELS="hf-h hf-j hf-l hf-o hf-s"
for l in $LABELS; do echo "== $l"; tail -1 "$OUT/$l.txt"; done
"$PY" "$D/verify_labels.py" $LABELS
echo "finished $(date -u +%FT%TZ)"
