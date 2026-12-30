#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -c 4
#SBATCH --mem=64G
#SBATCH -t 01:00:00
#SBATCH -J bcb-tables
#SBATCH -o replayfull/%x-%j.log
# Free: tries the edited table builders on the cluster. No key anywhere.
set -eu
D=${BCB_WORK}; W=$D/paper-tables; cd "$W"; PY=$D/code24/.venv/bin/python
cp "$D/search/make_tables.py" "$D/search/make_versus_tables.py" results/paper/
"$PY" results/paper/make_tables.py > /dev/null; echo tables built
"$PY" results/paper/make_versus_tables.py > /dev/null; echo versus built
sed -n '/^## Table 1\. /,/^## Table 1b/p' results/paper/tables.md | cut -c1-240
sed -n '/^### Table V1b/,/^## Table V2/p;/^### Table V3b/,/^## Table V4/p;/^### Table V4b/,/^## Repeat/p' results/paper/versus_tables.md | cut -c1-200
md5sum results/paper/tables.md results/paper/versus_tables.md; echo finished
