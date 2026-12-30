"""Game-level upper bounds on what a one-turn-late sighting message could carry, within the last 4 decision turns."""
import collections, glob, json, statistics, sys
out = sys.argv[1]
W = 4
def load(arm):
    return {(r["map"], r["variation"]): r for r in (json.load(open(f)) for f in glob.glob(f"{out}/{arm}/*.json"))}
def death_adds(e):
    s, L = e["slot"], e["lags"]
    own = max([k for k in range(W) if L[k] and L[k]["seen"][s]], default=-1)
    msg = max([k for k in range(W) if L[k + 1] and L[k + 1]["seen"][1 - s]], default=-1)
    return ("only" if own == -1 and msg >= 0 else "earlier" if msg > own >= 0 else None)
def eagle_told(e):
    return e["side"] == "bot" and any(e["lags"][k] and (e["lags"][k]["seen"][0] or e["lags"][k]["seen"][1]) for k in range(1, W + 1))
full = load("share_r26")
res = {}
for arm in ["none_r8", "none_r6", "none_r4", "share_r8", "share_r26"]:
    g = load(arm)
    lost = [k for k in g if g[k]["result"] != "won"]
    paired = [k for k in lost if full[k]["result"] == "won"]
    def flags(k):
        ev = g[k]["events"]
        d = [death_adds(e) for e in ev if e["kind"] == "death"]
        eg = [eagle_told(e) for e in ev if e["kind"] == "eagle"]
        return {"only": "only" in d, "only_or_earlier": any(d), "eagle_told": any(eg)}
    row = {}
    for name, keys in (("all_losses", lost), ("full_won_arm_lost", paired)):
        f = [flags(k) for k in keys]
        row[name] = {"games": len(keys),
                     "strict (teammate saw a killer the dead tank never saw, or eagle shooter seen a turn early)": sum(x["only"] or x["eagle_told"] for x in f),
                     "generous (also: teammate saw it before the dead tank did)": sum(x["only_or_earlier"] or x["eagle_told"] for x in f)}
    deaths = [e for k in g for e in g[k]["events"] if e["kind"] == "death"]
    c = collections.Counter(death_adds(e) for e in deaths)
    own_d = [e["lags"][0]["dist"][e["slot"]] for e in deaths if not any(e["lags"][k] and e["lags"][k]["seen"][e["slot"]] for k in range(W)) and e["lags"][0]["dist"][e["slot"]] is not None]
    row["deaths_message_adds"] = {"only": c["only"], "earlier": c["earlier"], "none": c[None], "deaths": len(deaths)}
    row["unseen_killer_distance_to_dead_tank"] = {"median": statistics.median(own_d) if own_d else None, "min": min(own_d) if own_d else None, "n": len(own_d)}
    res[arm] = row
    print(arm, json.dumps(row))
json.dump(res, open(sys.argv[2], "w"), indent=1)
