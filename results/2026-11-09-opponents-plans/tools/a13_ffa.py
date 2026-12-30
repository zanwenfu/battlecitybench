"""Analyses 1 and 3: free-for-all (Rule 2) kills vs solo order; holding still on the last life.

Read-only. Usage: python a13_ffa.py <repo root>
"""
import csv, itertools, json, re, sys
from collections import defaultdict, Counter
from pathlib import Path

ROOT = Path(sys.argv[1])
LOGS = ROOT / "results/2026-11-06-new-rules/logs-paid-sample"
MODELS = ["sol", "opus", "sonnet", "luna", "glm5", "haiku", "jev"]
SOLO_NAME = {"sol": "gpt-6.1-sol", "opus": "Claude Opus 5.5", "sonnet": "Claude Sonnet 5.5", "luna": "gpt-6-luna",
             "glm5": "GLM 5 (open weights)", "haiku": "Claude Haiku 5.5", "jev": "TypeSafe Jev 1.14"}

# solo kills a game, common105
solo = defaultdict(list)
for r in csv.DictReader(open(ROOT / "results/paper/per_game.csv")):
    if r["table"] == "common105":
        solo[r["player"]].append(float(r["kills"]))
solo_k = {m: sum(solo[SOLO_NAME[m]]) / len(solo[SOLO_NAME[m]]) for m in MODELS}
solo_n = {m: len(solo[SOLO_NAME[m]]) for m in MODELS}

YOU_RE = re.compile(r"^YOU \(tank (\d+)\):.*spare lives (\d+)", re.M)

games = []
hold = defaultdict(lambda: Counter())  # model -> counter of (life, kind)
hold_by_game = defaultdict(lambda: defaultdict(Counter))
unparsed = Counter()
fires = Counter(); answers = Counter()
for path in sorted(LOGS.glob("*.jsonl")):
    with open(path) as fh:
        first = json.loads(fh.readline())
        if first.get("arena_game") != "free-for-all" or first.get("decision_ticks") != 30:
            continue
        names = first["names"]
        summary = None
        for line in fh:
            if not line.strip():
                continue
            r = json.loads(line)
            if r["type"] == "summary":
                summary = r
            elif r["type"] == "turn":
                m = names[r["player"]]
                d = r.get("decision") or {}
                mo = YOU_RE.search(r.get("prompt") or "")
                if not mo:
                    unparsed[m] += 1
                    continue
                assert int(mo.group(1)) == r["player"] + 1, (path.name, r["turn"])
                life = "last" if int(mo.group(2)) == 0 else "earlier"
                move = d.get("move"); fire = bool(d.get("fire"))
                answers[m] += 1; fires[m] += fire
                hold[m][(life, "n")] += 1
                if move == "stop" and not fire:
                    hold[m][(life, "stop_nofire")] += 1
                    if not d.get("then_face") and not d.get("face"):
                        hold[m][(life, "stop_nofire_noturn")] += 1
                hold_by_game[m][path.name][(life, "n")] += 1
                if move == "stop" and not fire:
                    hold_by_game[m][path.name][(life, "stop_nofire")] += 1
                if d.get("error"):
                    hold[m][(life, "error")] += 1
    seats = summary["seats"]
    kills = {names[i]: (sum(s["kills"].values()) if isinstance(s["kills"], dict) else s["kills"]) for i, s in enumerate(seats)}
    kt = {names[i]: s.get("kills_total") for i, s in enumerate(seats)}
    games.append({"log": path.name, "map": int(first["stage"]), "kills": kills, "kt": kt, "result": summary["result"]})

print(f"free-for-all games at 0.5 s: {len(games)}; maps {sorted(g['map'] for g in games)}")
ffa = {m: sum(g["kills"][m] for g in games) / len(games) for m in MODELS}
assert all(g["kills"] == g["kt"] for g in games), "kills dict vs kills_total differ"
print("\nAnalysis 1: kills a game")
for m in sorted(MODELS, key=lambda m: -ffa[m]):
    print(f"  {m:7s} ffa {ffa[m]:.4f} (total {sum(g['kills'][m] for g in games)})  solo {solo_k[m]:.4f} (n={solo_n[m]})")


def ranks(x):
    order = sorted(range(len(x)), key=lambda i: x[i])
    r = [0.0] * len(x); i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and x[order[j + 1]] == x[order[i]]:
            j += 1
        for k in range(i, j + 1):
            r[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return r


def pearson(a, b):
    ma, mb = sum(a) / len(a), sum(b) / len(b)
    c = sum((x - ma) * (y - mb) for x, y in zip(a, b))
    return c / (sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b)) ** 0.5


a = [ffa[m] for m in MODELS]; b = [solo_k[m] for m in MODELS]
ra, rb = ranks(a), ranks(b)
rho = pearson(ra, rb)
# exact permutation over all 7! orderings of one rank vector
perms = list(itertools.permutations(rb))
vals = [pearson(ra, list(p)) for p in perms]
ge = sum(v >= rho - 1e-12 for v in vals); ab = sum(abs(v) >= abs(rho) - 1e-12 for v in vals)
print(f"  Spearman rho = {rho:.4f}; permutations {len(perms)}; one-sided p = {ge}/{len(perms)} = {ge/len(perms):.4f}; two-sided p = {ab}/{len(perms)} = {ab/len(perms):.4f}")
# Kendall tau too
def kendall(x, y):
    c = d = 0
    for i in range(len(x)):
        for j in range(i + 1, len(x)):
            s = (x[i] - x[j]) * (y[i] - y[j])
            c += s > 0; d += s < 0
    return (c - d) / (len(x) * (len(x) - 1) / 2)
tau = kendall(a, b)
tvals = [kendall(ra, list(p)) for p in perms]
print(f"  Kendall tau = {tau:.4f}; one-sided p = {sum(v >= tau - 1e-12 for v in tvals)/len(perms):.4f}; two-sided p = {sum(abs(v) >= abs(tau) - 1e-12 for v in tvals)/len(perms):.4f}")
print("  rank moves (1 = best):")
fr = {m: 8 - r for m, r in zip(MODELS, ra)}; sr = {m: 8 - r for m, r in zip(MODELS, rb)}
for m in sorted(MODELS, key=lambda m: fr[m]):
    print(f"    {m:7s} solo rank {sr[m]}  ffa rank {fr[m]}  move {sr[m] - fr[m]:+.1f}")
# leave-one-out
for m in MODELS:
    rest = [x for x in MODELS if x != m]
    print(f"    without {m}: rho {pearson(ranks([ffa[x] for x in rest]), ranks([solo_k[x] for x in rest])):.3f}")

print("\nAnalysis 3: holding still (move stop, fire false) by life")
for m in MODELS:
    h = hold[m]
    def sh(life, k):
        n = h[(life, "n")]
        return f"{h[(life, k)]}/{n} = {h[(life, k)] / n:.1%}" if n else "n/a"
    print(f"  {m:7s} last: {sh('last','stop_nofire')}  earlier: {sh('earlier','stop_nofire')}   | no turn either: last {sh('last','stop_nofire_noturn')} earlier {sh('earlier','stop_nofire_noturn')}  | fires {fires[m]}/{answers[m]} = {fires[m]/answers[m]:.1%} errors {h[('last','error')]+h[('earlier','error')]}")
    gl = [(g, c[("last", "stop_nofire")], c[("last", "n")]) for g, c in hold_by_game[m].items() if c[("last", "n")]]
    print(f"           last-life answers by game (stop-nofire/answers): " + ", ".join(f"{g.split('_stage')[1].split('_')[0]}:{s}/{n}" for g, s, n in sorted(gl)))
print("unparsed prompts:", dict(unparsed))
json.dump({"ffa": ffa, "solo": solo_k, "games": games}, open(Path(__file__).parent / "a1_out.json", "w"), indent=1)
