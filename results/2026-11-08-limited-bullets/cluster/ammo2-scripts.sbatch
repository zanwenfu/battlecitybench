#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -c 16
#SBATCH --mem=16G
#SBATCH -t 03:00:00
#SBATCH -J bcb-ammo2
#SBATCH -o ammo/%x-%j.log
# Free: the limited-bullets rule, version 2 (one bullet an answer, prompt 1.2-ammo2), on scripts alone (no model, no key),
# commit ce656c3 (code35): the full Python suite; three scripts x four bullet counts x every map x practice variations 1-3
# (the normal game is unchanged, so the first grid's games stand for it); every game's replay check; and the exact sweep a
# paid batch would run, with the free stand-in, on the 12 core maps x variation 6.
set -u
D=${BCB_WORK}; CODE=$D/code35; P=$D/code24/.venv/bin/python; W=$D/ammo
unset ANTHROPIC_API_KEY OPENAI_API_KEY AWS_BEARER_TOKEN_BEDROCK TYPESAFE_API_KEY ANTHROPIC_BASE_URL META_API_KEY
cd "$CODE/python"; export PYTHONPATH=$PWD
echo "code $(git -C "$CODE" log --oneline -1 | cut -c1-7), server $(sha256sum "$CODE/env/dist/server.mjs" | cut -c1-16), on $(hostname), started $(date -u +%FT%TZ)"
"$P" -m unittest discover -s tests > $W/pytests2.out 2> $W/pytests2.err; echo "python suite exit $?: $(grep -E '^(Ran|OK|FAILED)' $W/pytests2.err | tr '\n' ' ')"
TOOL=$CODE/results/2026-11-08-limited-bullets/tools/play_ammo.py
for ammo in 20 30 45 60; do
  for policy in turret hint-safe thrifty; do
    "$P" "$TOOL" "$CODE/python" "$W/runs2" "$W/per-game/$policy-$ammo-once.jsonl" "$policy" "$ammo-once" 1-3 16 1-35 2>&1 | tail -n 1
  done
done
echo "played $(date -u +%FT%TZ)"
ls $W/runs2/*.jsonl | wc -l
"$P" -m battle_city_bench.llm.replay $W/runs2/*.jsonl > $W/replay2.txt; echo "replay exit code $?"; echo "exact: $(grep -c 'reproduced exactly' $W/replay2.txt)"; echo "not exact: $(grep -vc 'reproduced exactly' $W/replay2.txt)"
mkdir -p $W/dry2
"$P" -m battle_city_bench.llm.sweep --label ammo30once-dry --stages 1,10,12,13,15,17,20,25,28,29,30,34 --seeds 6 \
  --prompt-version 1.2-ammo2 --ammo 30 --dry-run --parallel 4 --out $W/dry2 2>&1 | grep -E "played to the end|sweep "
"$P" -m battle_city_bench.llm.replay $W/dry2/*.jsonl | grep -c "reproduced exactly"
"$P" - "$(ls $W/dry2/*.jsonl | head -1)" <<'PY'
import json, sys
rows = [json.loads(l) for l in open(sys.argv[1]) if l.strip()]
c = rows[0]; t = next(r for r in rows if r["type"] == "turn")
print("practice log:", c.get("prompt_version"), c.get("ammo"), c.get("fire_once"), "| rule in the rules:", "Each answer fires at most one bullet." in c["system"], "| turn shows Bullets left: 30.:", "Bullets left: 30." in t["prompt"])
PY
echo "finished $(date -u +%FT%TZ)"
