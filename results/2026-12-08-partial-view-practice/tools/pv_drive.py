"""Laptop driver for the partial-view practice games (with phase fulluse:R, the exploratory full-use reader of
pv_fulluse.py, logs in runs_fulluse/): one batch at a time, each under 2 minutes, with a load check
before each batch and a 20 s pause after it. Stops at the first validity failure. Free: scripted players only.

usage: python3 -I -B pv_drive.py PHASE   (PHASE: main | scrambled:R | fallback:R)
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
OUT = REPO / "results/2026-12-08-partial-view-practice"
TOOL = REPO / "results/2026-12-07-partial-view/tools/pv_teams.py"
LOG = OUT / "outputs/batch_log.jsonl"
FULLUSE_LOG = OUT / "outputs/fulluse_batch_log.jsonl"
ET = ZoneInfo("America/New_York")
LIMIT_S = 120.0
SHRINK_AT_S = 90.0
PAUSE_S = 20
MIN_FREE_PCT = 20
MAX_LOAD = 9.0  # of 14 cores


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


def batches(phase: str):
    if phase == "main":
        for cells in (4, 6, 8, 10):
            for team in ("share", "none"):
                for v in (1, 2, 3):
                    maps = (6, 35) if (cells, team, v) == (4, "share", 1) else (1, 35)  # maps 1-5 were batch 1
                    yield {"team": team, "view": str(cells), "v": v, "maps": maps}
        for v in (1, 2, 3):
            yield {"team": "share", "view": "26", "v": v, "maps": (1, 35)}
        for v in (1, 2, 3):
            yield {"team": "heed", "view": "off", "v": v, "maps": (1, 35)}
    elif phase.startswith("scrambled:") or phase.startswith("fallback:"):
        kind, cells = phase.split(":")
        for v in (1, 2, 3):
            yield {"team": "scrambled", "view": cells, "v": v, "maps": (1, 35),
                   "rule": "10,1" if kind == "scrambled" else "20,2"}
    elif phase.startswith("fulluse:"):
        parts = phase.split(":")  # fulluse:R or fulluse:R:team,team (to resume after finished teams)
        cells = parts[1]
        teams = parts[2].split(",") if len(parts) > 2 else ("share", "none", "scrambled")
        for team in teams:
            for v in (1, 2, 3):
                yield {"team": team, "view": cells, "v": v, "maps": (1, 35), "fulluse": True}
    else:
        raise SystemExit(f"unknown phase {phase}")


def run(b: dict, maps: tuple[int, int], n: int) -> dict:
    tag = f"{'f' if b.get('fulluse') else 'b'}{n:03d}_{b['team']}_{'r' + b['view'] if b['view'] != 'off' else 'off'}_v{b['v']}_m{maps[0]}-{maps[1]}"
    if b.get("fulluse"):
        runs = OUT / "runs_fulluse"
        cmd = ["nice", "-n", "10", "python3", "-I", "-B", str(OUT / "tools" / "pv_fulluse.py"), "--runs", str(runs),
               "--out", str(OUT / "rows_fulluse" / f"{tag}.jsonl"), "--team", b["team"], "--view", b["view"],
               "--maps", f"{maps[0]}-{maps[1]}", "--variations", str(b["v"])]
        if b["team"] == "scrambled":
            cmd += ["--donors", str(runs)]
    else:
        runs = OUT / ("runs_fallback" if b.get("rule") == "20,2" else "runs")
        cmd = ["nice", "-n", "10", "python3", "-I", "-B", str(TOOL), "--code", str(REPO / "python"), "--runs", str(runs),
               "--out", str(OUT / "rows" / f"{tag}.jsonl"), "--team", b["team"], "--view", b["view"],
               "--maps", f"{maps[0]}-{maps[1]}", "--variations", str(b["v"]), "--workers", "1"]
        if b["team"] == "scrambled":
            cmd += ["--donors", str(OUT / "runs"), "--scramble", b["rule"]]
    load1, free = wait_for_room()
    start_et, t0 = now_et(), time.time()
    p = subprocess.run(cmd, capture_output=True, text=True, cwd=REPO)
    wall = time.time() - t0
    row = {"batch": tag, "start": start_et, "end": now_et(), "team": b["team"], "view": b["view"], "variation": b["v"],
           "maps": f"{maps[0]}-{maps[1]}", "games": maps[1] - maps[0] + 1, "wall_s": round(wall, 1),
           "load1_before": load1, "memory_free_pct_before": free, "exit": p.returncode,
           "summary": (p.stdout.strip().splitlines() or [""])[-1], "stderr_tail": p.stderr.strip()[-400:]}
    with (FULLUSE_LOG if b.get("fulluse") else LOG).open("a") as f:
        f.write(json.dumps(row) + "\n")
    print(json.dumps(row), flush=True)
    return row


def main() -> int:
    phase = sys.argv[1]
    log = FULLUSE_LOG if phase.startswith("fulluse:") else LOG
    n = sum(1 for _ in log.open()) + 1 if log.exists() else 1
    halves = False
    for b in batches(phase):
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
            if row["wall_s"] > SHRINK_AT_S:
                halves = True
            time.sleep(PAUSE_S)
    print(f"{now_et()}: phase {phase} done", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
