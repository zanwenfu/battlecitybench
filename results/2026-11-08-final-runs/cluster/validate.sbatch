#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -c 16
#SBATCH --mem=32G
#SBATCH -t 01:00:00
#SBATCH -J bcb-validate
#SBATCH -o final/validate/%x-%j.log
# Free (no model, no key): the validator of the earlier runs ($D/validate4.py: every game in a sweep manifest exists, matches
# the manifest's settings, has a summary that agrees with its turn records, and replays exactly), with the replay code of
# code40 and its output named validation.json, on every game of the two runs of 8 Nov evening: the two questions (q12/paid,
# paid2, paid3) and the final runs (final/paid). So the paper's tables can use them.
set -u
D=${BCB_WORK}; PY=$D/code24/.venv/bin/python; V=$D/final/validate/validate_final.py
unset ANTHROPIC_API_KEY AWS_BEARER_TOKEN_BEDROCK TYPESAFE_API_KEY
sed -e "s#${BCB_WORK}/code15/python#$D/code40/python#" -e "s#validation-20261102h.json#validation.json#" \
  "$D/validate4.py" > "$V"
grep -c "code40/python" "$V"
for R in "$D/q12/paid" "$D/q12/paid2" "$D/q12/paid3" "$D/final/paid"; do
  echo "== $R"
  "$PY" "$V" "$R" $(ls "$R/sweeps" | sed "s/\.json$//") | tail -n 25
done
echo "finished $(date -u +%FT%TZ)"
