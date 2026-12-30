#!/bin/bash
# Runs the parity check on every chosen old game, one at a time, niced, with no keys in the environment.
# Usage: run_all.sh            (the real check)
#        PARITY_PERTURB=prompt run_all.sh   or   PARITY_PERTURB=setting run_all.sh   (negative controls)
set -u
S=$(cd "$(dirname "$0")" && pwd); OUT=${PARITY_OUT:-/tmp/parity}
R=$(cd "$S/../../.." && pwd)
D=$R/2026-11-04-duel-35-maps/logs
N=$R/2026-11-06-new-rules/logs-paid-sample
A=$R/2026-11-08-limited-bullets/logs-paid-once
TAG=${PARITY_PERTURB:-real}
run() {  # kind source name
  env -u ANTHROPIC_API_KEY -u AWS_BEARER_TOKEN_BEDROCK -u TYPESAFE_API_KEY -u OPENAI_API_KEY -u META_API_KEY \
      -u ANTHROPIC_AUTH_TOKEN -u ANTHROPIC_BASE_URL PYTHONPATH=$R/../python \
      nice -n 10 $R/../.venv/bin/python "$S/parity.py" "$1" "$2" "$OUT/out-$TAG/$3"
}
run versus "$D/duel-sol.tar.xz::20261104T061145Z_top-os_opus_vs_sol_stage33_seed6.jsonl" duel-opus-vs-sol-stage33
run versus "$D/duel-cheap-27-maps.tar.xz::20261104T060819Z_d35-hj_haiku_vs_jev_stage18_seed6.jsonl" duel-haiku-vs-jev-stage18
run versus "$D/duel-cheap-27-maps.tar.xz::20261104T060819Z_d35-hl_luna_vs_haiku_stage7_seed6.jsonl" duel-luna-vs-haiku-stage7
run arena "$N/20261107T075157Z_paid6-rule2_stage13_seed6_r3_s0.jsonl" rule2-paid6-stage13
run arena "$N/20261108T050152Z_paid11-rule2_stage28_seed6_r1_s0.jsonl" rule2-paid11-stage28
run arena "$N/20261107T060430Z_paid3-rule1-05s_stage1_seed6_r0_s0.jsonl" rule1-paid3-05s-stage1
run arena "$N/20261108T000933Z_paid8-rule1-weak_stage10_seed6_r1_s0.jsonl" rule1-paid8-stage10
run solo "$A/20261108T225627Z_s-opus-am_anthropic-claude-opus-5-5_turn_stage1_seed6.jsonl" ammo2-opus-stage1
