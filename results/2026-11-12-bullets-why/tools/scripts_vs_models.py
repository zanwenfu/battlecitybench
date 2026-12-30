"""Part 2 of research_notes/bullets_why_plan_2026-11-12.md: the three scripts beside the six models on the same 35 maps
(variation 6), under the 30-bullet rule and in the classic game (free; reads saved per-game results).

    python3 -I results/2026-11-12-bullets-why/tools/scripts_vs_models.py TABLEDIR > outputs/scripts_vs_models.txt
"""
import gzip
import json
import random
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "outputs"
MODELS = ["Opus", "Sol", "Sonnet", "Haiku", "Luna", "GLM"]
SCRIPTS = {"thrifty": "Thrifty script (fires only at targets the hints point to)", "hint-safe": "Careful hint follower (fires when idle)",
           "turret": "Turret (never moves, fires every answer)"}


def heads(tabledir, label):
    out = {}
    for line in gzip.open(Path(tabledir) / f"turns_{label}.jsonl.gz", "rt"):
        r = json.loads(line)
        if r["type"] == "game" and r["variation"] == 6:
            out[r["map"]] = {"kills": sum((r["kills"] or {}).values()), "result": r["result"], "left": r.get("bullets_left")}
    return out


def script(name, ammo):
    return {r["stage"]: {"kills": r["kills"], "result": r["result"], "left": r.get("bullets_left")}
            for r in map(json.loads, open(OUT / f"scripts35_{name}_{ammo}.jsonl"))}


def boot(maps, fn):
    rnd = random.Random(1)
    xs = sorted(fn([maps[rnd.randrange(len(maps))] for _ in maps]) for _ in range(10000))
    return xs[250], xs[9749]


def main(tabledir):
    P = {}
    for m in MODELS:
        P[m] = {"rule": heads(tabledir, m + "-am"), "classic": heads(tabledir, m)}
    for s in SCRIPTS:
        P[s] = {"rule": script(s, "30-once"), "classic": script(s, "none")}
    maps = sorted(P["Opus"]["rule"])
    mean = lambda p, c, ms: sum(P[p][c][m]["kills"] for m in ms) / len(ms)
    print("The 35 maps, variation 6. Kills a game; 95% intervals, the maps resampled, 10,000 draws.\n")
    print(f"{'player':62s} classic   rule   keeps   out of bullets   bullets left   thrifty minus this player, under the rule (95%)")
    for p in list(SCRIPTS) + MODELS:
        c, r = mean(p, "classic", maps), mean(p, "rule", maps)
        out = sum(P[p]["rule"][m]["result"] == "ammo" for m in maps)
        left = sum((P[p]["rule"][m]["left"] or 0) for m in maps) / len(maps)
        d = lambda ms, p=p: mean("thrifty", "rule", ms) - mean(p, "rule", ms)
        lo, hi = boot(maps, d)
        diff = "" if p == "thrifty" else f"{d(maps):+.2f} ({lo:+.2f} to {hi:+.2f})"
        print(f"{SCRIPTS.get(p, p):62s} {c:6.2f}  {r:6.2f}  {100 * r / c:4.0f}%   {out:2d} of {len(maps)}         {left:5.1f}          {diff}")
    t = mean("thrifty", "rule", maps)
    below = [m for m in MODELS if mean(m, "rule", maps) <= t]
    print(f"\nG4. Thrifty scores at least as many kills a game under the rule as four of the six models: at or below thrifty ({t:.2f}): "
          f"{', '.join(below) or 'none'} ({len(below)} of 6). {'RIGHT' if len(below) >= 4 else 'WRONG'}")


if __name__ == "__main__":
    main(sys.argv[1])
