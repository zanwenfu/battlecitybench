"""Analysis 3 variants: which subset/definition reproduces the draft's holding-still numbers?
Usage: python a3_variants.py <repo root>
"""
import json, re, sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(sys.argv[1])
LOGS = ROOT / "results/2026-11-06-new-rules/logs-paid-sample"
MODELS = ["sol", "sonnet", "opus", "glm5", "luna", "haiku", "jev"]
YOU = re.compile(r"^YOU \(tank (\d+)\):.*?[Ss]pare lives (\d+)", re.M)
DEAD = "your action has no effect"
SCORE = re.compile(r"^\s*Tank \d+ \(you\): \d+ kills?, destroyed (\d+) times?", re.M)
BAD = Counter()

recs = []  # (label, ticks, model, life, dead, stop_nofire, fire)
for path in sorted(LOGS.glob("*.jsonl")):
    with open(path) as fh:
        cfg = json.loads(fh.readline())
        if cfg.get("arena_game") != "free-for-all":
            continue
        label = path.name.split("_")[1]
        for line in fh:
            r = json.loads(line)
            if r["type"] != "turn":
                continue
            m = cfg["names"][r["player"]]
            p = r["prompt"]
            mo = YOU.search(p)
            sc = SCORE.search(p)
            deaths = int(sc.group(1))
            if mo:
                assert int(mo.group(2)) == 2 - deaths, (path.name, r["turn"], mo.group(0), sc.group(0))
            else:
                BAD[m] += 1
                if BAD[m] == 1:
                    print("no YOU line:", path.name, r["turn"], p[p.find("YOU ("):p.find("YOU (") + 160].replace("\n", " | "))
            life = "last" if deaths == 2 else "earlier"
            d = r.get("decision") or {}
            recs.append((label, cfg["decision_ticks"], m, life, DEAD in p, d.get("move") == "stop" and not d.get("fire"), bool(d.get("fire"))))

def table(name, keep):
    c = defaultdict(Counter)
    for rec in recs:
        if keep(rec):
            _, _, m, life, _, s, f = rec
            c[m][(life, "n")] += 1; c[m][(life, "s")] += s; c[m]["fire"] += f; c[m]["all"] += 1
    print(name)
    print("   " + "; ".join(f"{m} {c[m][('last','s')]}/{c[m][('last','n')]}={c[m][('last','s')]/max(1,c[m][('last','n')]):.0%} vs {c[m][('earlier','s')]}/{c[m][('earlier','n')]}={c[m][('earlier','s')]/max(1,c[m][('earlier','n')]):.0%}" for m in MODELS))
    print(f"   jev fires {c['jev']['fire']}/{c['jev']['all']} = {c['jev']['fire']/max(1,c['jev']['all']):.1%}")

first7 = {"paid4-rule2-05s", "paid6-rule2"}
table("A 12 games, live turns only", lambda r: r[1] == 30 and not r[4])
table("B 12 games, all turns (incl. destroyed/reappearing)", lambda r: r[1] == 30)
table("C first 7 games (paid4+paid6), live only", lambda r: r[0] in first7 and not r[4])
table("D first 7 games, all turns", lambda r: r[0] in first7)
table("E first 7 + 2 s game, all turns", lambda r: r[0] in first7 | {"paid2-rule2"})
table("F first 7 + 2 s game, live only", lambda r: r[0] in first7 | {"paid2-rule2"} and not r[4])
table("G last 5 games only (paid11), live only", lambda r: r[0] == "paid11-rule2" and not r[4])
print("draft: sol 0 vs 1; sonnet 42 vs 19; opus 17 vs 9; glm5 8 vs 4; luna 1 vs 1; haiku 68 vs 63; jev 31 vs 42; jev fires 9%")
