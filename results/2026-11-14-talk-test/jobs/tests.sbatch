#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -c 4
#SBATCH --mem 8G
#SBATCH -t 15
#SBATCH -J bcb-talktests
#SBATCH -o logs/tests-%j.log
cd ${BCB_WORK}/talk-2026-11-14/python
${BCB_WORK}/repo/.venv/bin/python -m unittest discover -s tests > ../logs/tests-full-$SLURM_JOB_ID.txt 2>&1; tail -6 ../logs/tests-full-$SLURM_JOB_ID.txt
