#!/bin/bash
# The Battle City knowledge quiz (user's yes, 2026-11-04 evening; under $1). Claude models bill Taste's Anthropic
# organization (workspace battle-city), gpt-6.1-sol, gpt-6-luna and GLM 5 the AWS credits (errata-bench's Bedrock key).
# Reads its key file and deletes it at once. Run on a compute node: bash quiz.sh LABEL PLAYERS.json REPEATS
D=${BCB_WORK}
CODE=$D/code22
LABEL=$1; PLAYERS=$2; REPEATS=$3
KEYS=$D/keys/quiz-$LABEL.env
trap 'rm -f "$KEYS"' EXIT
set -u
cd "$CODE/python"
unset ANTHROPIC_API_KEY ANTHROPIC_BASE_URL ANTHROPIC_WORKSPACE_ID OPENAI_API_KEY OPENAI_BASE_URL AWS_BEARER_TOKEN_BEDROCK TYPESAFE_API_KEY
while IFS='=' read -r k v; do [ -n "$k" ] && export "$k=$v"; done < "$KEYS"
rm -f "$KEYS"; echo "key file read and removed"
echo "quiz-$LABEL: code $(git -C "$CODE" log --oneline -1 | cut -c1-7) on $(hostname), started $(date -u +%FT%TZ)"
"$CODE/.venv/bin/python" -u "$D/quiz/quiz.py" ask "$PLAYERS" "$D/quiz/quiz-$LABEL.jsonl" "$REPEATS" 2>&1 | grep -v RuntimeWarning
"$CODE/.venv/bin/python" -u "$D/quiz/quiz.py" grade "$D/quiz/quiz-$LABEL.jsonl" "$D/quiz/grades-$LABEL.json" 2>&1 | grep -v RuntimeWarning
echo "finished $(date -u +%FT%TZ)"
