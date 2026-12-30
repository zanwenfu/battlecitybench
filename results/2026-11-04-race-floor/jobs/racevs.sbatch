#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -c 8
#SBATCH --mem=8G
#SBATCH -t 01:00:00
#SBATCH -J bcb-racevs
#SBATCH -o racevs/%x-%j.log
# The power-up race: Haiku 5.5 and gpt-6-luna against the text-following script, both sides, on the race games of
# Table V4 (user's yes, 2026-11-04 ~6:15 pm ET: "yes you can run the race against the script"). Code 3a2eb34 (code22),
# the code those race games were played with. Haiku bills Taste's Anthropic organization (workspace battle-city),
# gpt-6-luna the AWS credits (errata-bench's Bedrock key). Every game plays to its end; the emergency stop is twice the
# estimate. The job reads its key file and deletes it at once.
# Run: sbatch racevs.sbatch sample 15 6 4 0.26   then   sbatch racevs.sbatch full 1,3-4,8,12,15,22,34 6-7 PAR 3.86 --skip 15:6
D=${BCB_WORK}
CODE=$D/code22
B=$1; shift
KEYS=$D/keys/racevs-$B.env
trap 'rm -f "$KEYS"' EXIT
trap 'exit 143' TERM INT
set -u
cd "$CODE/python"
unset ANTHROPIC_API_KEY ANTHROPIC_BASE_URL ANTHROPIC_WORKSPACE_ID OPENAI_API_KEY OPENAI_BASE_URL AWS_BEARER_TOKEN_BEDROCK TYPESAFE_API_KEY
while IFS='=' read -r k v; do [ -n "$k" ] && export "$k=$v"; done < "$KEYS"
rm -f "$KEYS"; echo "key file read and removed"
PY="$CODE/.venv/bin/python"
echo "racevs-$B: code $(git -C "$CODE" log --oneline -1 | cut -c1-7) on $(hostname), started $(date -u +%FT%TZ)"
BCB_RUNS=$D/repo/runs "$PY" -u "$D/racevs/race_vs_script.py" "racevs-$B" "$D/racevs/players.json" "$@" > "$D/racevs/racevs-$B.txt" 2>&1
tail -2 "$D/racevs/racevs-$B.txt"
"$PY" -c "
import glob, json
from battle_city_bench.llm.replay import verify_log
m = json.load(open('$D/repo/runs/sweeps/racevs-$B.json'))
ps = ['$D/repo/runs/' + g['log'] for g in m['games']]
bad = {p: verify_log(p) for p in ps}
ends = [json.loads(open(p).read().splitlines()[-1]).get('result') for p in ps]
print(len(ps), 'logs; replay problems', sum(len(v) for v in bad.values()), '; results', {r: ends.count(r) for r in set(ends)})
"
echo "finished $(date -u +%FT%TZ)"
