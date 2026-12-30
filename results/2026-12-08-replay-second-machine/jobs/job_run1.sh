#!/bin/bash
# A2 run 1 (plan section 8, step 4; c7i.4xlarge, hard stop 30 minutes). Free: no model, no key.
# Setup, then the code check (plan section 4), the Duke copy check (5.6) and the Duke turn and checkpoint count (5.2),
# all before any replay; any mismatch stops the run there. Then pass 1 on the 50 games of sample_run1.tsv, with the
# code that played each game (and code24 beside the 1 Nov games). Outputs: machine.txt, timings.tsv, code_check.md,
# code_hashes.tsv, duke_copies.{md,tsv,json}, duke_logs.tsv, duke_counts.tsv, pass1-run1.jsonl.xz, logs/, VERDICT.
. "$(dirname "$0")/job_lib.sh"
start_job run1
step facts machine_facts
must inputs check_inputs
must codes setup_codes
must duke setup_duke
must gitlogs extract_git_logs
must code_check run_code_check
must duke_counts run_duke_counts
must duke_copies run_duke_copies
step pass1_sample run_pass sample played,also pass1-run1
finish
