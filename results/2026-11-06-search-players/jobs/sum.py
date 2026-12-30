import json,sys,statistics
for f in sys.argv[1:]:
    rows=[json.loads(l) for l in open(f) if l.strip()]
    n=len(rows)
    if not n: print(f,'empty'); continue
    print(f"{f}: {n} games, won {sum(r['result']=='won' for r in rows)}, kills {sum(r['kills'] for r in rows)/n:.2f}, eagle {sum(r['result']=='eagle' for r in rows)}, lives {sum(r['lives_lost'] for r in rows)/n:.2f}, predicted {sum(bool(r.get('as_predicted')) for r in rows)}, problems {sum(len(r.get('problems') or []) for r in rows)}, search s {statistics.mean(r.get('search_seconds',0) for r in rows):.0f}")
