"""Laptop driver for the exploratory reader variants of pv_variants.py at R = 8 on the practice variations 1-3: one batch
of 35 games at a time, the same load check and 20 s pause as pv_drive.py. Free: scripted players only.

usage: python3 -I -B pv_drive_variants.py VARIANT:CHANNEL [VARIANT:CHANNEL ...]
"""
import json
import subprocess
import sys
import time
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import pv_drive as D  # noqa: E402

LOG = D.OUT / "outputs/variants_batch_log.jsonl"


def main() -> int:
    n = sum(1 for _ in LOG.open()) + 1 if LOG.exists() else 1
    for arm in sys.argv[1:]:
        variant, channel = arm.split(":")
        for v in (1, 2, 3):
            tag = f"x{n:03d}_{variant}-{channel}_r8_v{v}_m1-35"
            cmd = ["nice", "-n", "10", "python3", "-I", "-B", str(D.OUT / "tools" / "pv_variants.py"), "--variant", variant,
                   "--channel", channel, "--runs", str(D.OUT / "runs_variants"), "--out",
                   str(D.OUT / "rows_variants" / f"{tag}.jsonl"), "--variations", str(v), "--maps", "1-35"]
            load1, free = D.wait_for_room()
            start, t0 = D.now_et(), time.time()
            p = subprocess.run(cmd, capture_output=True, text=True, cwd=D.REPO)
            row = {"batch": tag, "start": start, "end": D.now_et(), "variant": variant, "channel": channel,
                   "variation": v, "games": 35, "wall_s": round(time.time() - t0, 1), "load1_before": load1,
                   "memory_free_pct_before": free, "exit": p.returncode,
                   "summary": (p.stdout.strip().splitlines() or [""])[-1], "stderr_tail": p.stderr.strip()[-400:]}
            with LOG.open("a") as f:
                f.write(json.dumps(row) + "\n")
            print(json.dumps(row), flush=True)
            n += 1
            if p.returncode != 0:
                print("STOP: a validity failure or a crash", flush=True)
                return 1
            time.sleep(D.PAUSE_S)
    print(f"{D.now_et()}: variants done", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
