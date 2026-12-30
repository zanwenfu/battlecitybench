#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -c 16
#SBATCH --mem=16G
#SBATCH -t 01:30:00
#SBATCH -J bcb-replay-newer
#SBATCH -o replay-newer/%x-%j.log
# Free: replays every game in manifest.json (the games the 5-6 Nov passes did not cover) and hashes the whole state after
# every step, on commit ce656c3 (code35). No model and no key. Run twice, on two different machines:
#   sbatch [--nodelist=X | --exclude=X] replay_newer.sbatch TAG [break]
# "break" also runs the broken-on-purpose check on one game of each set.
set -u
D=${BCB_WORK}; W=$D/replay-newer; TAG=$1; CODE=$D/code35; P=$D/code24/.venv/bin/python
unset ANTHROPIC_API_KEY OPENAI_API_KEY AWS_BEARER_TOKEN_BEDROCK TYPESAFE_API_KEY ANTHROPIC_BASE_URL META_API_KEY
TMP=$W/tmp-$TAG; rm -rf "$TMP"; mkdir -p "$TMP"
cd "$CODE/python"; export PYTHONPATH=$PWD
echo "$TAG on $(hostname) ($(grep -m1 'model name' /proc/cpuinfo | cut -d: -f2 | xargs)), code $(git -C "$CODE" log --oneline -1 | cut -c1-7), server $(sha256sum "$CODE/env/dist/server.mjs" | cut -c1-16), $("$P" --version), node $(node --version), started $(date -u +%FT%TZ)"
"$P" -c "import battle_city_bench.llm.replay as r; print('replay module:', r.__file__)"
"$P" "$W/tools/full_state.py" "$W/manifest.json" "$W/inputs" "$TMP" "$W/$TAG.jsonl" 16
echo "hashed $(date -u +%FT%TZ)"
if [ "${2:-}" = break ]; then "$P" "$W/tools/break_check.py" "$W/manifest.json" "$W/inputs" "$TMP/break" "$W/break-$TAG.md" | tail -n 2; fi
rm -rf "$TMP"; echo "finished $(date -u +%FT%TZ)"
