#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -c 2
#SBATCH --mem=3G
#SBATCH -t 00:45:00
#SBATCH -J bcb-redojev
#SBATCH -o redojev-%x-%j.log
# Re-play the 59 games that ended when Jev's TypeSafe credit ran out (API error 402) on 2026-11-04 ~1:17 am ET, the same
# games (versus-4, mirrored rules, variation 6), after the user's top-up and OK ("done", ~2:20 am ET). In batches: B=1 (2
# games) first, read, then B=2 (57). Sol and gpt-6-luna bill the AWS credits (errata-bench's Bedrock key), Opus Taste's
# Anthropic organization (workspace battle-city), Jev the user's TypeSafe credit. The job reads its key file and deletes
# it at once. Run: sbatch --export=ALL,B=1,PAR=2,CAP=1 redojev.sbatch
D=${BCB_WORK}
CODE=$D/code22
KEYS=$D/keys/redojev-$B.env
trap 'rm -f "$KEYS"' EXIT
trap 'exit 143' TERM INT
set -u
cd "$CODE/python"
unset ANTHROPIC_API_KEY ANTHROPIC_BASE_URL ANTHROPIC_WORKSPACE_ID OPENAI_API_KEY OPENAI_BASE_URL AWS_BEARER_TOKEN_BEDROCK TYPESAFE_API_KEY
while IFS='=' read -r k v; do [ -n "$k" ] && export "$k=$v"; done < "$KEYS"
rm -f "$KEYS"; echo "key file read and removed"
PY="$CODE/.venv/bin/python"
echo "code $(git -C "$CODE" log --oneline -1 | cut -c1-7) on $(hostname), started $(date -u +%FT%TZ)"
"$PY" -u "$D/scripted_duels.py" redo jev-r$B "$D/redo-jev-$B.json" $PAR $CAP > "$D/repo/runs/jev-r$B.txt" 2>&1
tail -3 "$D/repo/runs/jev-r$B.txt"
"$PY" "$D/verify_labels.py" jev-r$B
echo "finished $(date -u +%FT%TZ)"
