"""The other habits of the base analysis on the effort games (free; no replay; reads the validated archived logs).

    python3 -I results/2026-11-12-effort/tools/effort_habits.py TABLEDIR

Builds the turn table of each setting (turn_table.make_row, as for the base games) in TABLEDIR, then:
  A. results/2026-11-10-moments/tools/more_habits.py, unchanged, on the four settings (the line below an appearing
     enemy; back-and-forth driving; plans that talk about what comes next) -> outputs/effort_more_habits.txt;
  B. firing spots the enemy faces against free ones (moments README, section 1): in calm answers (no DANGER entry),
     the share of listed spots taken exactly (the listed way, the distance within half a cell, the listed facing);
  C. lining up exactly head-on (section 7): of answers that go for a faced spot ending beside the enemy's lane (drive
     the listed way, then face the listed way), the share that drive the offered distance (within 0.05 cells), the
     exact lane (within 3 px of the enemy's row or column), or another distance.
B and C: high minus medium paired by game, 95% intervals from 10,000 resamples of the 32 games, seed 1.
Writes outputs/effort_habits.txt.
"""
import gzip
import json
import random
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import effort_trace as E  # noqa: E402  (puts the moments tools on the path)
import more_habits as MH  # noqa: E402
from turn_table import ice_cells, make_row  # noqa: E402

OUT = HERE.parent / "outputs"
DRAWS = 10_000


def build(tabledir):
    tabledir.mkdir(parents=True, exist_ok=True)
    for s, label in E.SETTINGS.items():
        with gzip.open(tabledir / f"turns_{s}.jsonl.gz", "wt") as out:
            for (mp, var), (name, text) in sorted(E.logs(label).items()):
                recs = [json.loads(line) for line in text.splitlines() if line.strip()]
                turns = [r for r in recs if r["type"] == "turn"]
                summ = next((r for r in recs if r["type"] == "summary"), {})
                rows, ice = [], set()
                for t in turns:
                    p = t.get("prompt") or ""
                    if p:
                        ice |= ice_cells(p)
                        rows.append(make_row(t, p))
                out.write(json.dumps({"type": "game", "player": s, "map": mp, "variation": var, "result": summ.get("result"),
                                      "won": summ.get("won"), "kills": summ.get("kills"), "deaths": summ.get("deaths"),
                                      "game_seconds": summ.get("game_seconds"), "turns": len(turns), "ice": sorted(ice)}) + "\n")
                for row in rows:
                    out.write(json.dumps(row, separators=(",", ":")) + "\n")


def spots_of(tabledir, s):
    """(map, variation) -> Counter for sections 1 and 7."""
    G = {}
    for g in MH.games(tabledir, s):
        c = Counter()
        for r in g["turns"]:
            me = r.get("me")
            if not me or not r.get("a"):
                continue
            mv, cells, tf, fire = r["a"]
            for letter, typ, way, dist, axis, value, face, faced, rest in r.get("spots", []):
                if way is None:
                    continue
                kind = "faced" if faced else "free"
                if not r.get("dng"):
                    c[kind + " offered"] += 1
                    c[kind + " taken"] += mv == way and cells is not None and abs(cells - dist) <= 0.5 and tf == face
                en = r["en"].get(letter)
                if not en or not faced:
                    continue
                start = me[1] if axis == "col" else me[0]
                target = en[3] if axis == "col" else en[2]
                sgn = 1 if way in ("down", "right") else -1
                if abs(start + sgn * dist - target) * 8 < 3:
                    continue  # the offered spot is already in the exact lane
                if mv == way and tf == face and cells is not None:
                    c["went"] += 1
                    if abs(cells - dist) <= 0.05:
                        c["went offered"] += 1
                    elif abs(start + sgn * cells - target) * 8 < 3:
                        c["went exact"] += 1
                    else:
                        c["went other"] += 1
        G[(g["head"]["map"], g["head"]["variation"])] = c
    return G


def boot(keys, fn):
    rnd = random.Random(1)
    xs = []
    for _ in range(DRAWS):
        try:
            xs.append(fn([keys[rnd.randrange(len(keys))] for _ in keys]))
        except ZeroDivisionError:
            pass
    xs.sort()
    return xs[int(0.025 * len(xs))], xs[int(0.975 * len(xs)) - 1]


def main(tabledir):
    tabledir = Path(tabledir)
    build(tabledir)
    MH.MODELS = MH.ALL = list(E.SETTINGS)
    MH.OUT = OUT
    MH.main(tabledir)
    (OUT / "more_habits.txt").rename(OUT / "effort_more_habits.txt")
    L = []
    say = L.append
    say("Firing spots the enemy faces, and lining up exactly head-on (effort_habits.py). 32 games a setting.")
    for model in ("Sonnet", "Haiku"):
        med, high = spots_of(tabledir, f"{model}-medium"), spots_of(tabledir, f"{model}-high")
        keys = sorted(set(med) & set(high))
        say("")
        say(f"{model}:  {'':38}{'medium':>16}{'high':>16}{'high minus medium, points (95%)':>36}")
        for num, den, label in (("faced taken", "faced offered", "faced spots taken (calm answers)"),
                                ("free taken", "free offered", "free spots taken (calm answers)"),
                                ("went exact", "went", "head-on beside the lane: exact lane"),
                                ("went offered", "went", "head-on beside the lane: offered distance")):
            sh = lambda G, ks: 100 * sum(G[k][num] for k in ks) / sum(G[k][den] for k in ks)  # noqa: E731
            d = lambda ks: sh(high, ks) - sh(med, ks)  # noqa: E731
            lo, hi = boot(keys, d)
            n = lambda G: sum(G[k][den] for k in keys)  # noqa: E731
            say(f"  {label:44}{sh(med, keys):>8.1f}% of {n(med):<5}{sh(high, keys):>7.1f}% of {n(high):<5}"
                f"{d(keys):>+12.1f} ({lo:+.1f} to {hi:+.1f})")
    (OUT / "effort_habits.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main(sys.argv[1])
