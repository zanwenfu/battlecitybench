"""The delay curve against the models, and a check that the careful script still reads the real-time text as it reads the turn text. Free.
Usage (on the cluster): analyse.py REPO_DIR PER_GAME.jsonl DELAY_LOGS_DIR [OUT.md]"""
import collections, csv, glob, importlib.util, json, sys, tarfile
from pathlib import Path
repo, per_game, logs_dir = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
spec = importlib.util.spec_from_file_location("cmp", repo / "results/2026-11-04-hints-off/tools/compare.py")
cmp = importlib.util.module_from_spec(spec); spec.loader.exec_module(cmp)
rows = list(csv.DictReader(open(repo / "results/paper/per_game.csv")))
get = lambda t, p: {int(r["map"]): r for r in rows if r["table"] == t and r["player"] == p and r["variation"] == "6"}
delay = collections.defaultdict(dict)
for line in open(per_game):
    r = json.loads(line); delay[(r["policy"], r["delay_s"])][r["stage"]] = r
MAPS = sorted(delay[("turret", 0.25)])
assert len(MAPS) == 35
def mean(d, k="kills"): return sum(float(d[m][k]) for m in MAPS) / 35
wins = lambda d: sum(d[m]["result"] == "won" for m in MAPS)
eagle = lambda d: sum(d[m]["result"] == "eagle" for m in MAPS)
turn = {"turret": get("common105", "Turret (baseline)"), "hint-safe": get("common105", "Hint follower, careful (baseline)")}
L = ["# What delay alone costs in real time, with no model", "", "Scripts that read only what a model reads, on Table 6's 35 games (every map x variation 6). Each answer is held back a fixed time. 490 games, no model.", "",
     "| Script | Turn mode | 0.25 s | 0.5 s | 1 s | 2 s | 4 s | 8 s | 16 s |", "|---|---|---|---|---|---|---|---|---|"]
DS = [0.25, 0.5, 1.0, 2.0, 4.0, 8.0, 16.0]
for p, label in (("turret", "Never-moving tank, kills a game"), ("hint-safe", "Careful hint follower, kills a game")):
    L.append(f"| {label} | {mean(turn[p]):.2f} | " + " | ".join(f"{mean(delay[(p, d)]):.2f}" for d in DS) + " |")
    L.append(f"| wins of 35 | {wins(turn[p])} | " + " | ".join(str(wins(delay[(p, d)])) for d in DS) + " |")
    L.append(f"| eagle lost of 35 | {eagle(turn[p])} | " + " | ".join(str(eagle(delay[(p, d)])) for d in DS) + " |")
L += ["", "## Each model against the careful script at the nearest delay", "", "Paired by map; model minus script; 95% interval resamples the maps; exact sign-flip; Holm over these tests. The script was tuned on turn-mode text.", "",
      "| Model and effort | Seconds an answer | Script's delay | Model's kills | Script's kills | Difference (95% interval) | p | Holm |", "|---|---|---|---|---|---|---|---|"]
models = [("Claude Opus 5.5", "medium", 7.5), ("gpt-6.1-sol", "medium", 3.8), ("gpt-6-luna", "medium", 15.5), ("Claude Haiku 5.5", "medium", 3.4), ("Claude Sonnet 5.5", "medium", 1.7), ("GLM 5 (open weights)", "none set", 1.6), ("TypeSafe Jev 1.14", "none", 0.2)]
low = {"Claude Opus 5.5": ("opus", 2.3), "gpt-6.1-sol": ("sol", 3.1), "gpt-6-luna": ("luna", 3.5), "Claude Haiku 5.5": ("haiku", 1.1)}
lowk = collections.defaultdict(dict)
for a in glob.glob(str(repo / "results/2026-11-05-realtime-low/logs/*.tar.xz")):
    with tarfile.open(a) as t:
        for m in t.getmembers():
            if m.name.endswith(".jsonl"):
                recs = [json.loads(x) for x in t.extractfile(m).read().decode().splitlines() if x.strip()]
                s = recs[-1]
                if s.get("result") == "error":
                    continue
                who = next(k for k in ("opus", "sol", "haiku", "luna") if f"-{k}_" in m.name)
                lowk[who][int(s["stage"])] = sum(s["kills"].values())
near = lambda x: min(DS, key=lambda d: abs(d - x))
rowsout, ps = [], []
for name, eff, lat in models:
    med = get("realtime35", name)
    rowsout.append((name, eff, lat, {m: float(med[m]["kills"]) for m in MAPS}))
for name, (who, lat) in low.items():
    if len(lowk[who]) == 35:
        rowsout.append((name, "low", lat, lowk[who]))
for name, eff, lat, k in rowsout:
    d = near(lat); s = delay[("hint-safe", d)]
    by = {m: [k[m] - float(s[m]["kills"])] for m in MAPS}
    ps.append(cmp.sign_flip([v[0] for v in by.values()]))
for (name, eff, lat, k), p, q in zip(rowsout, ps, cmp.holm(ps)):
    d = near(lat); s = delay[("hint-safe", d)]
    by = {m: [k[m] - float(s[m]["kills"])] for m in MAPS}
    lo, hi = cmp.boot(by)
    L.append(f"| {name}, {eff} | {lat} | {d:g} s | {sum(k.values()) / 35:.2f} | {mean(s):.2f} | {sum(v[0] for v in by.values()) / 35:+.2f} ({lo:+.2f} to {hi:+.2f}) | {p:.3f} | {q:.3f} |")
# How the script chose: its plan names each rule it used.
def plans(paths):
    c = collections.Counter()
    for recs in paths:
        for r in recs:
            if r.get("type") == "turn":
                c[(r["decision"].get("plan") or "")[:24]] += 1
    n = sum(c.values())
    return {k: round(100 * v / n, 1) for k, v in c.most_common(8)}, n
def delay_logs(d):
    for p in glob.glob(str(logs_dir / f"delay-hint-safe-{d:g}s_*.jsonl")):
        yield [json.loads(x) for x in open(p) if x.strip()]
def turn_logs():
    with tarfile.open(repo / "results/2026-11-04-baselines/logs/baseline-hint-safe.tar.xz") as t:
        for m in t.getmembers():
            if m.name.endswith("_seed6.jsonl"):
                yield [json.loads(x) for x in t.extractfile(m).read().decode().splitlines() if x.strip()]
L += ["", "## Check: which rule does the careful script use?", "", "Share of answers by the script's own rule name.", ""]
for label, src in [("Turn mode", turn_logs())] + [(f"Real time, {d:g} s", delay_logs(d)) for d in (0.25, 2.0, 16.0)]:
    c, n = plans(src)
    L.append(f"- **{label}** ({n} answers): " + ", ".join(f"{k or '(none)'} {v}%" for k, v in c.items()))
text = "\n".join(L) + "\n"
if len(sys.argv) > 4:
    Path(sys.argv[4]).write_text(text)
print(text)
