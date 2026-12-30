#!/bin/bash
#SBATCH -p PARTITION
#SBATCH -c 4
#SBATCH --mem=8G
#SBATCH -t 00:30:00
#SBATCH -J bcb-advtests
#SBATCH -o advice/%x-%j.log
cd ${BCB_WORK}/code25/python
unset ANTHROPIC_API_KEY ANTHROPIC_BASE_URL OPENAI_API_KEY OPENAI_BASE_URL AWS_BEARER_TOKEN_BEDROCK TYPESAFE_API_KEY
${BCB_WORK}/code24/.venv/bin/python -m unittest discover -s tests 2>&1 | tail -25
echo finished
