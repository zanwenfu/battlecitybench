"""Do the teammate's words change any part of the answer? Full-action agreement at the re-asked moments (16 Nov 2026).

A blind reviewer of the workshop paper asked whether words could change the direction, distance or facing of an answer
without changing the coarse choice between standing still and moving. This reads the saved answers of the talk probes
(results/2026-11-16-talk-probes/outputs/answers_b*.jsonl) and compares, between versions of the same moment:
  - the full action: move, cells (to 0.1), the facing after the drive, and fire;
  - the coarse action: move (stop or which direction) and fire.
The noise ceiling is how often the re-asked answer in version A (the logged text, unchanged) agrees with the game's own
answer at that moment, on move and fire (moments.jsonl keeps the logged move and fire). Intervals: 10,000 resamples of
the maps, seed 1, as everywhere in the paper. Saved answers only; no model is called.

    python3 -I results/2026-11-16-paper-review-checks/tools/full_action.py TALK_LOGS   # repo root; TALK_LOGS holds the
    # talk test's games, unpacked from results/2026-11-14-talk-test/outputs/{sample,b1,b2}_runs.tar.xz
"""
import collections
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
O = ROOT / "results" / "2026-11-16-talk-probes" / "outputs"


def key_full(a):
    cells = None if a.get("cells") is None else round(float(a["cells"]), 1)
    return (a.get("move"), cells, a.get("then_face"), bool(a.get("fire")))


def key_coarse(a):
    return (a.get("move"), bool(a.get("fire")))


def main():
    ans = collections.defaultdict(dict)
    for f in sorted(O.glob("answers_b*.jsonl")):
        for line in open(f):
            a = json.loads(line)
            ans[a["id"]][a["version"]] = a
    moments = {m["id"]: m for m in map(json.loads, open(O / "moments.jsonl"))}
    ids = sorted(i for i, v in ans.items() if set(v) == set("ABCD") and all(v[k].get("error") is None for k in "ABCD"))
    by_map = collections.defaultdict(list)
    for i in ids:
        by_map[moments[i]["map"]].append(i)
    maps = sorted(by_map)
    print(f"moments with four error-free answers: {len(ids)} on {len(maps)} maps (of {len(moments)} drawn)")

    def share(f, sample):
        xs = [f(i) for i in sample]
        xs = [x for x in xs if x is not None]
        return 100 * sum(xs) / len(xs), len(xs)

    def ci(f):
        rng = random.Random(1)
        draws = []
        for _ in range(10000):
            sample = [i for _ in maps for i in by_map[rng.choice(maps)]]
            draws.append(share(f, sample)[0])
        draws.sort()
        return draws[249], draws[9749]

    def agree(x, y, key):
        return lambda i: int(key(ans[i][x]) == key(ans[i][y]))

    def with_game(x, key):
        def f(i):
            g = moments[i]["logged"]
            if g.get("move") is None:
                return None
            return int(key_coarse(ans[i][x]) == (g["move"], bool(g["fire"])))
        return f

    # the game's own full answer at each moment, from the talk games' logs (the talk arm; passed as argv[1], a folder)
    game_full = {}
    if len(sys.argv) > 1:
        for f in Path(sys.argv[1]).rglob("*-talk_*_seed6.jsonl"):
            stage = int(f.name.split("_stage")[1].split("_")[0])
            for r in map(json.loads, open(f)):
                if r.get("type") != "turn":
                    continue
                for slot, dec in ((0, r.get("decision")), (1, (r.get("p2") or {}).get("decision"))):
                    if dec:
                        game_full[(stage, r["turn"], slot)] = dec
    print(f"game answers read from the logs: {len(game_full)}")

    def with_game_full(x):
        def f(i):
            m = moments[i]
            g = game_full.get((m["map"], m["turn"], m["slot"]))
            if g is None or g.get("move") is None:
                return None
            assert (g["move"], bool(g["fire"])) == (m["logged"]["move"], bool(m["logged"]["fire"])), i
            return int(key_full(ans[i][x]) == key_full(g))
        return f

    rows = [("A vs the game's own answer (noise ceiling), move and fire", with_game("A", key_coarse))]
    if game_full:
        rows.append(("A vs the game's own answer (noise ceiling), full action", with_game_full("A")))
    for x, y, what in (("A", "B", "real words vs silence"), ("A", "C", "real words vs another game's"),
                       ("B", "C", "silence vs another game's"), ("A", "D", "channel vs none")):
        rows.append((f"{x} vs {y} ({what}), move and fire", agree(x, y, key_coarse)))
        rows.append((f"{x} vs {y} ({what}), full action", agree(x, y, key_full)))
    for name, f in rows:
        point, n = share(f, ids)
        lo, hi = ci(f)
        print(f"  {name:62s} {point:5.1f}% ({lo:.1f} to {hi:.1f}), n={n}")

    def diff(f, g):
        return lambda i: None

    # paired differences against the noise ceiling, move and fire: (A vs B) - (A vs game), etc.
    if game_full:
        print("Differences from the noise ceiling (full action), points:")
        for x, y in (("A", "B"), ("A", "C"), ("A", "D")):
            def dd(sample, x=x, y=y):
                keep = [i for i in sample if with_game_full("A")(i) is not None]
                ab = [agree(x, y, key_full)(i) for i in keep]
                ag = [with_game_full("A")(i) for i in keep]
                return 100 * (sum(ab) - sum(ag)) / len(keep)
            point = dd(ids)
            rng = random.Random(1)
            draws = sorted(dd([i for _ in maps for i in by_map[rng.choice(maps)]]) for _ in range(10000))
            print(f"  ({x} vs {y}) - (A vs game): {point:+.1f} ({draws[249]:+.1f} to {draws[9749]:+.1f})")
    print("Differences from the noise ceiling (move and fire), points:")
    for x, y in (("A", "B"), ("A", "C"), ("A", "D")):
        def d(sample, x=x, y=y):
            ab = [agree(x, y, key_coarse)(i) for i in sample if moments[i]["logged"].get("move") is not None]
            ag = [with_game("A", key_coarse)(i) for i in sample if moments[i]["logged"].get("move") is not None]
            return 100 * (sum(ab) - sum(ag)) / len(ab)
        point = d(ids)
        rng = random.Random(1)
        draws = sorted(d([i for _ in maps for i in by_map[rng.choice(maps)]]) for _ in range(10000))
        print(f"  ({x} vs {y}) - (A vs game): {point:+.1f} ({draws[249]:+.1f} to {draws[9749]:+.1f})")


if __name__ == "__main__":
    main()
