"""One account of the gap in kills a game (free; reads the turn tables and outputs/kill_frames_*; exploratory,
12 Nov 2026; asked for by the top-venue review of 12 Nov, results/2026-11-12-top-venue-review).

    python3 -I results/2026-11-10-moments/tools/gap_account.py TABLEDIR          # repo root

Sections 15, 16 and 20 counted kills per 1,000 answers. A model that stays in the game longer gives more answers, so
that unit hides part of the gap in kills a game, and under a fixed stock of bullets it misleads (a model that makes
its bullets last gives more answers). Here every count is per game.
Part 1, base games (105 a player): kills a game split into kills at a target the hints pointed to (section 15's shown
+ offered) and other kills (own line + led + at a spawn); answers a game; how games end; each player's gap to the mean
of Opus and Sol, split the same way (95% interval, the 35 maps resampled, paired).
Part 2, limited bullets (35 maps, variation 6) against the same model's base game on the same map and variation:
the same split per game, kills per firing answer (one bullet an answer under the rule), shots in place at an empty
line (map edge or steel, section 22) per game and their hit share.
Writes outputs/gap_account.txt.
"""
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kill_report as KR  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "outputs"
MODELS = ["Opus", "Sol", "Sonnet", "Haiku", "Luna", "GLM", "Jev"]
REFS = ["hint-careful", "hint-literal", "turret", "search-fair"]
HINTED, OTHER = {"shown", "offered"}, {"own line", "led", "at a spawn"}


def in_place_dir(row):
    mv = row["a"][0] or ""
    if mv == "stop":
        return row["me"][2]
    return mv[5:] if mv.startswith("face_") else None


def games(tabledir, label):
    """(map, variation) -> Counter per game."""
    f = OUT / f"kill_frames_{label}.jsonl"
    try:
        rows, per_game = KR.table(tabledir, label)
    except FileNotFoundError:
        return None
    if not f.exists():
        return None
    g = {k: Counter(answers=n) for k, n in per_game.items()}
    at = defaultdict(list)
    for k in map(json.loads, open(f)):
        kind, _ = KR.classify(k, rows.get((k["map"], k["variation"], k.get("fired_turn"))))
        key = (k["map"], k["variation"])
        if key not in g:
            continue
        g[key]["kills"] += 1
        g[key]["hinted" if kind in HINTED else "other" if kind in OTHER else "no shot"] += 1
        at[(k["map"], k["variation"], k.get("fired_turn"))].append(kind)
    for key, r in rows.items():
        if not r.get("me") or not r.get("a") or not r["a"][3]:
            continue
        c = g[key[:2]]
        c["fires"] += 1
        d = in_place_dir(r)
        lof = r["lof"].get(d) if d else None
        if lof and lof[0] in ("map edge", "steel"):
            c["empty"] += 1
            c["empty hit"] += any(x in OTHER for x in at.get(key, []))
    return g


def ends(tabledir, label):
    import gzip
    c = Counter()
    for line in gzip.open(Path(tabledir) / f"turns_{label}.jsonl.gz", "rt"):
        r = json.loads(line)
        if r["type"] == "game":
            c[r["result"]] += 1
    return c


def by_map(g, field, variations=None):
    m = defaultdict(list)
    for (mp, var), c in g.items():
        if variations is None or var in variations:
            m[mp].append(c[field])
    return {mp: sum(v) / len(v) for mp, v in m.items()}


def ci(maps, fn, draws=2000, seed=5):
    rnd = random.Random(seed)
    maps = list(maps)
    xs = sorted(fn([maps[rnd.randrange(len(maps))] for _ in maps]) for _ in range(draws))
    return xs[int(0.025 * draws)], xs[int(0.975 * draws) - 1]


def main(tabledir):
    L = []
    say = L.append
    G = {p: games(tabledir, p) for p in MODELS + REFS}
    G = {p: g for p, g in G.items() if g}
    say("One account of the gap in kills a game (gap_account.py). Everything per game.")
    say("")
    say("Part 1. Base games (105 a player).")
    say(f"{'player':13}{'kills':>7}{'hinted':>8}{'other':>7}{'answers':>9}{'kills/100 ans':>15}{'won':>5}{'eagle':>7}{'dead':>6}")
    M = {p: {f: by_map(G[p], f) for f in ("kills", "hinted", "other", "answers")} for p in G}
    maps = sorted(M["Opus"]["kills"])
    mean = lambda d, ms: sum(d[m] for m in ms) / len(ms)  # noqa: E731
    for p in G:
        e = ends(tabledir, p)
        k, h, o, a = (mean(M[p][f], maps) for f in ("kills", "hinted", "other", "answers"))
        say(f"{p:13}{k:>7.2f}{h:>8.2f}{o:>7.2f}{a:>9.1f}{100 * k / a:>15.1f}{e['won']:>5}{e['eagle']:>7}{e['dead']:>6}")
    say("")
    say("Gap to the mean of Opus and Sol, kills a game (95% interval, maps resampled):")
    say(f"{'player':13}{'all kills':>24}{'hinted':>24}{'other':>24}{'other, share of gap':>21}")
    top = {f: {m: (M["Opus"][f][m] + M["Sol"][f][m]) / 2 for m in maps} for f in ("kills", "hinted", "other")}
    for p in G:
        if p in ("Opus", "Sol"):
            continue
        cells = []
        for f in ("kills", "hinted", "other"):
            fn = lambda ms, f=f: sum(top[f][m] - M[p][f][m] for m in ms) / len(ms)  # noqa: E731
            lo, hi = ci(maps, fn)
            cells.append(f"{fn(maps):>8.2f} ({lo:5.2f} to {hi:5.2f})")
        share = lambda ms: (sum(top["other"][m] - M[p]["other"][m] for m in ms)  # noqa: E731
                            / max(sum(top["kills"][m] - M[p]["kills"][m] for m in ms), 1e-9))
        lo, hi = ci(maps, share)
        say(f"{p:13}{cells[0]:>24}{cells[1]:>24}{cells[2]:>24}{100 * share(maps):>9.0f}% ({100 * lo:.0f}-{100 * hi:.0f})")
    say("")
    say("Part 2. Limited bullets (35 maps, variation 6): base game -> under the rule, per game.")
    say(f"{'player':9}{'kills':>15}{'hinted':>15}{'other':>15}{'answers':>13}{'firing answers':>16}"
        f"{'kills per firing answer':>25}{'empty-line shots':>18}{'their hit share':>19}")
    R = {}
    for p in MODELS:
        r = games(tabledir, f"{p}-am")
        if not r:
            continue
        R[p] = r
        b = {k: v for k, v in G[p].items() if k[1] == 6 and k in r}
        f2 = lambda g, f: sum(c[f] for c in g.values()) / len(g)  # noqa: E731
        cell = lambda f: f"{f2(b, f):>6.2f} ->{f2(r, f):>6.2f}"  # noqa: E731
        kpf = lambda g: sum(c['kills'] for c in g.values()) / max(sum(c['fires'] for c in g.values()), 1)  # noqa: E731
        hs = lambda g: 100 * sum(c['empty hit'] for c in g.values()) / max(sum(c['empty'] for c in g.values()), 1)  # noqa: E731
        say(f"{p:9}{cell('kills'):>15}{cell('hinted'):>15}{cell('other'):>15}{f2(b, 'answers'):>6.0f} ->{f2(r, 'answers'):>4.0f}"
            f"{f2(b, 'fires'):>8.1f} ->{f2(r, 'fires'):>5.1f}{kpf(b):>14.2f} ->{kpf(r):>5.2f}"
            f"{f2(b, 'empty'):>9.1f} ->{f2(r, 'empty'):>5.1f}{hs(b):>9.0f}% ->{hs(r):>4.0f}%")
    say("")
    say("Under the rule, gap to the mean of Opus and Sol, kills a game (95% interval, maps resampled):")
    say(f"{'player':9}{'all kills':>24}{'hinted':>24}{'other':>24}")
    RM = {p: {f: by_map(R[p], f) for f in ("kills", "hinted", "other")} for p in R}
    rmaps = sorted(RM["Opus"]["kills"])
    rtop = {f: {m: (RM["Opus"][f][m] + RM["Sol"][f][m]) / 2 for m in rmaps} for f in ("kills", "hinted", "other")}
    for p in R:
        if p in ("Opus", "Sol"):
            continue
        cells = []
        for f in ("kills", "hinted", "other"):
            fn = lambda ms, f=f: sum(rtop[f][m] - RM[p][f].get(m, 0) for m in ms) / len(ms)  # noqa: E731
            lo, hi = ci(rmaps, fn)
            cells.append(f"{fn(rmaps):>8.2f} ({lo:5.2f} to {hi:5.2f})")
        say(f"{p:9}{cells[0]:>24}{cells[1]:>24}{cells[2]:>24}")
    (OUT / "gap_account.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main(sys.argv[1])
