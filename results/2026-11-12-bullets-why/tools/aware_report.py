"""The rule-aware scripts beside the thrifty script and the models (free; reads saved per-game results).
Plan: research_notes/aware_script_plan_2026-11-12.md.

    python3 -I results/2026-11-12-bullets-why/tools/aware_report.py practice                # variations 1-3
    python3 -I results/2026-11-12-bullets-why/tools/aware_report.py test TABLEDIR           # variation 6, with the models
"""
import gzip
import json
import random
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parents[1] / "outputs"
MODELS = ["Sol", "Opus", "Haiku", "Luna", "Sonnet", "GLM"]
SCRIPTS = ["thrifty", "aware", "aware-last"]


def armor_count(stage):
    bots = json.load(open(ROOT / "battle-city/src/stages" / f"stage-{stage}.json", encoding="utf-8-sig"))["bots"]
    return sum(int(b.split("*")[0]) for b in bots if b.split("*")[1] == "armor")


def boot(maps, fn, n=10000):
    rnd = random.Random(1)
    xs = sorted(fn([maps[rnd.randrange(len(maps))] for _ in maps]) for _ in range(n))
    return xs[int(0.025 * n)], xs[int(0.975 * n) - 1]


def load(tag, name):
    by = {}
    for r in map(json.loads, open(OUT / f"aware_{tag}_{name}.jsonl")):
        by.setdefault(r["stage"], []).append(r)
    return by


def describe(name, by, maps):
    gs = [g for m in maps for g in by[m]]
    n = len(gs)
    fired = sum(30 - (g["bullets_left"] or 0) for g in gs)
    ends = Counter(g["result"] for g in gs)
    return (f"{name:12s} {sum(g['kills'] for g in gs) / n:6.2f}  {ends['won']:3d}   {sum(g['bullets_left'] or 0 for g in gs) / n:5.1f}        "
            f"{sum(g['kills'] for g in gs) / fired:.2f}        {sum(g['lives_lost'] for g in gs) / n:.2f}     {sum(g['game_seconds'] for g in gs) / n:5.1f}    "
            + ", ".join(f"{k} {v}" for k, v in ends.most_common()))


def mean(by, ms):
    return sum(sum(g["kills"] for g in by[m]) / len(by[m]) for m in ms) / len(ms)


def main(mode, tabledir=None):
    tag = "practice" if mode == "practice" else "test"
    S = {s: load(tag, s) for s in SCRIPTS}
    maps = sorted(S["thrifty"])
    games = sum(len(v) for v in S["thrifty"].values())
    print(f"{'Practice games (variations 1-3)' if mode == 'practice' else 'The test games (variation 6)'}: the 35 maps, {games} games a script, 30 bullets, one an answer.")
    print("95% intervals: the maps resampled, 10,000 draws.\n")
    print("script        kills   won   bullets unused   kills a bullet fired   lives lost   seconds   how the games end")
    for s in SCRIPTS:
        print(describe(s, S[s], maps))
    print()
    for s in SCRIPTS[1:]:
        d = lambda ms, s=s: mean(S[s], ms) - mean(S["thrifty"], ms)
        lo, hi = boot(maps, d)
        better = sum(mean(S[s], [m]) > mean(S["thrifty"], [m]) for m in maps)
        worse = sum(mean(S[s], [m]) < mean(S["thrifty"], [m]) for m in maps)
        print(f"{s} minus thrifty, kills a game: {d(maps):+.2f} ({lo:+.2f} to {hi:+.2f}); better on {better} maps, worse on {worse}")
    print("\nBy the number of armor tanks among the map's 20 enemies (kills a game):")
    groups = {"none": [m for m in maps if armor_count(m) == 0], "1 to 3": [m for m in maps if 1 <= armor_count(m) <= 3],
              "4 or more": [m for m in maps if armor_count(m) >= 4]}
    for label, ms in groups.items():
        if ms:
            print(f"  {label:10s} ({len(ms):2d} maps): " + ", ".join(f"{s} {mean(S[s], ms):.2f}" for s in SCRIPTS))
    if mode != "test":
        return
    ref = {r["stage"]: r for r in map(json.loads, open(OUT / "scripts35_thrifty_30-once.jsonl"))}
    same = sum(all(S["thrifty"][m][0][k] == ref[m][k] for k in ("result", "kills", "score", "lives_lost", "game_seconds", "turns", "bullets_left")) for m in maps)
    print(f"\nCheck: the rebuilt thrifty gives the same game as the original tool on {same} of {len(maps)} maps.")
    P = {}
    for p in MODELS:
        P[p] = {}
        for line in gzip.open(Path(tabledir) / f"turns_{p}-am.jsonl.gz", "rt"):
            r = json.loads(line)
            if r["type"] == "game":
                P[p][r["map"]] = [{"kills": sum((r["kills"] or {}).values())}]
    print("\nBeside the models on the same 35 games (kills a game; the script minus the model, 95%):")
    print(f"{'':10s} kills    " + "    ".join(f"{s + ' minus it':28s}" for s in SCRIPTS[1:]))
    for p in MODELS:
        cells = []
        for s in SCRIPTS[1:]:
            d = lambda ms, s=s, p=p: mean(S[s], ms) - mean(P[p], ms)
            lo, hi = boot(maps, d)
            cells.append(f"{d(maps):+.2f} ({lo:+.2f} to {hi:+.2f})".ljust(28))
        print(f"{p:10s} {mean(P[p], maps):5.2f}    " + "    ".join(cells))
    print("\nBy armor tanks on the map, with the models (kills a game):")
    for label, ms in groups.items():
        if ms:
            print(f"  {label:10s} ({len(ms):2d} maps): " + ", ".join(f"{s} {mean(S[s], ms):.2f}" for s in SCRIPTS) + "; "
                  + ", ".join(f"{p} {mean(P[p], ms):.2f}" for p in MODELS))


if __name__ == "__main__":
    main(*sys.argv[1:])
