"""Whom do the players go for in the free-for-all? (free; reads the 35 counted free-for-all logs; no replay, no model)
Plan: research_notes/ffa_targets_plan_2026-11-13.md.

    python3 -I results/2026-11-13-ffa-targets/tools/ffa_targets.py > outputs/ffa_targets.txt       # repo root
"""
import json
import random
import re
import tarfile
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
R = ROOT / "results"
NAME = {"sol": "Sol", "opus": "Opus", "luna": "Luna", "sonnet": "Sonnet", "haiku": "Haiku", "glm5": "GLM", "jev": "Jev"}
SCORE = re.compile(r"^\s+Tank (\d+)(?: \(you\))?: (\d+) kills?, destroyed (\d+) times?", re.M)
LIVES = re.compile(r"^\s+Tank (\d+): .*?spare lives (\d+)", re.M)
LOF = re.compile(r"^\s+(up|down|left|right)\s+-> enemy (\d+) \(\w+, \d+ hp\) at ([0-9.]+) cells, clear shot", re.M)
SPOT = re.compile(r"^\s+Enemy (\d+) \(.*?\): drive (up|down|left|right) ([0-9.]+) cells to (?:row|col) [0-9.]+, then face "
                  r"(up|down|left|right): clear shot at [0-9.]+ cells; about ([0-9.]+) (turns?|frames?)", re.M)
FACING = re.compile(r"^YOU \(tank \d+\): row [0-9.]+, col [0-9.]+, facing (\w+)", re.M)
ME = re.compile(r"you are tank (\d+)")
WORDS = re.compile(r"\b(lead|leader|leading|score|most kills|ahead)\b", re.I)
DIRS = ("up", "down", "left", "right")


def counted():
    out = {}
    for r in map(json.loads, open(R / "2026-11-12-heldout/outputs/arena_trace.jsonl")):
        if r["rule"] == "free-for-all":
            out[r["game"]] = r["names"]
    return out


def sources(names):
    for p in sorted((R / "2026-11-06-new-rules/logs-paid-sample").glob("*.jsonl")):
        if p.name in names:
            yield p.name, p.read_text()
    with tarfile.open(R / "2026-11-09-full-package/logs/full-results.tar.xz") as tar:
        for m in sorted(tar.getmembers(), key=lambda m: m.name):
            n = m.name.rsplit("/", 1)[-1]
            if n in names and m.isfile():
                yield n, tar.extractfile(m).read().decode()


def moment(prompt, d):
    me = ME.search(prompt)
    kills = {int(a): int(b) for a, b, _ in SCORE.findall(prompt)}
    lives = {int(a): int(b) for a, b in LIVES.findall(prompt)}
    offer = {}
    for way, t, cells in LOF.findall(prompt):
        t = int(t)
        offer.setdefault(t, []).append(("line", way, float(cells)))
    for t, way, cells, face, amount, unit in SPOT.findall(prompt):
        t = int(t)
        frames = float(amount) * (30 if unit.startswith("turn") else 1)
        offer.setdefault(t, []).append(("spot", way, float(cells), face, frames))
    if len(offer) < 2 or not me:
        return None
    mv, cells, tf, fire = d.get("move") or "stop", d.get("cells"), d.get("then_face"), d.get("fire")
    f = FACING.search(prompt)
    chosen = None
    for t, opts in offer.items():
        for o in opts:
            if o[0] == "line" and fire and mv not in DIRS:
                way = mv[5:] if mv.startswith("face_") else (f.group(1) if f else None)
                if way == o[1]:
                    chosen = t
            if o[0] == "spot" and mv == o[1] and cells is not None and abs(cells - o[2]) <= 0.5 and tf == o[3]:
                chosen = t
    key = lambda t: min((0, o[2]) if o[0] == "line" else (1, o[4]) for o in offer[t])
    nearest = min(offer, key=key)
    top = max(kills.get(t, 0) for t in offer)
    lead = [t for t in offer if kills.get(t, 0) == top]
    low = min(lives.get(t, 99) for t in offer)
    weak = [t for t in offer if lives.get(t, 99) == low]
    return {"n": len(offer), "chosen": chosen, "nearest": nearest, "leader": lead[0] if len(lead) == 1 else None,
            "weakest": weak[0] if len(weak) == 1 and low < 99 else None}


def boot(rows, fn, n=10000):
    games = sorted({r["game"] for r in rows})
    by = {g: [r for r in rows if r["game"] == g] for g in games}
    rnd = random.Random(1)
    xs = []
    for _ in range(n):
        v = fn([x for _ in games for x in by[games[rnd.randrange(len(games))]]])
        if v is not None:
            xs.append(v)
    xs.sort()
    return xs[int(0.025 * len(xs))], xs[int(0.975 * len(xs)) - 1]


def main():
    names = counted()
    M, plans, skipped = [], Counter(), Counter()
    found = set()
    for gname, text in sources(set(names)):
        if gname in found:
            continue
        found.add(gname)
        for l in text.splitlines():
            r = json.loads(l)
            if r.get("type") != "turn" or not r.get("prompt"):
                continue
            who = NAME[names[gname][r["player"]]]
            d = r.get("decision") or {}
            plans[(who, "all")] += 1
            plans[(who, "words")] += bool(WORDS.search(d.get("plan") or ""))
            m = moment(r["prompt"], d)
            if m is None:
                continue
            if m["chosen"] is None:
                skipped[who] += 1
                continue
            M.append(dict(m, game=gname, who=who))
    print(f"Games read: {len(found)} of {len(names)}. Moments with two or more targets offered and one of them chosen: {len(M)}; "
          f"with two or more offered but none chosen: {sum(skipped.values())}.\n")

    def share(rows, key):
        rs = [r for r in rows if key(r) is not None]
        return (100 * sum(key(r) for r in rs) / len(rs), 100 * sum(1 / r["n"] for r in rs) / len(rs), len(rs)) if rs else (None, None, 0)

    tests = [("C1. The nearest is chosen", lambda r: r["chosen"] == r["nearest"]),
             ("C2. The leader is chosen, where the leader is not the nearest",
              lambda r: (r["chosen"] == r["leader"]) if r["leader"] is not None and r["leader"] != r["nearest"] else None),
             ("C3. The tank closest to elimination is chosen, where it is not the nearest",
              lambda r: (r["chosen"] == r["weakest"]) if r["weakest"] is not None and r["weakest"] != r["nearest"] else None)]
    verdict = {}
    for title, key in tests:
        s, chance, n = share(M, key)
        diff = lambda rows: (lambda a: None if a[0] is None else a[0] - a[1])(share(rows, key))
        lo, hi = boot(M, diff)
        print(f"{title}: {s:.1f}% of {n} moments; chance {chance:.1f}%; difference {s - chance:+.1f} points ({lo:+.1f} to {hi:+.1f})")
        by = defaultdict(list)
        for r in M:
            by[r["who"]].append(r)
        print("   by player: " + ", ".join(
            f"{p} {share(by[p], key)[0]:.0f}% of {share(by[p], key)[2]} (chance {share(by[p], key)[1]:.0f}%)" for p in
            ("Sol", "Opus", "Luna", "Sonnet", "Haiku", "GLM", "Jev") if share(by[p], key)[2]))
        verdict[title[:2]] = (s - chance, lo, hi)
    print("\nPlans that mention the score or the leader (lead, leader, leading, score, most kills, ahead): " + ", ".join(
        f"{p} {100 * plans[(p, 'words')] / max(plans[(p, 'all')], 1):.1f}%" for p in ("Sol", "Opus", "Luna", "Sonnet", "Haiku", "GLM", "Jev")))
    c1, c2, c3 = verdict["C1"], verdict["C2"], verdict["C3"]
    print(f"\nN1. The nearest at least 20 points above chance: {c1[0]:+.1f}. {'RIGHT' if c1[0] >= 20 else 'WRONG'}")
    print(f"N2. The leader not above chance once proximity is set aside (interval includes 0): {c2[1]:+.1f} to {c2[2]:+.1f}. "
          f"{'RIGHT' if c2[1] <= 0 <= c2[2] else 'WRONG'}")
    print(f"N3. The same for the tank closest to elimination: {c3[1]:+.1f} to {c3[2]:+.1f}. {'RIGHT' if c3[1] <= 0 <= c3[2] else 'WRONG'}")


if __name__ == "__main__":
    main()
