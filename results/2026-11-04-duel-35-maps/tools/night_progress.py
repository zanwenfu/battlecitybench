"""Progress of running versus sweeps: games done, spend a player, unusable answers, errors, retried requests, and
throttles (answers whose request was retried). Usage: night_progress.py LABEL ..."""
import collections, glob, json, sys
runs = "${BCB_WORK}/repo/runs"
labels = sys.argv[1:]
spend, done, started = collections.Counter(), collections.Counter(), collections.Counter()
errors, unusable, answers, retried = [], collections.Counter(), collections.Counter(), collections.Counter()
for label in labels:
    for path in glob.glob(f"{runs}/*_{label}_*.jsonl"):
        started[label] += 1
        recs = []
        for line in open(path):
            try:
                recs.append(json.loads(line))
            except json.JSONDecodeError:
                pass
        p1 = path.split("_vs_")[0].rsplit("_", 1)[1]
        p2 = path.split("_vs_")[1].split("_stage")[0]
        for t in (r for r in recs if r.get("type") == "turn"):
            for who, part in ((p1, t), (p2, t.get("p2") or {})):
                spend[who] += part.get("cost_usd") or 0
                d = part.get("decision") or {}
                if d:
                    answers[who] += 1
                    unusable[who] += bool(d.get("error"))
                    retried[who] += bool(d.get("retries"))
        errors += [r.get("error", "")[:160] for r in recs if r.get("type") == "error"]
        done[label] += any(r.get("type") == "summary" for r in recs)
who = sorted(answers)
games = " ".join(f"{l} {done[l]}/{started[l]}" for l in labels if started[l])
money = " ".join(f"{w} ${spend[w]:.2f}" for w in who)
bad = " ".join(f"{w} {unusable[w]}/{answers[w]}" for w in who)
retry = " ".join(f"{w} {retried[w]}" for w in who)
print(f"done {games} | spent {money} = ${sum(spend.values()):.2f} | unusable {bad} | errors {len(errors)} {errors[:1]} | retried {retry}")
