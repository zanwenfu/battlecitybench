#!/bin/bash
# A2 run 3 (plan section 8, step 6, and Amendment 1: c7g.4xlarge, Arm, another zone; hard stop 90 minutes). Free.
# The same setup and checks; the code check compares every engine bundle built here with the laptop's build of the same
# commit, so a bundle that is not byte-identical on Arm stops the run before any replay (Amendment 1). Then pass 2 only:
# every machine game with the code that played it (and code24 beside the 1 Nov games).
# Outputs: as run 1 without the Duke copy check, plus pass2.jsonl.xz.
. "$(dirname "$0")/job_lib.sh"
start_job run3
step facts machine_facts
must inputs check_inputs
must codes setup_codes
must duke setup_duke
must gitlogs extract_git_logs
must code_check run_code_check
must duke_counts run_duke_counts
step pass2 run_pass all played,also pass2
finish
