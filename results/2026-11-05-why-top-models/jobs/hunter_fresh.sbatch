#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -c 16
#SBATCH --mem=16G
#SBATCH -t 01:00:00
#SBATCH -J bcb-hunter-fresh
#SBATCH -o whytop/%x-%j.log
# Free: the hunting script and the careful script on variations no player has been read on (20-25), every map. No model, no key.
D=${BCB_WORK}; W=$D/whytop; cd "$D/code24/python"
unset ANTHROPIC_API_KEY OPENAI_API_KEY AWS_BEARER_TOKEN_BEDROCK TYPESAFE_API_KEY
PY=$D/code24/.venv/bin/python; T=$D/code24/results/2026-11-04-baselines/tools
"$PY" "$W/hunter.py" "$D/code24/python" "$T" "$W/runs-fresh" "$W/fresh-hunt.jsonl" hunt 20-25 16
"$PY" "$T/play_baselines.py" "$D/code24/python" "$W/runs-fresh" "$W/fresh-hint-safe.jsonl" hint-safe 20-25 16
"$PY" - "$W/fresh-hunt.jsonl" "$W/fresh-hint-safe.jsonl" "$D/code24/results/2026-11-04-hints-off/tools" <<'PYEOF'
import collections, json, sys
sys.path.insert(0, sys.argv[3])
from compare import boot, sign_flip
a, b = ([json.loads(x) for x in open(f)] for f in sys.argv[1:3])
B = {(g["stage"], g["seed"]): g for g in b}
print(len(a), "games each")
for field, val in (("wins", lambda g: float(g["result"] == "won")), ("kills", lambda g: float(g["kills"])), ("eagle lost", lambda g: float(g["result"] == "eagle")), ("lives lost", lambda g: float(g["lives_lost"]))):
    by = collections.defaultdict(list)
    for g in a:
        by[g["stage"]].append(val(g) - val(B[(g["stage"], g["seed"])]))
    lo, hi = boot(by)
    print(f"{field}: hunt {sum(map(val, a)) / len(a):.3f}, careful {sum(map(val, b)) / len(b):.3f}, difference {sum(map(sum, by.values())) / len(a):+.3f} (95% by map {lo:+.3f} to {hi:+.3f}), sign-flip p {sign_flip([sum(v) for v in by.values()]):.4f}")
PYEOF
echo "finished $(date -u +%FT%TZ)"
