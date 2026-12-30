#!/bin/bash
# A2 run 2 (plan section 8, step 5; c7i.4xlarge, hard stop 120 minutes). Free: no model, no key.
# The same setup and checks as run 1 (the code check and the Duke count again; the Duke copy check was run 1's), then
# the rest of pass 1, the current-code run (b992566, every machine game; 5.3), the breaks (5.4) and the re-render (5.5).
# Outputs: as run 1, plus pass1-run2.jsonl.xz, current.jsonl.xz, breaks.jsonl, rerender.{json,md}.
. "$(dirname "$0")/job_lib.sh"
start_job run2
step facts machine_facts
must inputs check_inputs
must codes setup_codes
must duke setup_duke
must gitlogs extract_git_logs
must code_check run_code_check
must duke_counts run_duke_counts
step pass1_rest run_pass rest played,also pass1-run2
step current run_pass all current current
step breaks run_breaks
step rerender run_rerender
finish
