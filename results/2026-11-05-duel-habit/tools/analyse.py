"""The firing-habit test's results: drive against stand, by map, with its controls, mirror checks and a replay check of every game.
Usage: analyse.py RUNS_DIR CODE_PYTHON_DIR COMPARE_PY_DIR [OUT.md]"""
import collections, json, statistics, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

runs = Path(sys.argv[1])
sys.path[:0] = [sys.argv[2], sys.argv[3]]
from battle_city_bench.llm.replay import verify_log
from compare import boot, sign_flip

TESTS = (("n0", "Exact copies, in lock step"), ("n30", "30% of answers random, the same draws for both, still in step"),
         ("n10x", "10% of answers random, each side its own draws, out of step"), ("n30x", "30% of answers random, each side its own draws, out of step"))


def one(job):
    label, g = job
    p = runs / g["log"]
    recs = [json.loads(x) for x in p.read_text().splitlines() if x.strip()]
    s = recs[-1]
    turns = [r for r in recs if r.get("type") == "turn"]
    won = {"p1": g["p1"]["name"], "p2": g["p2"]["name"]}.get(s.get("winner"))
    drove = sum((r["decision"].get("plan") or "").startswith("Drive on") + ((r.get("p2") or {}).get("decision", {}).get("plan") or "").startswith("Drive on") for r in turns)
    base, kind = label.split("-", 2)[1:]
    return dict(test=base, kind=kind, map=int(g["stage"]), seed=int(g["seed"]), p1=g["p1"]["name"], p2=g["p2"]["name"], winner=s.get("winner"), won=won, result=s["result"], seconds=s["game_seconds"],
                end=turns[-1]["after"]["tick"], drove=drove, problems=len(verify_log(p)))


if __name__ == "__main__":
    work = [(p.stem, g) for p in sorted((runs / "sweeps").glob("*.json")) for g in json.loads(p.read_text())["games"]]
    with ProcessPoolExecutor(8) as pool:
        rows = list(pool.map(one, work, chunksize=8))
    L = ["# Does firing while driving win the duel by itself?", "", f"{len(rows)} games, no model. Replay problems: {sum(r['problems'] for r in rows)}.", "",
         "| Test | Games | Drive wins | Stand wins | Same frame | Time limit | Drive's wins minus stand's, per game (95% by map) | Sign-flip p | Maps for drive / stand / level | Median length |", "|" + "---|" * 10]
    notes = []
    for key, name in TESTS:
        M = [r for r in rows if r["test"] == key and r["kind"] == "mixed"]
        c = collections.Counter(r["won"] or ("time limit" if r["result"] == "timeout" else "same") for r in M)
        byMap = collections.defaultdict(list)
        for r in M:
            byMap[r["map"]].append((r["won"] == "drive") - (r["won"] == "stand"))
        d = [sum(v) for _, v in sorted(byMap.items())]
        lo, hi = boot(byMap)
        L.append(f"| {name} | {len(M)} | {c['drive']} | {c['stand']} | {c['same']} | {c['time limit']} | {sum(d) / len(M):+.3f} ({lo:+.3f} to {hi:+.3f}) | {sign_flip(d):.4f} | "
                 f"{sum(x > 0 for x in d)} / {sum(x < 0 for x in d)} / {sum(x == 0 for x in d)} | {statistics.median(r['seconds'] for r in M):.1f} s |")
        notes.append(f"- {name}: the driving answer differed from standing in {sum(r['drove'] > 0 for r in M)} of {len(M)} games; of the games it decided, median length {statistics.median([r['seconds'] for r in M if r['won']] or [0]):.1f} s.")
        for kind in ("stand", "drive"):
            C = [r for r in rows if r["test"] == key and r["kind"] == f"control-{kind}"]
            k = collections.Counter(r["winner"] or "none" for r in C)
            line = f"- Control, {name.split(',')[0]}, {kind} against itself: {len(C)} games; first side wins {k['p1']}, second side wins {k['p2']}, no winner {k['none']}"
            X = {(r["map"], r["seed"]): r for r in rows if r["test"] == key and r["kind"] == f"mirror-{kind}"}
            if X:  # the same streams the other way round must be the exact mirror image
                flip = {"p1": "p2", "p2": "p1", None: None}
                line += f"; mirror-image games that disagree: {sum(flip[r['winner']] != X[(r['map'], r['seed'])]['winner'] or r['end'] != X[(r['map'], r['seed'])]['end'] for r in C)} of {len(C)}"
            notes.append(line + ".")
    A = {(r["map"], r["seed"]): r for r in rows if r["test"] == "n0" and r["kind"] == "control-stand"}
    edge = [A[(r["map"], r["seed"])]["end"] - r["end"] for r in rows if r["test"] == "n0" and r["kind"] == "mixed" and r["won"] == "drive" and A[(r["map"], r["seed"])]["result"] != "timeout"]
    if edge:
        notes.append(f"- How far ahead the winner was in the exact copies: drive's win came a median {statistics.median(edge):.0f} frames before the same map's stand-against-stand game ended (range {min(edge)} to {max(edge)}; 60 frames are 1 s).")
    L += ["", "## Checks and details", ""] + notes
    text = "\n".join(L) + "\n"
    if len(sys.argv) > 4:
        Path(sys.argv[4]).write_text(text)
    print(text)
