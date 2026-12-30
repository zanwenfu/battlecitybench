"""Pacing for the registered partial-view tools on the shared laptop: the registered functions run unchanged, but the
helper they use to map a function over many logs (pv_common.pool_map) is replaced by one that works in chunks, in this
process, checks `uptime` and `memory_pressure` before each chunk (waits while the load is above 10 or free memory is
under 20%), and pauses 15 s between chunks. Chunks are sized so each takes well under 2 minutes. The results are the
same list, in the same order, as pool_map with one worker would give."""
from __future__ import annotations

import datetime as dt
import re
import subprocess
import sys
import time
from pathlib import Path
from zoneinfo import ZoneInfo

REGISTERED = Path("${BCB_REPO}/results/2026-12-07-partial-view/tools")
sys.dont_write_bytecode = True
sys.path.insert(0, str(REGISTERED))
import pv_common as C  # noqa: E402

ET = ZoneInfo("America/New_York")
MAX_LOAD = 10.0
MIN_FREE_PCT = 20
PAUSE_S = 15
CHUNK_TARGET_S = 40.0  # aim for 40 s a chunk; the first chunk is small, to time it
MAX_CHUNK = 150
FIRST_CHUNK = 20
LOG: list[dict] = []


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


def paced_map(fn, jobs, workers=1):
    out, i, size, label = [], 0, FIRST_CHUNK, getattr(fn, "__name__", "fn")
    while i < len(jobs):
        chunk = jobs[i:i + size]
        load1, free = wait_for_room()
        t0, start = time.time(), now_et()
        out += [fn(job) for job in chunk]
        wall = time.time() - t0
        LOG.append({"fn": label, "first": i, "jobs": len(chunk), "start": start, "end": now_et(),
                    "wall_s": round(wall, 1), "load1_before": load1, "memory_free_pct_before": free})
        print(f"{now_et()}: {label} {i + len(chunk)} of {len(jobs)} ({wall:.1f} s for {len(chunk)}; load before "
              f"{load1}, memory free {free}%)", flush=True)
        i += len(chunk)
        per = wall / len(chunk) if chunk else 1.0
        size = max(5, min(MAX_CHUNK, int(CHUNK_TARGET_S / max(per, 1e-3))))
        if i < len(jobs):
            time.sleep(PAUSE_S)
    return out


def install() -> None:
    C.pool_map = paced_map
