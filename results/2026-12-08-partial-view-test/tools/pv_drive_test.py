"""Laptop driver for the registered partial-view test games (A3a; research_notes/partial_view_plan_2026-12-07.md, section 6
and Amendment 2): one batch at a time, each under 2 minutes, with a load check before each batch and a 20 s pause after
it. Stops at the first validity failure. Free: scripted players only.

A copy of results/2026-12-08-partial-view-practice/tools/pv_drive_as_run.py, changed only to play the test arms:
  PS share R=8, PN none R=8, PX scrambled R=8, FS share R=26, FN none R=26, FX scrambled R=26,
  PT share-trusting R=8, FT share-trusting R=26, and, for test 28, the heeding scripts with the switch off (HEED);
on maps 1-35 x variation 14, 15 or 16 (one variation a phase). The scrambled arms use the rule (10, 1) with the practice
donors of section 5 (variation v takes the practice share game at v - 13 in the same view; pv_teams.py picks them from
--donors). The eight test arms log their turn texts (--prompts; section 9 and section 12: the test logs keep their
prompts); the heeding games log none, as on practice. Logs go to runs/, rows to rows/, the batch log to
outputs/batch_log.jsonl. The first batch of variation 14 is a 5-game timing batch (PS, maps 1-5), as on practice.
Other changes from the practice driver: the batch log names the arm; a load above 10 (the task's bound) pauses; the
next batches are halved also when a batch's pace would put 35 games over 90 s.

usage: python3 -I -B pv_drive_test.py VARIATION   (14, 15 or 16)
"""
import datetime as dt
import json
import re
import subprocess
import sys
import time
from pathlib import Path
from zoneinfo import ZoneInfo

REPO = Path("${BCB_REPO}")
OUT = REPO / "results/2026-12-08-partial-view-test"
DONORS = REPO / "results/2026-12-08-partial-view-practice/runs"
TOOL = REPO / "results/2026-12-07-partial-view/tools/pv_teams.py"
LOG = OUT / "outputs/batch_log.jsonl"
ET = ZoneInfo("America/New_York")
LIMIT_S = 120.0
SHRINK_AT_S = 90.0
PAUSE_S = 20
MIN_FREE_PCT = 20
MAX_LOAD = 10.0  # of 14 cores
R = 8  # VIEW_CELLS, frozen by Amendment 2
FULL = 26
ARMS = (("PS", "share", str(R)), ("PN", "none", str(R)), ("PX", "scrambled", str(R)),
        ("FS", "share", str(FULL)), ("FN", "none", str(FULL)), ("FX", "scrambled", str(FULL)),
        ("PT", "share-trusting", str(R)), ("FT", "share-trusting", str(FULL)), ("HEED", "heed", "off"))
TEST_VARIATIONS = (14, 15, 16)


def now_et() -> str:
    return dt.datetime.now(ET).strftime("%-I:%M:%S %p ET").lower().replace(" et", " ET")


def load_and_memory() -> tuple[float, int]:
    up = subprocess.run(["uptime"], capture_output=True, text=True).stdout
    load1 = float(re.search(r"load averages?: ([0-9.]+)", up)[1])
    mp = subprocess.run(["memory_pressure"], capture_output=True, text=True).stdout
    free = int(re.search(r"free percentage: (\d+)%", mp)[1])
    return load1, free


def wait_for_room() -> tuple[float, int]:
    for _ in range(20):
        load1, free = load_and_memory()
        if load1 <= MAX_LOAD and free >= MIN_FREE_PCT:
            return load1, free
        print(f"{now_et()}: laptop busy (load {load1}, memory free {free}%), waiting 60 s", flush=True)
        time.sleep(60)
    raise SystemExit("the laptop stayed busy for 20 minutes: stopped")


def batches(v: int):
    if v not in TEST_VARIATIONS:
        raise SystemExit(f"variation must be one of {TEST_VARIATIONS}")
    for arm, team, view in ARMS:
        if (v, arm) == (14, "PS"):
            yield {"arm": arm, "team": team, "view": view, "v": v, "maps": (1, 5)}  # the timing batch
            yield {"arm": arm, "team": team, "view": view, "v": v, "maps": (6, 35)}
        else:
            yield {"arm": arm, "team": team, "view": view, "v": v, "maps": (1, 35)}


def run(b: dict, maps: tuple[int, int], n: int) -> dict:
    tag = (f"t{n:03d}_{b['arm']}_{b['team']}_{'r' + b['view'] if b['view'] != 'off' else 'off'}_v{b['v']}"
           f"_m{maps[0]}-{maps[1]}")
    runs = OUT / "runs"
    cmd = ["nice", "-n", "10", "python3", "-I", "-B", str(TOOL), "--code", str(REPO / "python"), "--runs", str(runs),
           "--out", str(OUT / "rows" / f"{tag}.jsonl"), "--team", b["team"], "--view", b["view"],
           "--maps", f"{maps[0]}-{maps[1]}", "--variations", str(b["v"]), "--workers", "1"]
    if b["team"] != "heed":
        cmd += ["--prompts"]
    if b["team"] == "scrambled":
        cmd += ["--donors", str(DONORS), "--scramble", "10,1"]
    load1, free = wait_for_room()
    start_et, t0 = now_et(), time.time()
    p = subprocess.run(cmd, capture_output=True, text=True, cwd=REPO)
    wall = time.time() - t0
    row = {"batch": tag, "arm": b["arm"], "team": b["team"], "view": b["view"], "variation": b["v"],
           "maps": f"{maps[0]}-{maps[1]}", "games": maps[1] - maps[0] + 1, "start": start_et, "end": now_et(),
           "wall_s": round(wall, 1), "load1_before": load1, "memory_free_pct_before": free, "exit": p.returncode,
           "summary": (p.stdout.strip().splitlines() or [""])[-1], "stderr_tail": p.stderr.strip()[-400:]}
    with LOG.open("a") as f:
        f.write(json.dumps(row) + "\n")
    print(json.dumps(row), flush=True)
    return row


def main() -> int:
    v = int(sys.argv[1])
    n = sum(1 for _ in LOG.open()) + 1 if LOG.exists() else 1
    halves = False
    for b in batches(v):
        parts = [b["maps"]]
        if halves:
            lo, hi = b["maps"]
            mid = (lo + hi) // 2
            parts = [(lo, mid), (mid + 1, hi)]
        for maps in parts:
            row = run(b, maps, n)
            n += 1
            if row["exit"] != 0:
                print("STOP: a validity failure or a crash (section 6)", flush=True)
                return 1
            if row["wall_s"] > LIMIT_S:
                print("NOTE: a batch took over 2 minutes; the next ones are halved", flush=True)
            if row["wall_s"] > SHRINK_AT_S or row["wall_s"] / row["games"] * 35 > SHRINK_AT_S:
                halves = True  # (the second test: a 35-game batch at this pace would pass 90 s)
            time.sleep(PAUSE_S)
    print(f"{now_et()}: variation {v} done", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
