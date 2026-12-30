"""Parts B, C(a) and D of research_notes/group_additions_plan_2026-11-14.md, read from the logged turn texts (free; no
model; no replay).

    python3 -I results/2026-11-14-group-additions/tools/group_text.py SCRIPT_TEAM_LOGS_DIR     # repo root

B     Team games (Haiku x2, Jev x2, and the careful-script pair): on turns where both teammates have a target, the
      share where it is the same enemy. A target: the enemy LINES OF FIRE names first in the way the answer fires in
      place (no drive), or the enemy whose WHERE TO SHOOT FROM spot the answer drives to (same way, within 0.5 cells,
      then facing the listed way).
C(a)  Team games and the 54 one-against-two games (the two teammates only): every answer sorted by what LINES OF FIRE
      names first in the way the tank faces at the start of the answer (the teammate; an enemy with a clear shot;
      anything else), and the share that fire in place without turning.
D     The free-for-all moments of results/2026-11-13-ffa-targets (two or more targets offered, one chosen), with two
      more candidate rules: the first target listed in the text, and the clear shot the tank already faces.
Intervals: games resampled (a team game or free-for-all game is one map), 10,000 draws, seed 1.
Writes results/2026-11-14-group-additions/outputs/group_text.txt.
"""
import glob
import importlib.util
import json
import random
import re
import sys
import tarfile
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
R = ROOT / "results"
OUT = Path(__file__).resolve().parents[1] / "outputs"
DIRS = ("up", "down", "left", "right")
YOU = re.compile(r"^YOU \((?:P[12]|tank \d+)\): row [0-9.]+, col [0-9.]+, facing (up|down|left|right)", re.M)
LOF_LINE = re.compile(r"^\s+(up|down|left|right)\s+-> (.*)$")
LOF_ENEMY = re.compile(r"^enemy ([A-Z]+|\d+) \(.*?\) at [0-9.]+ cells, clear shot")
SPOT = re.compile(r"^\s+Enemy ([A-Z]+|\d+) \(.*?\): drive (up|down|left|right) ([0-9.]+) cells to [^,]+, then face "
                  r"(up|down|left|right): clear shot")


def section(text, name):
    i = text.find("\n" + name)
    if i < 0:
        return []
    return text[i + 1:].split("\n\n")[0].split("\n")[1:]


def lof(text):
    out = {}
    for line in section(text, "LINES OF FIRE"):
        if m := LOF_LINE.match(line):
            out[m.group(1)] = m.group(2)
    return out


def target(text, d):
    """The enemy an answer goes for, or None."""
    if not text or not d:
        return None
    f = YOU.search(text)
    mv, cells, tf, fire = d.get("move") or "stop", d.get("cells"), d.get("then_face"), d.get("fire")
    lines = lof(text)
    if fire and mv not in DIRS:
        way = mv[5:] if mv.startswith("face_") else (f.group(1) if f else None)
        if way and (m := LOF_ENEMY.match(lines.get(way, ""))):
            return m.group(1)
    if mv in DIRS and cells is not None:
        for line in section(text, "WHERE TO SHOOT FROM"):
            if (m := SPOT.match(line)) and m.group(2) == mv and abs(float(m.group(3)) - cells) <= 0.5 and tf == m.group(4):
                return m.group(1)
    return None


def first_hit(text):
    """What LINES OF FIRE names first in the way the tank faces: 'teammate', 'enemy' (a clear shot) or 'other'."""
    f = YOU.search(text or "")
    if not f:
        return None
    t = lof(text).get(f.group(1), "")
    if t.startswith("YOUR TEAMMATE"):
        return "teammate"
    if LOF_ENEMY.match(t):
        return "enemy"
    return "other"


def fires_in_place(text, d):
    f = YOU.search(text or "")
    mv = (d or {}).get("move") or "stop"
    return bool((d or {}).get("fire")) and (mv == "stop" or (f is not None and mv == f"face_{f.group(1)}"))


def boot(groups, fn, n=10_000):
    keys = sorted(groups)
    rnd = random.Random(1)
    xs = []
    for _ in range(n):
        v = fn([groups[keys[rnd.randrange(len(keys))]] for _ in keys])
        if v is not None:
            xs.append(v)
    xs.sort()
    return xs[int(0.025 * len(xs))], xs[int(0.975 * len(xs)) - 1]


def team_games(script_dir):
    sets = {"Haiku x2": sorted(glob.glob(str(ROOT / "runs/*_team-haiku_anthropic-claude-haiku-5-5_turn_stage*_seed6.jsonl"))),
            "Jev x2": sorted(glob.glob(str(ROOT / "runs/*_team-jev_typesafe-jev-1.14.0_turn_stage*_seed6.jsonl"))),
            "script x2": sorted(glob.glob(str(Path(script_dir) / "team-script_none_turn_stage*_seed6.jsonl")))}
    for label, files in sets.items():
        assert len(files) == 35, (label, len(files))
        for f in files:
            recs = [json.loads(x) for x in open(f)]
            turns = [r for r in recs if r["type"] == "turn"]
            yield label, recs[0]["stage"], [((t.get("prompt"), t.get("decision")), (t["p2"].get("prompt"), t["p2"].get("decision")))
                                              for t in turns]


def arena_games(rule):
    names = {}
    for r in map(json.loads, open(R / "2026-11-12-heldout/outputs/arena_trace.jsonl")):
        if r["rule"] == rule:
            names[r["game"]] = r["names"]
    seen = set()

    def emit(name, text):
        if name in seen:
            return None
        seen.add(name)
        return name, names[name], [json.loads(x) for x in text.splitlines()]
    for p in sorted((R / "2026-11-06-new-rules/logs-paid-sample").glob("*.jsonl")):
        if p.name in names and (g := emit(p.name, p.read_text())):
            yield g
    with tarfile.open(R / "2026-11-09-full-package/logs/full-results.tar.xz") as tar:
        for m in sorted(tar.getmembers(), key=lambda m: m.name):
            n = m.name.rsplit("/", 1)[-1]
            if n in names and m.isfile() and (g := emit(n, tar.extractfile(m).read().decode())):
                yield g
    assert len(seen) == len(names), (rule, len(seen), len(names))


def main(script_dir):
    L = []
    say = L.append
    # ---- B and C(a), team games
    same = defaultdict(dict)          # label -> map -> [same, both]
    heed = defaultdict(lambda: defaultdict(lambda: defaultdict(lambda: [0, 0])))  # label -> map -> kind -> [fired, n]
    for label, stage, turns in team_games(script_dir):
        s = same[label].setdefault(stage, [0, 0])
        for (p1, d1), (p2, d2) in turns:
            t1, t2 = target(p1, d1), target(p2, d2)
            if t1 and t2:
                s[0] += t1 == t2
                s[1] += 1
            for p, d in ((p1, d1), (p2, d2)):
                k = first_hit(p)
                if k:
                    c = heed[label][stage][k]
                    c[0] += fires_in_place(p, d)
                    c[1] += 1
    say("B. Team games: on turns where both teammates go for a target, the share where it is the same enemy")
    shares = {}
    for label in ("Haiku x2", "Jev x2", "script x2"):
        g = same[label]
        fn = lambda gs: (100 * sum(x[0] for x in gs) / sum(x[1] for x in gs)) if sum(x[1] for x in gs) else None  # noqa: E731
        v = fn(list(g.values()))
        lo, hi = boot(g, fn)
        shares[label] = (v, g)
        say(f"  {label:10} {v:5.1f}% ({lo:.1f} to {hi:.1f}) of {sum(x[1] for x in g.values())} turns")
    for label in ("Haiku x2", "Jev x2"):
        a, b = shares[label][1], shares["script x2"][1]
        keys = sorted(set(a) & set(b))
        fn = lambda ks: (lambda x, y: None if not x[1] or not y[1] else 100 * x[0] / x[1] - 100 * y[0] / y[1])(  # noqa: E731
            [sum(a[k][0] for k in ks), sum(a[k][1] for k in ks)], [sum(b[k][0] for k in ks), sum(b[k][1] for k in ks)])
        lo, hi = boot({k: k for k in keys}, fn)
        say(f"  {label} minus the script pair: {fn(keys):+.1f} points ({lo:+.1f} to {hi:+.1f})")
    say("")
    say("C(a). Firing in place without turning, by what LINES OF FIRE names first in the way the tank faces")
    for label in ("Haiku x2", "Jev x2", "script x2"):
        cells = []
        for k in ("teammate", "enemy", "other"):
            fired = sum(heed[label][m][k][0] for m in heed[label])
            n = sum(heed[label][m][k][1] for m in heed[label])
            fn = lambda gs, k=k: (100 * sum(g[k][0] for g in gs) / sum(g[k][1] for g in gs)) if sum(g[k][1] for g in gs) else None  # noqa: E731
            lo, hi = boot(heed[label], fn) if n else (0, 0)
            cells.append(f"{k} first: {100 * fired / max(n, 1):5.1f}% ({lo:.1f} to {hi:.1f}) of {n}")
        say(f"  {label:10} " + "; ".join(cells))
    # one against two: the two teammates only
    heed2 = defaultdict(lambda: defaultdict(lambda: defaultdict(lambda: [0, 0])))
    for name, players, recs in arena_games("one-against-two"):
        for r in recs:
            if r.get("type") != "turn" or not r.get("prompt"):
                continue
            k = first_hit(r["prompt"])
            if k is None or "YOUR TEAMMATE" not in r["prompt"] and "your teammate" not in r["prompt"]:
                continue
            who = players[r["player"]]
            c = heed2[who][name][k]
            c[0] += fires_in_place(r["prompt"], r.get("decision"))
            c[1] += 1
    say("  One against two, the two teammates (answers whose text has a teammate):")
    for who in sorted(heed2):
        cells = []
        for k in ("teammate", "enemy", "other"):
            fired = sum(heed2[who][g][k][0] for g in heed2[who])
            n = sum(heed2[who][g][k][1] for g in heed2[who])
            cells.append(f"{k} first: {100 * fired / max(n, 1):5.1f}% of {n}")
        say(f"    {who:7} " + "; ".join(cells))
    say("")
    # ---- D, free-for-all
    spec = importlib.util.spec_from_file_location("ffa_targets", R / "2026-11-13-ffa-targets/tools/ffa_targets.py")
    FT = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(FT)
    rows = []
    for name, players, recs in arena_games("free-for-all"):
        for r in recs:
            if r.get("type") != "turn" or not r.get("prompt"):
                continue
            m = FT.moment(r["prompt"], r.get("decision") or {})
            if m is None or m["chosen"] is None:
                continue
            p = r["prompt"]
            order = []
            for line in section(p, "LINES OF FIRE"):
                if (mm := LOF_LINE.match(line)) and (e := LOF_ENEMY.match(mm.group(2))) and int(e.group(1)) not in order:
                    order.append(int(e.group(1)))
            for line in section(p, "WHERE TO SHOOT FROM"):
                if (s := SPOT.match(line)) and int(s.group(1)) not in order:
                    order.append(int(s.group(1)))
            f = YOU.search(p)
            faced = None
            if f and (e := LOF_ENEMY.match(lof(p).get(f.group(1), ""))):
                faced = int(e.group(1))
            rows.append(dict(m, game=name, first=order[0] if order else None, faced=faced))
    say(f"D. Free-for-all: {len(rows)} moments with two or more targets offered and one chosen")
    by_game = defaultdict(list)
    for r in rows:
        by_game[r["game"]].append(r)
    for a, b in (("nearest", "first"), ("nearest", "faced")):
        sel = {g: [r for r in rs if r[a] is not None and r[b] is not None and r[a] != r[b]] for g, rs in by_game.items()}
        n = sum(len(v) for v in sel.values())
        fa = lambda gs, a=a: (100 * sum(r["chosen"] == r[a] for g in gs for r in g) / sum(len(g) for g in gs)) if sum(len(g) for g in gs) else None  # noqa: E731
        fb = lambda gs, b=b: (100 * sum(r["chosen"] == r[b] for g in gs for r in g) / sum(len(g) for g in gs)) if sum(len(g) for g in gs) else None  # noqa: E731
        va, vb = fa(list(sel.values())), fb(list(sel.values()))
        ia, ib = boot(sel, fa), boot(sel, fb)
        say(f"  where the {a} and the {b} differ ({n} moments): {a} chosen {va:.1f}% ({ia[0]:.1f} to {ia[1]:.1f}), "
            f"{b} chosen {vb:.1f}% ({ib[0]:.1f} to {ib[1]:.1f})")
    agree = sum(r["nearest"] == r["first"] for r in rows)
    say(f"  the nearest is also the first listed in {agree} of {len(rows)} moments ({100 * agree / len(rows):.1f}%)")
    OUT.mkdir(exist_ok=True)
    (OUT / "group_text.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main(sys.argv[1])
