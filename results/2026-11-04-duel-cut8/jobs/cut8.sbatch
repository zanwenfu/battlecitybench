#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -c 4
#SBATCH --mem=6G
#SBATCH -t 01:30:00
#SBATCH -J bcb-cut8
#SBATCH -o cut8/%x-%j.log
# Re-play the 8 duels a spend cap cut off on 2026-11-04 (user's yes, 2026-11-04 evening: "yes to both"), from the start,
# with the round robin's code 3a2eb34 (code22) and settings. Batch 1: Opus against Haiku, maps 15 and 20 (Opus as P1),
# both on Taste's Anthropic organization (workspace battle-city). Batch 2: Opus against gpt-6.1-sol, maps 8 and 35 from
# both sides, 31 and 33 with Sol as P1; Opus on Taste's organization, Sol on the AWS credits (errata-bench's Bedrock key).
# Every game plays to its end; only the emergency stop stops games. The job reads its key file and deletes it at once.
# Run: sbatch cut8.sbatch 1 2 6 12   then   sbatch cut8.sbatch 2 6 29 70   (batch, games at once, estimate, stop)
D=${BCB_WORK}
CODE=$D/code22
B=$1; PAR=$2; EST=$3; STOP=$4; shift 4
KEYS=$D/keys/cut8-$B.env
trap 'rm -f "$KEYS"' EXIT
trap 'exit 143' TERM INT
set -u
cd "$CODE/python"
unset ANTHROPIC_API_KEY ANTHROPIC_BASE_URL ANTHROPIC_WORKSPACE_ID OPENAI_API_KEY OPENAI_BASE_URL AWS_BEARER_TOKEN_BEDROCK TYPESAFE_API_KEY
[ -f "$KEYS" ] && while IFS='=' read -r k v; do [ -n "$k" ] && export "$k=$v"; done < "$KEYS"
rm -f "$KEYS"; echo "key file read and removed"
PY="$CODE/.venv/bin/python"
echo "cut8-r$B: code $(git -C "$CODE" log --oneline -1 | cut -c1-7) on $(hostname), started $(date -u +%FT%TZ)"
BCB_RUNS=${BCB_RUNS:-$D/repo/runs} "$PY" -u "$D/cut8/replay_duels.py" "cut8-r$B" "$D/cut8/cut8-$B.json" "$PAR" "$EST" "$STOP" "$@" \
  > "$D/cut8/cut8-r$B.txt" 2>&1
tail -2 "$D/cut8/cut8-r$B.txt"
R=${BCB_RUNS:-$D/repo/runs}
"$PY" -c "
import json
from battle_city_bench.llm.replay import verify_log
m = json.load(open('$R/sweeps/cut8-r$B.json'))
ps = ['$R/' + g['log'] for g in m['games']]
ends = [json.loads(open(p).read().splitlines()[-1]) for p in ps]
print(len(ps), 'logs; replay problems', sum(len(verify_log(p)) for p in ps), '; results',
      [(e['stage'], e['result'], e['game_seconds']) for e in ends])
"
echo "finished $(date -u +%FT%TZ)"
