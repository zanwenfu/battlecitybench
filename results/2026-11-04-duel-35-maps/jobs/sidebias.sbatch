#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -c 16
#SBATCH --mem=12G
#SBATCH -t 03:00:00
#SBATCH -J bcb-sidebias
#SBATCH -o sidebias.log
# Item 4a, the side-bias test (user's yes, 2026-11-04 ~12:15 am ET; no model, no cost): a scripted tank plays itself,
# both sides the same policy and the same random stream, on all 35 maps, under the engine's rules and under the
# mirrored versus rules. Policies: hint (follows the versus-4 eagle hints; variation 6), noisy (30% random answers;
# variations 1-10) and wild (60% random; variations 1-10). 1,470 games.
D=${BCB_WORK}
CODE=$D/code22
set -u
cd "$CODE/python"
PY="$CODE/.venv/bin/python"
echo "code $(git -C "$CODE" log --oneline -1 | cut -c1-7) on $(hostname), started $(date -u +%FT%TZ)"
for rules in engine mirrored; do
  "$PY" -u "$D/scripted_duels.py" bias sb-$rules-hint hint $rules 1-35 6 16 > "$D/repo/runs/sb-$rules-hint.txt" 2>&1
  "$PY" -u "$D/scripted_duels.py" bias sb-$rules-noisy noisy $rules 1-35 1-10 16 > "$D/repo/runs/sb-$rules-noisy.txt" 2>&1
  "$PY" -u "$D/scripted_duels.py" bias sb-$rules-wild wild $rules 1-35 1-10 16 > "$D/repo/runs/sb-$rules-wild.txt" 2>&1
done
for f in $D/repo/runs/sb-*.txt; do echo "== $f"; tail -1 "$f"; done
"$PY" "$D/verify_labels.py" sb-engine-hint sb-engine-noisy sb-engine-wild sb-mirrored-hint sb-mirrored-noisy sb-mirrored-wild
echo "finished $(date -u +%FT%TZ)"
