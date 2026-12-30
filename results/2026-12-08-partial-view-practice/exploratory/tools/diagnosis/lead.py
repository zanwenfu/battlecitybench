"""Lead time: how many turns before the last decision the dead tank knew of its killer, from its own window, and from
a one-turn-late message of the teammate. Also checks on letters and distances."""
import collections, glob, json, statistics, sys
out = sys.argv[1]
res = {}
for arm in ["share_r26", "none_r8", "none_r6", "none_r4", "share_r8"]:
    rows = [json.load(open(f)) for f in sorted(glob.glob(f"{out}/{arm}/*.json"))]
    deaths = [e for r in rows for e in r["events"] if e["kind"] == "death"]
    c = collections.Counter()
    nolet = sum(e["letter"] is None for e in deaths)
    neither_d = []
    for e in deaths:
        s, L = e["slot"], e["lags"]
        own = max([k for k in range(6) if L[k] and L[k]["seen"][s]], default=-1)
        msg = max([k for k in range(5) if L[k + 1] and L[k + 1]["seen"][1 - s]], default=-1)
        if own == -1 and msg == -1:
            c["neither (within 6 turns)"] += 1
        elif own == -1:
            c["message only"] += 1
        elif msg > own:
            c["own, but message earlier"] += 1
        else:
            c["own, message no earlier"] += 1
        c[f"own lead {min(own,5) if own>=0 else 'none'}"] += 1
        # neither within 4 turns: distance to nearest tank at last decision
        if not any(L[k] and L[k]["seen"][s] for k in range(4)) and not any(L[k] and L[k]["seen"][1-s] for k in range(1,5)):
            d = [x for x in L[0]["dist"] if x is not None]
            if d: neither_d.append(min(d))
    res[arm] = dict(c)
    print(arm, len(deaths), "no letter", nolet, dict(sorted(c.items())))
    if neither_d:
        print("   neither(W4): nearest tank distance at last decision, cells: median %.1f, min %.1f, n %d" % (statistics.median(neither_d), min(neither_d), len(neither_d)))
json.dump(res, open(sys.argv[2], "w"), indent=1)
