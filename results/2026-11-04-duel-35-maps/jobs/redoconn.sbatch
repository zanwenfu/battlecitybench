#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -c 2
#SBATCH --mem=3G
#SBATCH -t 00:45:00
#SBATCH -J bcb-redoconn
#SBATCH -o redoconn.log
# Re-play 2 games of top-sl that ended before their first turn on a Bedrock connection error (gpt-6-luna against
# gpt-6.1-sol, maps 23 and 24, gpt-6-luna as P1): the same game, versus-4, mirrored rules (part of items 1-2, user's yes
# 2026-11-04 ~12:15 am ET). Both bill the AWS credits (errata-bench's Bedrock key). Cap $1. The job reads its key file
# and deletes it at once.
D=${BCB_WORK}
CODE=$D/code22
KEYS=$D/keys/redoconn.env
trap 'rm -f "$KEYS"' EXIT
trap 'exit 143' TERM INT
set -u
cd "$CODE/python"
unset ANTHROPIC_API_KEY ANTHROPIC_BASE_URL ANTHROPIC_WORKSPACE_ID OPENAI_API_KEY OPENAI_BASE_URL AWS_BEARER_TOKEN_BEDROCK TYPESAFE_API_KEY
while IFS='=' read -r k v; do [ -n "$k" ] && export "$k=$v"; done < "$KEYS"
rm -f "$KEYS"; echo "key file read and removed"
PY="$CODE/.venv/bin/python"
echo "code $(git -C "$CODE" log --oneline -1 | cut -c1-7) on $(hostname), started $(date -u +%FT%TZ)"
"$PY" -u "$D/scripted_duels.py" redo top-sl-r "$D/redo-conn.json" 2 1 > "$D/repo/runs/top-sl-r.txt" 2>&1
tail -3 "$D/repo/runs/top-sl-r.txt"
"$PY" "$D/verify_labels.py" top-sl-r
echo "finished $(date -u +%FT%TZ)"
