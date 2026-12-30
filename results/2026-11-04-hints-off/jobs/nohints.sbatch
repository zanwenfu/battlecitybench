#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -c 12
#SBATCH --mem=12G
#SBATCH -t 04:00:00
#SBATCH -J bcb-nohints
#SBATCH -o nohints/%x-%j.log
# The hint study (user's yes, 2026-11-04 ~9:40 pm ET): Haiku 5.5 and gpt-6-luna play Table 1 games with prompt
# 1.2-nohints (v1.2 without the engine-computed hints), with the settings of their v1.2 games. Haiku bills Taste's
# Anthropic organization (workspace battle-city), gpt-6-luna the AWS credits (errata-bench's Bedrock key). Every game
# plays to its end; only the emergency stop stops games. The job reads its key file and deletes it at once.
# Run: sbatch nohints.sbatch BATCH STAGES SEEDS PARALLEL HAIKU_EST HAIKU_STOP LUNA_EST LUNA_STOP [STAGES2 SEEDS2]
D=${BCB_WORK}
CODE=$D/code23
B=$1; STAGES=$2; SEEDS=$3; PAR=$4; HE=$5; HS=$6; LE=$7; LS=$8; STAGES2=${9:-}; SEEDS2=${10:-}
KEYS=$D/keys/nohints-$B.env
trap 'rm -f "$KEYS"' EXIT
trap 'exit 143' TERM INT
set -u
cd "$CODE/python"
unset ANTHROPIC_API_KEY ANTHROPIC_BASE_URL ANTHROPIC_WORKSPACE_ID OPENAI_API_KEY OPENAI_BASE_URL AWS_BEARER_TOKEN_BEDROCK TYPESAFE_API_KEY
while IFS='=' read -r k v; do [ -n "$k" ] && export "$k=$v"; done < "$KEYS"
rm -f "$KEYS"; echo "key file read and removed"
OUT="$D/repo/runs"
PY="$CODE/.venv/bin/python"
S=("$PY" -u -m battle_city_bench.llm.sweep --mode turn --decision-ticks 30 --max-seconds 180 --prompt-version 1.2-nohints --out "$OUT")
HAIKU=(--provider anthropic --model claude-haiku-5-5 --effort medium)
LUNA=(--provider openai --model global.openai.gpt-6-luna --effort medium --base-url https://bedrock-runtime.us-east-1.amazonaws.com/openai/v1 --api-key-env AWS_BEARER_TOKEN_BEDROCK --max-output-tokens 4096)
echo "nohints-$B: code $(git -C "$CODE" log --oneline -1 | cut -c1-7) on $(hostname), started $(date -u +%FT%TZ)"
"${S[@]}" "${HAIKU[@]}" --label "nh-$B-haiku" --stages "$STAGES" --seeds "$SEEDS" --parallel "$PAR" --estimate "$HE" --hard-max-cost "$HS" > "$OUT/nh-$B-haiku.txt" 2>&1 &
"${S[@]}" "${LUNA[@]}" --label "nh-$B-luna" --stages "$STAGES" --seeds "$SEEDS" --parallel "$PAR" --estimate "$LE" --hard-max-cost "$LS" > "$OUT/nh-$B-luna.txt" 2>&1 &
if [ -n "$STAGES2" ]; then
  "${S[@]}" "${HAIKU[@]}" --label "nh-$B-haiku-b" --stages "$STAGES2" --seeds "$SEEDS2" --parallel "$PAR" --estimate "$HE" --hard-max-cost "$HS" > "$OUT/nh-$B-haiku-b.txt" 2>&1 &
  "${S[@]}" "${LUNA[@]}" --label "nh-$B-luna-b" --stages "$STAGES2" --seeds "$SEEDS2" --parallel "$PAR" --estimate "$LE" --hard-max-cost "$LS" > "$OUT/nh-$B-luna-b.txt" 2>&1 &
fi
wait
for f in "$OUT"/nh-"$B"-*.txt; do echo "== $(basename "$f")"; grep -E "OVER THE ESTIMATE|STOPPED|games played|wins|kills|answers per game|exited" "$f"; done
"$PY" -c "
import json, glob
from battle_city_bench.llm.replay import verify_log
for m in sorted(glob.glob('$OUT/sweeps/nh-$B-*.json')):
    man = json.load(open(m))
    ps = ['$OUT/' + g['log'] for g in man['games']]
    bad = sum(len(verify_log(p)) for p in ps)
    ends = [json.loads(open(p).read().splitlines()[-1])['result'] for p in ps]
    print(man['label'], len(ps), 'logs; replay problems', bad, '; results', {r: ends.count(r) for r in set(ends)})
"
echo "finished $(date -u +%FT%TZ)"
