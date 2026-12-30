#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -c 16
#SBATCH --mem=12G
#SBATCH -t 40
#SBATCH -J bcb-heed78
#SBATCH -o logs/heed78-%j.log
# Free: the heeding script team on variations 7-8 (plan: research_notes/haiku_team_power_plan_2026-11-15.md). No model.
# The same code folder as its variation-6 games of 14 Nov.
unset ANTHROPIC_API_KEY OPENAI_API_KEY AWS_BEARER_TOKEN_BEDROCK TYPESAFE_API_KEY CLAUDE_CODE_OAUTH_TOKEN
cd ${BCB_WORK}/model-vs-script-2026-11-14
export BATTLE_CITY_SERVER=$PWD/env/dist/server.mjs
PY=${BCB_WORK}/repo/.venv/bin/python
date
rm -rf team_runs_heed78
$PY -I results/2026-11-15-haiku-team-power/tools/heed_pairs.py $PWD/python team_runs_heed78 results/2026-11-15-haiku-team-power/outputs/heed78.jsonl 7,8 16
echo "games exit $?"
$PY -I - <<'PYEOF'
import glob, sys
sys.path.insert(0, "python")
from battle_city_bench.llm.replay import verify_log
files = sorted(glob.glob("team_runs_heed78/*.jsonl"))
bad = [f for f in files if verify_log(f)]
print(f"replay: {len(files)} games, {len(files) - len(bad)} exact, problems in {bad}")
PYEOF
echo "replay exit $?"
date
