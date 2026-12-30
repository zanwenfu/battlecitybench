"""The opponent games with all seven models (free: no model, no key). Exploratory: chosen after the games were seen.

    nice -n 10 python3 results/2026-11-09-full-package/tools/opponents7.py      # from the repo root

1. Duels: for the pairs that play alone ties (within 0.5 kills a game in Table 1), how many maps each side is ahead on (net
   wins over the map's two games), with a two-sided sign test.
2. Free-for-all (35 games): every pair's paired difference in kills, a two-sided sign-flip test by game (200,000 random
   patterns, seed 1), Holm over the 21 pairs.
3. One against two: Sol's wins against GLM and Jev and against Haiku and Luna, the same 12 maps; Fisher's exact test, and
   the difference by map (map-level means, 10,000 resamples of the 12 maps, seed 1).
Writes results/2026-11-09-full-package/opponents7.md.
"""
import collections
import csv
import glob
import json
import math
import random
import tarfile
from math import comb
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[1]
DUEL_ARCHIVES = sorted(glob.glob(str(ROOT / "results/2026-11-0[34]-*/logs/*.tar.xz"))) + [str(HERE / "logs/full-results.tar.xz")]
DUEL_LABELS = {"v4m-hl", "v4m-lj", "v4m-hj", "d35-hl", "d35-lj", "d35-hj", "top-oh-t", "top-ol-t", "top-oj-t", "top-sh-t",
               "top-sl-t", "top-sj-t", "top-os-t", "top-oh", "top-ol", "top-oj", "top-sh", "top-sl", "top-sj", "top-os",
               "top-sl-r", "jev-r1", "jev-r2", "cut8-r1", "cut8-r2"}  # Table V1's sweeps (make_versus_tables.py)
FINISHED = {"p1", "p2", "draw", "timeout"}
SOLO = {"sol": "gpt-6.1-sol", "opus": "Claude Opus 5.5", "luna": "gpt-6-luna", "haiku": "Claude Haiku 5.5", "jev": "TypeSafe Jev 1.14",
        "sonnet": "Claude Sonnet 5.5", "glm5": "GLM 5 (open weights)"}


def sign_p(k, n):
    """Two-sided exact sign test: k successes of n."""
    if n == 0:
        return 1.0
    tail = sum(comb(n, i) for i in range(0, min(k, n - k) + 1)) / 2 ** n
    return min(1.0, 2 * tail)


def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    adj, run = [0.0] * len(ps), 0.0
    for r, i in enumerate(order):
        run = max(run, (len(ps) - r) * ps[i])
        adj[i] = min(1.0, run)
    return adj


def fisher(a, b, c, d):
    n, r1, c1 = a + b + c + d, a + b, a + c
    pr = lambda x: comb(r1, x) * comb(n - r1, c1 - x) / comb(n, c1)  # noqa: E731
    p0 = pr(a)
    return sum(pr(x) for x in range(max(0, c1 - (n - r1)), min(r1, c1) + 1) if pr(x) <= p0 + 1e-12)


def arena_logs():
    for p in sorted(glob.glob(str(ROOT / "results/2026-11-06-new-rules/logs-paid-sample/*.jsonl"))):
        yield p, open(p).read()
    with tarfile.open(HERE / "logs/full-results.tar.xz") as tar:
        for m in sorted(tar.getmembers(), key=lambda m: m.name):
            if m.name.endswith(".jsonl") and ("-ffa_" in m.name or "-r1_" in m.name):
                yield m.name, tar.extractfile(m).read().decode()


L = ["# The opponent games with all seven models (written by tools/opponents7.py; exploratory)", ""]

# 1. duels
manifests = {}
for p in list(ROOT.glob("results/*/sweeps/*.json")):
    manifests[p.stem] = json.loads(p.read_text())
wanted = {}
for label, m in manifests.items():
    if label in DUEL_LABELS or (label.startswith(("f-samples-", "f-half1-", "f-half2-")) and m["games"] and "p1" in m["games"][0]):
        for g in m["games"]:
            wanted[g["log"]] = g
games, seen = [], set()
for archive in DUEL_ARCHIVES:
    with tarfile.open(archive) as tar:
        for member in tar.getmembers():
            name = member.name.rsplit("/", 1)[-1]
            if name in wanted and member.isfile() and name not in seen:  # some logs are in two archives
                seen.add(name)
                end = json.loads(tar.extractfile(member).read().decode().rstrip("\n").rsplit("\n", 1)[-1])
                if end.get("type") == "summary" and not end.get("api_error") and end["result"] in FINISHED:
                    g = wanted[name]
                    games.append((g["stage"], g["p1"]["name"], g["p2"]["name"], end["result"]))
pairs = collections.Counter(frozenset(g[1:3]) for g in games)
assert len(pairs) == 21 and len(games) == 1470, (len(pairs), len(games))
solo = collections.defaultdict(list)
with open(ROOT / "results/paper/per_game.csv", newline="") as f:
    for r in csv.DictReader(f):
        if r["table"] == "common105":
            solo[r["player"]].append(int(r["kills"]))
alone = {m: sum(solo[n]) / len(solo[n]) for m, n in SOLO.items()}
L += ["## 1. Duels: the pairs that play alone ties, map by map", "",
      "Pairs within 0.5 kills a game alone (Table 1). A map counts for the side with more wins over its two games (one from each side).", "",
      "| Pair (kills alone) | Decided games won | Maps ahead / behind / even | Sign test p |", "|---|---|---|---|"]
for a, b in sorted(((a, b) for a in SOLO for b in SOLO if a < b and abs(alone[a] - alone[b]) < 0.5), key=lambda x: -alone[x[0]]):
    pg = [g for g in games if {g[1], g[2]} == {a, b}]
    win = lambda g, m: (g[3] == "p1" and g[1] == m) or (g[3] == "p2" and g[2] == m)  # noqa: E731
    wa, wb = sum(win(g, a) for g in pg), sum(win(g, b) for g in pg)
    net = collections.Counter()
    for g in pg:
        net[g[0]] += win(g, a) - win(g, b)
    ahead, behind = sum(v > 0 for v in net.values()), sum(v < 0 for v in net.values())
    first, second = (a, b) if wa >= wb else (b, a)
    k1, k2 = (ahead, behind) if first == a else (behind, ahead)
    L.append(f"| {first} over {second} ({alone[first]:.1f}, {alone[second]:.1f}) | {max(wa, wb)}-{min(wa, wb)} | {k1} / {k2} / "
             f"{35 - ahead - behind} | {sign_p(k1, k1 + k2):.4f} |")

# 2. the free-for-all
arena = []
for _, text in arena_logs():
    rows = [json.loads(x) for x in text.splitlines() if x.strip()]
    c = rows[0]
    if c.get("arena_game") != "free-for-all" or c.get("decision_ticks") != 30:
        continue
    end = [r for r in rows if r["type"] == "summary"][-1]
    kills = {c["names"][i]: (sum(s["kills"].values()) if isinstance(s["kills"], dict) else s["kills"]) for i, s in enumerate(end["seats"])}
    arena.append((int(c["stage"]), kills))
assert len(arena) == 35 and len({s for s, _ in arena}) == 35
names = list(SOLO)
mean = {m: sum(k[m] for _, k in arena) / 35 for m in names}
order = sorted(names, key=lambda m: -mean[m])
rng = random.Random(1)
tests = []
for i, a in enumerate(order):
    for b in order[i + 1:]:
        d = [k[a] - k[b] for _, k in arena]
        obs = sum(d)
        hits = sum(abs(sum(x if rng.random() < 0.5 else -x for x in d)) >= abs(obs) - 1e-12 for _ in range(200_000))
        tests.append((a, b, obs / 35, (hits + 1) / 200_001))
adj = holm([t[3] for t in tests])
L += ["", "## 2. The free-for-all, 35 games: every pair, Holm over 21", "",
      "Paired by game (kills of the row minus the column); two-sided sign-flip by game, 200,000 random patterns, seed 1.", "",
      "| Pair | Kills a game, difference | p | Holm | Clear after Holm |", "|---|---|---|---|---|"]
for (a, b, dmean, p), h in zip(tests, adj):
    L.append(f"| {a} over {b} | {dmean:+.2f} | {p:.4f} | {h:.4f} | {'**yes**' if h < 0.05 else 'no'} |")
L.append(f"\nClear after Holm: {sum(h < 0.05 for h in adj)} of 21 pairs.")

# 3. one against two
r1 = []
for _, text in arena_logs():
    rows = [json.loads(x) for x in text.splitlines() if x.strip()]
    c = rows[0]
    if c.get("arena_game") != "one-against-two" or c.get("decision_ticks") != 30:
        continue
    end = [r for r in rows if r["type"] == "summary"][-1]
    team = {c["names"][i]: s["team"] for i, s in enumerate(end["seats"])}
    r1.append((int(c["stage"]), "weak" if "glm5" in c["names"] else "mid", end.get("winning_team") == team["sol"]))
weak, mid = [g for g in r1 if g[1] == "weak"], [g for g in r1 if g[1] == "mid"]
maps = sorted({g[0] for g in weak})
assert maps == sorted({g[0] for g in mid}) and len(maps) == 12
a, b = sum(g[2] for g in weak), sum(g[2] for g in mid)
per = {m: (sum(g[2] for g in weak if g[0] == m) / sum(1 for g in weak if g[0] == m),
           sum(g[2] for g in mid if g[0] == m) / sum(1 for g in mid if g[0] == m)) for m in maps}
diff = sum(x - y for x, y in per.values()) / 12
rng = random.Random(1)
draws = sorted(sum(per[m][0] - per[m][1] for m in (rng.choice(maps) for _ in maps)) / 12 for _ in range(10_000))
L += ["", "## 3. One against two on the same 12 maps", "",
      f"Sol won {a} of {len(weak)} against GLM and Jev ({a / len(weak):.0%}) and {b} of {len(mid)} against Haiku and Luna "
      f"({b / len(mid):.0%}); Fisher's exact p {fisher(a, len(weak) - a, b, len(mid) - b):.4f}. By map (each map's win share, "
      f"then the mean over the 12 maps): {diff:+.0%} (95% range {draws[250]:+.0%} to {draws[9749]:+.0%}, resampling maps)."]
(HERE / "opponents7.md").write_text("\n".join(L) + "\n")
print("\n".join(L))
