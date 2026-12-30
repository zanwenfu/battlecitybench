"""Run the registered test report (results/2026-12-07-partial-view/tools/pv_report.py) unchanged, with its log-by-log
helper paced for the shared laptop (paced.py: chunks well under 2 minutes, a load and memory check before each, a 15 s
pause between). Same arguments as pv_report.py; same output. Also writes the pacing record beside the JSON.

usage: python3 -I -B pv_report_paced.py --runs RUNS --donors PRACTICE_RUNS --view 8 --code PYTHON --verify --json OUT
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import paced  # noqa: E402

paced.install()
import pv_report  # noqa: E402

if __name__ == "__main__":
    code = pv_report.main(sys.argv[1:])
    if "--json" in sys.argv:
        out = Path(sys.argv[sys.argv.index("--json") + 1])
        out.with_name(out.stem + "_pacing.json").write_text(json.dumps(paced.LOG, indent=1) + "\n")
    sys.exit(code)
