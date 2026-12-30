"""What I read in a batch before the next one (no model, no key): per model, its answers' lengths, thinking, stop reasons,
retries, latency and cost; per game, how it ended; and a few plans to read by eye.

    python read_batch.py LOG [LOG ...]          (logs or tar.xz archives of logs; a member is read when its name ends .jsonl)
"""
import collections
import json
import random
import sys
import tarfile


def logs(paths):
    for p in paths:
        if p.endswith(".tar.xz"):
            with tarfile.open(p) as t:
                for m in t.getmembers():
                    if m.name.endswith(".jsonl"):
                        yield m.name.rsplit("/", 1)[-1], t.extractfile(m).read().decode()
        else:
            yield p.rsplit("/", 1)[-1], open(p).read()


def answers(rows):
    """(model, decision, cost) for every answer of every seat: solo and duel turns, arena turns (one record a seat)."""
    for r in rows:
        if r.get("type") != "turn":
            continue
        if "decision" in r:
            yield (r["decision"] or {}).get("model"), r["decision"] or {}, r.get("cost_usd") or 0
        if isinstance(r.get("p2"), dict) and "decision" in r["p2"]:
            yield (r["p2"]["decision"] or {}).get("model"), r["p2"]["decision"] or {}, r["p2"].get("cost_usd") or 0


per = collections.defaultdict(lambda: {"n": 0, "out": [], "think": 0, "stop": collections.Counter(), "retries": 0,
                                       "lat": [], "cost": 0.0, "errors": 0, "fallback": 0, "plans": []})
ends = []
for name, text in logs(sys.argv[1:]):
    rows = [json.loads(line) for line in text.splitlines() if line.strip()]
    end = rows[-1] if rows else {}
    ends.append((name, end.get("result"), end.get("turns"), round(end.get("total_cost_usd") or sum(
        s.get("cost_usd") or 0 for s in end.get("seats") or []), 3)))
    for model, d, cost in answers(rows):
        s = per[str(model).replace("global.anthropic.", "").replace("global.openai.", "")]
        s["n"] += 1
        s["out"].append(((d.get("usage") or {}).get("output_tokens")) or 0)
        s["think"] += bool(d.get("thinking"))
        s["stop"][d.get("stop_reason")] += 1
        s["retries"] += d.get("retries") or 0
        s["lat"].append(d.get("latency_s") or 0)
        s["cost"] += cost
        s["errors"] += bool(d.get("error"))
        s["fallback"] += bool(d.get("fallback"))
        if d.get("plan"):
            s["plans"].append(d["plan"])

print(f"{'model':28s} {'answers':>7s} {'out mean':>8s} {'out max':>7s} {'think%':>6s} {'retries':>7s} {'lat s':>6s} {'$/answer':>9s}  stops")
for m, s in sorted(per.items()):
    n = max(1, s["n"])
    print(f"{m:28s} {s['n']:7d} {sum(s['out'])/n:8.0f} {max(s['out'] or [0]):7d} {100*s['think']/n:6.1f} {s['retries']:7d} "
          f"{sum(s['lat'])/n:6.2f} {s['cost']/n:9.5f}  {dict(s['stop'])} errors {s['errors']} fallbacks {s['fallback']}")
print()
for e in sorted(ends):
    print("  ", *e)
print()
rng = random.Random(1)
for m, s in sorted(per.items()):
    for p in rng.sample(s["plans"], min(3, len(s["plans"]))):
        print(f"  {m}: {p[:180]}")
