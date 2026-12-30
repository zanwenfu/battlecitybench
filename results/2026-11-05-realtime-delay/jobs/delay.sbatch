#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -c 16
#SBATCH --mem=16G
#SBATCH -t 02:00:00
#SBATCH -J bcb-delay
#SBATCH -o rtdelay/%x-%j.log
# Free: scripted players in real time with each answer held back a fixed time. No model and no key anywhere.
# Run: sbatch delay.sbatch "POLICIES" "DELAYS" WORKERS STAGES TAG
D=${BCB_WORK}; CODE=$D/code24; W=$D/rtdelay; POL=$1; DEL=$2; WK=$3; ST=$4; TAG=$5
unset ANTHROPIC_API_KEY ANTHROPIC_BASE_URL ANTHROPIC_WORKSPACE_ID OPENAI_API_KEY OPENAI_BASE_URL AWS_BEARER_TOKEN_BEDROCK TYPESAFE_API_KEY
RUNS=$W/$TAG/logs; OUT=$W/$TAG/per-game.jsonl; mkdir -p "$RUNS"; rm -f "$OUT"
cd "$CODE/python"; PY="$CODE/.venv/bin/python"; TOOL="$CODE/results/2026-11-04-baselines/tools/play_baselines.py"
echo "delay curve $TAG: code $(git -C "$CODE" log --oneline -1 | cut -c1-7) on $(hostname), started $(date -u +%FT%TZ)"
for p in $POL; do for d in $DEL; do "$PY" "$W/delay_curve.py" "$CODE/python" "$TOOL" "$RUNS" "$OUT" "$p" "$d" "$WK" "$ST"; done; done
"$PY" - "$RUNS" <<'PY'
import glob, json, sys
from battle_city_bench.llm.replay import verify_log
paths = sorted(glob.glob(sys.argv[1] + "/*.jsonl"))
bad = sum(len(verify_log(p)) for p in paths)
early = n = 0
for p in paths:
    for line in open(p):
        r = json.loads(line)
        if r.get("type") == "turn" and "asked_tick" in r:
            n += 1
            early += r["decision"]["latency_s"] - (r["tick"] - r["asked_tick"]) / 60 > 0.1
print(len(paths), "logs; replay problems", bad, "; answers", n, "; applied more than 0.1 s before their delay had passed:", early)
PY
echo "finished $(date -u +%FT%TZ)"
