#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -c 8
#SBATCH --mem=16G
#SBATCH -t 01:00:00
#SBATCH -J bcb-duelcheck
#SBATCH -o duelcheck/%x-%j.log
# Free: the 1,470 eagle duels replayed with the original power-up order and with fair pickups. No model, no key.
set -euo pipefail
unset ANTHROPIC_API_KEY OPENAI_API_KEY AWS_BEARER_TOKEN_BEDROCK TYPESAFE_API_KEY META_API_KEY || true
D=${BCB_WORK}; W=$D/duelcheck; cd "$W"
rm -rf repo; git clone -q "$D/checks/all-2026-11-09.bundle" repo; cd repo
git fetch -q "$W/duel-7e6fefd.bundle" master:duel; git checkout -q duel
test "$(git rev-parse --short HEAD)" = 7e6fefd
mkdir -p env/dist; cp "$D/code42/env/dist/server.mjs" env/dist/
test "$(sha256sum env/dist/server.mjs | cut -d' ' -f1)" = 4596c5aca704455d07efe12d0463be7c17986ff2fec3b543a666d896948f08f5
node --version; "$D/code24/.venv/bin/python" --version
"$D/code24/.venv/bin/python" results/2026-11-10-duel-replay/tools/duel_fair_check.py 8
ls -la results/2026-11-10-duel-replay/outputs/
echo finished
