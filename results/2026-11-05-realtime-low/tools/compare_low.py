"""Real time at low effort against the same 35 games at medium (Table 6) and the never-moving tank's turn-mode games. Free: only archived logs.
Run from the repo root: python results/2026-11-05-realtime-low/tools/compare_low.py [OUT.md]"""
import collections, csv, glob, importlib.util, json, re, sys, tarfile
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
spec = importlib.util.spec_from_file_location("cmp", ROOT / "results/2026-11-04-hints-off/tools/compare.py")
cmp = importlib.util.module_from_spec(spec); spec.loader.exec_module(cmp)
rows = list(csv.DictReader(open(ROOT / "results/paper/per_game.csv")))
get = lambda t, p: {int(r["map"]): r for r in rows if r["table"] == t and r["player"] == p and r["variation"] == "6"}
MED_LATENCY = {"opus": 7.5, "sol": 3.8, "luna": 15.5, "haiku": 3.4}  # results/paper/tables.md, Table 6
NAMES = {"opus": "Claude Opus 5.5", "sol": "gpt-6.1-sol", "luna": "gpt-6-luna", "haiku": "Claude Haiku 5.5"}
low = collections.defaultdict(dict)
for a in glob.glob(str(ROOT / "results/2026-11-05-realtime-low/logs/*.tar.xz")):
    with tarfile.open(a) as t:
        for m in t.getmembers():
            if not m.name.endswith(".jsonl"):
                continue
            recs = [json.loads(x) for x in t.extractfile(m).read().decode().splitlines() if x.strip()]
            who = re.search(r"rtl-[a-z0-9]+-(opus|sol|haiku|luna)_", m.name).group(1)
            s = recs[-1]
            if s.get("result") == "error":
                continue
            tn = [r for r in recs if r.get("type") == "turn"]
            low[who][int(s["stage"])] = {"result": s["result"], "kills": sum(s["kills"].values()), "lives": s["deaths"], "seconds": s["game_seconds"], "answers": len(tn),
                                         "lat": sum(r["decision"].get("latency_s") or 0 for r in tn), "cost": (s.get("total_cost_usd") or 0) + (s.get("late_cost_usd") or 0),
                                         "out": sum((r["decision"].get("usage") or {}).get("output_tokens", 0) for r in tn), "think": sum(1 for r in tn if (r["decision"].get("thinking") or "").strip()),
                                         "bad": sum(1 for r in tn if r["decision"].get("error")), "retries": sum(r["decision"].get("retries") or 0 for r in tn)}
turret = get("common105", "Turret (baseline)")
L = ["# Real time at low effort against medium: the same 35 games (every map x variation 6)", "", "Paired by map; low minus medium; 95% interval resamples the 35 maps; exact sign-flip on per-map differences; Holm over the 4 kill tests.", "",
     "| Model | Kills, medium | Kills, low | Difference (95% interval) | p | Holm | Wins, medium | Wins, low | Eagle lost, medium | low | Out of lives, medium | low | Seconds an answer, medium | low | Answers a game, medium | low | Thinking text, low | Cost, low |", "|" + "---|" * 18]
ps, out = [], []
for who, name in NAMES.items():
    assert len(low[who]) == 35, (who, len(low[who]))
    med = get("realtime35", name); assert len(med) == 35
    by = {m: [low[who][m]["kills"] - float(med[m]["kills"])] for m in med}
    lo, hi = cmp.boot(by); p = cmp.sign_flip([v[0] for v in by.values()]); ps.append(p)
    res = lambda d, x: sum(g["result"] == x for g in d.values())
    n = sum(g["answers"] for g in low[who].values())
    medans = sum(float(r["answers"]) for r in med.values())
    out.append((who, name, med, lo, hi, p, n, res, medans, by))
for (who, name, med, lo, hi, p, n, res, medans, by), q in zip(out, cmp.holm(ps)):
    l = low[who]
    L.append(f"| {name} | {sum(float(r['kills']) for r in med.values()) / 35:.2f} | {sum(g['kills'] for g in l.values()) / 35:.2f} | {sum(v[0] for v in by.values()) / 35:+.2f} ({lo:+.2f} to {hi:+.2f}) | {p:.3f} | {q:.3f} | "
             f"{res(med, 'won')} | {res(l, 'won')} | {res(med, 'eagle')} | {res(l, 'eagle')} | {res(med, 'dead')} | {res(l, 'dead')} | {MED_LATENCY[who]} | {sum(g['lat'] for g in l.values()) / n:.1f} | {medans / 35:.1f} | {n / 35:.1f} | "
             f"{100 * sum(g['think'] for g in l.values()) / n:.0f}% | ${sum(g['cost'] for g in l.values()):.2f} |")
L += ["", "## Against the never-moving tank (9.5 kills on these games, in turn mode)", "", "| Model at low effort | Kills | Difference (95% interval) | p |", "|---|---|---|---|"]
for who, name in NAMES.items():
    by = {m: [low[who][m]["kills"] - float(turret[m]["kills"])] for m in turret if m in low[who]}
    lo, hi = cmp.boot(by)
    L.append(f"| {name} | {sum(g['kills'] for g in low[who].values()) / 35:.2f} | {sum(v[0] for v in by.values()) / 35:+.2f} ({lo:+.2f} to {hi:+.2f}) | {cmp.sign_flip([v[0] for v in by.values()]):.4f} |")
L += ["", f"Unusable answers: " + ", ".join(f"{NAMES[w]} {sum(g['bad'] for g in low[w].values())}" for w in NAMES) + "; retried requests: " + ", ".join(f"{NAMES[w]} {sum(g['retries'] for g in low[w].values())}" for w in NAMES) + ".", ""]
text = "\n".join(L)
if len(sys.argv) > 1:
    Path(sys.argv[1]).write_text(text + "\n")
print(text)
