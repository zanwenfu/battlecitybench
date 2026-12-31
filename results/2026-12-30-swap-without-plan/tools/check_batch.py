"""Checks one batch of answers before the next starts (no result is computed: only validity). python3 -I check_batch.py ANSWERS N"""
import collections
import json
import sys

r = [json.loads(x) for x in open(sys.argv[1]) if x.strip()]
c = collections.Counter((x["id"], x["version"]) for x in r)
ok = {"answers": len(r) == int(sys.argv[2]), "each once": max(c.values()) == 1, "no error": not any(x["error"] for x in r),
      "one model": {x["model"] for x in r} == {"claude-haiku-5-5"}, "not fake": not any(x["fake"] for x in r), "every move set": all(x["move"] for x in r),
      "three versions a moment": all({v for i, v in c if i == m} == {"A0", "C0", "D0"} for m in {i for i, _ in c})}
print(ok, "ALL OK" if all(ok.values()) else "STOP")
lat = sorted(x["latency_s"] for x in r)
u = collections.Counter()
for x in r:
    for k, v in (x["usage"] or {}).items():
        if isinstance(v, (int, float)):
            u[k] += v
print("retries", sum(x["retries"] or 0 for x in r), "| latency median", lat[len(lat) // 2], "max", lat[-1], "|", r[0]["at"], "to", r[-1]["at"], "|", dict(u))
for x in r[:: len(r) // 4][:4]:
    print(x["id"], x["version"], x["move"], "|", (x["plan"] or "")[:150])
