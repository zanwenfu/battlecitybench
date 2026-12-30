"""Analysis 3 per game: within-game last-life vs earlier stop-and-hold shares (12 games, 0.5 s, live turns).
Also the draft's 'earlier' guess: spare lives 1 vs 2 split on the first 7 games. Usage: python a3_pergame.py <repo>"""
import json, re, sys
from collections import Counter, defaultdict
from math import comb
from pathlib import Path
ROOT = Path(sys.argv[1]); LOGS = ROOT / "results/2026-11-06-new-rules/logs-paid-sample"
SCORE = re.compile(r"^\s*Tank \d+ \(you\): \d+ kills?, destroyed (\d+) times?", re.M)
MODELS = ["sol", "sonnet", "opus", "glm5", "luna", "haiku", "jev"]
g = defaultdict(lambda: defaultdict(Counter)); sp = defaultdict(Counter)
for path in sorted(LOGS.glob("*.jsonl")):
    with open(path) as fh:
        cfg = json.loads(fh.readline())
        if cfg.get("arena_game") != "free-for-all" or cfg["decision_ticks"] != 30: continue
        lab = path.name.split("_")[1]
        for line in fh:
            r = json.loads(line)
            if r["type"] != "turn" or "your action has no effect" in r["prompt"]: continue
            m = cfg["names"][r["player"]]; d = r.get("decision") or {}
            deaths = int(SCORE.search(r["prompt"]).group(1)); s = d.get("move") == "stop" and not d.get("fire")
            life = "last" if deaths == 2 else "earlier"
            g[m][path.name][(life, "n")] += 1; g[m][path.name][(life, "s")] += s
            if lab in ("paid4-rule2-05s", "paid6-rule2"):
                sp[m][(deaths, "n")] += 1; sp[m][(deaths, "s")] += s
for m in MODELS:
    diffs = []
    for name, c in g[m].items():
        if c[("last", "n")] and c[("earlier", "n")]:
            diffs.append(c[("last", "s")] / c[("last", "n")] - c[("earlier", "s")] / c[("earlier", "n")])
    up = sum(x > 0 for x in diffs); dn = sum(x < 0 for x in diffs); n = up + dn
    p = sum(comb(n, k) for k in range(n + 1) if comb(n, k) <= comb(n, up)) / 2 ** n if n else float("nan")
    print(f"{m:7s} games with both: {len(diffs)}; last>earlier in {up}, lower in {dn}, equal {len(diffs)-n}; mean per-game diff {sum(diffs)/len(diffs):+.1%}; two-sided sign p {p:.3f}")
print("first 7 games, by deaths so far (0,1,2):")
for m in MODELS:
    print("  ", m, "; ".join(f"d{k}: {sp[m][(k,'s')]}/{sp[m][(k,'n')]}={sp[m][(k,'s')]/max(1,sp[m][(k,'n')]):.0%}" for k in (0, 1, 2)))
