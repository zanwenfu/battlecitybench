#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -c 16
#SBATCH --mem=20G
#SBATCH -t 06:00:00
#SBATCH -J bcb-nohints2
#SBATCH -o nohints2/%x-%j.log
# The hint study on the frontier models (user's yes, 2026-11-05 ~1:50 am ET, "as long as it would minimize our cost"):
# Claude Opus 5.5 and gpt-6.1-sol play Table 1 games with prompt 1.2-nohints, with the settings of their v1.2 games. Opus bills
# the Anthropic API (Taste's Anthropic organization, workspace battle-city; never AWS, the user's rule), gpt-6.1-sol the AWS
# credits (errata-bench's Bedrock key) with the rules cached. Every game plays to its end; only the emergency stop stops
# games. The job reads its key file and deletes it at once.
# Run: sbatch nohints2.sbatch BATCH STAGES SEEDS OPUS_SEATS SOL_SEATS OPUS_EST OPUS_STOP SOL_EST SOL_STOP
#        [STAGES2 SEEDS2 SEATS2 OPUS_EST2 OPUS_STOP2 SOL_EST2 SOL_STOP2]  (a second grid, with its own share of the projection)
D=${BCB_WORK}
CODE=$D/code24
B=$1; STAGES=$2; SEEDS=$3; OP=$4; SP=$5; OE=$6; OS=$7; SE=$8; SS=$9
STAGES2=${10:-}; SEEDS2=${11:-}; P2=${12:-}; OE2=${13:-}; OS2=${14:-}; SE2=${15:-}; SS2=${16:-}
KEYS=$D/keys/nohints2-$B.env
trap 'rm -f "$KEYS"' EXIT
trap 'exit 143' TERM INT
set -u
cd "$CODE/python"
unset ANTHROPIC_API_KEY ANTHROPIC_BASE_URL ANTHROPIC_WORKSPACE_ID OPENAI_API_KEY OPENAI_BASE_URL AWS_BEARER_TOKEN_BEDROCK TYPESAFE_API_KEY
while IFS='=' read -r k v; do [ -n "$k" ] && export "$k=$v"; done < "$KEYS"
rm -f "$KEYS"; echo "key file read and removed"
OUT="$D/repo/runs"
PY="$CODE/.venv/bin/python"
C=(--mode turn --decision-ticks 30 --max-seconds 180 --prompt-version 1.2-nohints --out "$OUT")
OPUS=(--provider anthropic --model claude-opus-5-5 --effort medium)
SOL=(--provider openai --model global.openai.gpt-6.1-sol --effort medium --base-url https://bedrock-runtime.us-east-1.amazonaws.com/openai/v1 --api-key-env AWS_BEARER_TOKEN_BEDROCK --max-output-tokens 2048 --cache-rules)
S=("$PY" -u -m battle_city_bench.llm.sweep "${C[@]}")
echo "nohints2-$B: code $(git -C "$CODE" log --oneline -1 | cut -c1-7) on $(hostname), started $(date -u +%FT%TZ)"
if [ -n "$STAGES2" ]; then
  # The second grid is its own sweep (its own label), with its own share of the projection and emergency stop.
  "${S[@]}" "${OPUS[@]}" --label "nf-$B-opus-b" --stages "$STAGES2" --seeds "$SEEDS2" --parallel "$P2" --estimate "$OE2" --hard-max-cost "$OS2" > "$OUT/nf-$B-opus-b.txt" 2>&1 &
  "${S[@]}" "${SOL[@]}" --label "nf-$B-sol-b" --stages "$STAGES2" --seeds "$SEEDS2" --parallel "$P2" --estimate "$SE2" --hard-max-cost "$SS2" > "$OUT/nf-$B-sol-b.txt" 2>&1 &
fi
"${S[@]}" "${OPUS[@]}" --label "nf-$B-opus" --stages "$STAGES" --seeds "$SEEDS" --parallel "$OP" --estimate "$OE" --hard-max-cost "$OS" > "$OUT/nf-$B-opus.txt" 2>&1 &
"${S[@]}" "${SOL[@]}" --label "nf-$B-sol" --stages "$STAGES" --seeds "$SEEDS" --parallel "$SP" --estimate "$SE" --hard-max-cost "$SS" > "$OUT/nf-$B-sol.txt" 2>&1 &
wait
for f in "$OUT"/nf-"$B"-*.txt; do echo "== $(basename "$f")"; grep -E "OVER THE ESTIMATE|STOPPED|games played|wins|kills|answers per game|exited" "$f"; done
"$PY" -c "
import json, glob
from battle_city_bench.llm.replay import verify_log
for m in sorted(glob.glob('$OUT/sweeps/nf-$B-*.json')):
    man = json.load(open(m))
    ps = ['$OUT/' + g['log'] for g in man['games']]
    bad = sum(len(verify_log(p)) for p in ps)
    ends = [json.loads(open(p).read().splitlines()[-1])['result'] for p in ps]
    print(man['label'], len(ps), 'logs; replay problems', bad, '; results', {r: ends.count(r) for r in set(ends)})
"
echo "finished $(date -u +%FT%TZ)"
