"""What the tank really did in real-time games, frame by frame, from replaying each log: not what its last order said. A drive order
can run out, or be blocked, long before the next answer, so order counts overstate driving. No model and no key.
Usage: true_play.py CODE_DIR OUT_DIR SEARCH_LOGS_DIR [WORKERS] (run with the code's own Python). Writes per-game.jsonl and true_play.md."""
import glob
import json
import math
import statistics as st
import sys
import tarfile
from multiprocessing import Pool
from pathlib import Path

code, out, search_logs = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
workers = int(sys.argv[4]) if len(sys.argv) > 4 else 14
sys.path.insert(0, str(code / "python"))

sys.path.insert(0, str(Path(__file__).resolve().parent))

from frames import play_frames  # noqa: E402

MEDIUM = ("opus", "sol", "luna", "haiku", "sonnet", "glm5", "jev")
NICE = {"opus": "Opus", "sol": "Sol", "luna": "Luna", "haiku": "Haiku", "sonnet": "Sonnet", "glm5": "GLM 5", "jev": "Jev"}
LOW = {"Opus, low": ("rtl-a2-opus", "rtl-bo-opus"), "Sol, low": ("rtl-a-sol", "rtl-bs-sol"), "Luna, low": ("rtl-a-luna", "rtl-bl-luna"), "Haiku, low": ("rtl-a2-haiku", "rtl-bh-haiku")}


def tasks():
    found = []
    for m in MEDIUM:
        archive = code / ("results/2026-11-02-jev/logs/rt35-jev.tar.xz" if m == "jev" else f"results/2026-11-02-realtime/logs/rt35-{m}.tar.xz")
        with tarfile.open(archive) as t:
            found += [(NICE[m], str(archive), x.name) for x in t.getmembers() if x.isfile() and x.name.endswith(".jsonl")]
    low = code / "results/2026-11-05-realtime-low"
    for name, labels in LOW.items():
        wanted = {Path(g["log"]).name for label in labels for g in json.loads((low / "sweeps" / f"{label}.json").read_text())["games"]}
        for archive in glob.glob(str(low / "logs/*.tar.xz")):
            with tarfile.open(archive) as t:
                found += [(name, archive, x.name) for x in t.getmembers() if x.isfile() and Path(x.name).name in wanted]
    delay = code / "results/2026-11-05-realtime-delay/logs/delay-curve.tar.xz"
    with tarfile.open(delay) as t:
        for x in t.getmembers():
            base = Path(x.name).name
            if x.isfile() and base.startswith("delay-") and base.split("_")[0] in ("delay-turret-4s", "delay-hint-safe-4s", "delay-turret-240", "delay-hint-safe-240"):
                found.append(("Tank, 4 s" if "turret" in base else "Careful script, 4 s", str(delay), x.name))
    for m in MEDIUM:
        archive = search_logs / f"rt-seq-{m}.tar.xz"
        with tarfile.open(archive) as t:
            found += [(f"Search on {NICE[m]}'s delays, limited", str(archive), x.name) for x in t.getmembers() if x.isfile() and x.name.endswith(".jsonl")]
    for frames, secs in ((120, 2), (240, 4), (480, 8)):
        archive = search_logs / f"search-fair-delay-{frames}.tar.xz"
        with tarfile.open(archive) as t:
            found += [(f"Search, unlimited, {secs} s", str(archive), x.name) for x in t.getmembers() if x.isfile() and x.name.endswith(".jsonl")]
    return found


def measure(task):
    player, archive, member = task
    with tarfile.open(archive) as t:
        recs = [json.loads(line) for line in t.extractfile(member).read().decode().splitlines() if line.strip()]
    return {"player": player, **play_frames(recs)}


def spearman(a, b):
    def rank(x):
        s = sorted(range(len(x)), key=lambda i: x[i]); o = [0.0] * len(x); i = 0
        while i < len(s):
            j = i
            while j + 1 < len(s) and x[s[j + 1]] == x[s[i]]:
                j += 1
            for k in range(i, j + 1):
                o[s[k]] = (i + j) / 2
            i = j + 1
        return o
    ra, rb = rank(a), rank(b)
    ma, mb = st.mean(ra), st.mean(rb)
    d = math.sqrt(sum((x - ma) ** 2 for x in ra) * sum((y - mb) ** 2 for y in rb))
    return sum((x - ma) * (y - mb) for x, y in zip(ra, rb)) / d if d else float("nan")


if __name__ == "__main__":
    work = tasks()
    if len(sys.argv) > 5:
        work = work[:int(sys.argv[5])]
    with Pool(workers) as pool:
        rows = pool.map(measure, work, chunksize=2)
    out.mkdir(parents=True, exist_ok=True)
    (out / "per-game.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    bad = [r for r in rows if r["kills"] != r["replay_kills"] or r["last_tick"] != r["end"]]
    groups = {}
    for r in rows:
        groups.setdefault(r["player"], []).append(r)
    L = ["# What the tank really did in real time", "", "From replaying every log frame by frame, counting frames from the first answer on while the tank is alive. Moving means its position changed that frame. Exploratory.", "",
         f"{len(rows)} games replayed; replayed kills or end frame differ from the log in {len(bad)}.", "",
         "| Player | Games | Kills | Moving | Still, fire order on | Still, no fire order | Under a drive order | Drive order but not moving | Fire order on | Shots a minute | Within 2 cells of start | Mean cells from start | Answers | Moving share with kills | Still-and-fire share with kills |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for name, g in groups.items():
        total = sum(r["alive"] for r in g) or 1
        pct = lambda k: f"{100 * sum(r[k] for r in g) / total:.0f}%"
        ks = [r["kills"] for r in g]
        share = lambda k: [r[k] / max(1, r["alive"]) for r in g]
        rho = lambda k: "-" if len(set(share(k))) < 3 or len(set(ks)) < 3 else f"{spearman(share(k), ks):+.2f}"
        L.append(f"| {name} | {len(g)} | {st.mean(ks):.2f} | {pct('moving')} | {pct('still_fire')} | {pct('still_no_fire')} | {pct('drive_order')} | {100 * sum(r['drive_order_still'] for r in g) / max(1, sum(r['drive_order'] for r in g)):.0f}% of it | {pct('fire_order')} | {sum(r['shots'] for r in g) / (total / 3600):.1f} | {pct('near_start')} | {sum(r['far_cells'] for r in g) / total:.1f} | {st.mean(r['answers'] for r in g):.1f} | {rho('moving')} | {rho('still_fire')} |")
    text = "\n".join(L) + "\n"
    (out / "true_play.md").write_text(text)
    print(text)
    for r in bad[:10]:
        print("DIFFERS", {k: r[k] for k in ("player", "stage", "seed", "kills", "replay_kills", "end", "last_tick")})
