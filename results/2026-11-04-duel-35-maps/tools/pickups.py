"""How often model duels (mirrored rules) reached a power-up at all, and turns where both sides were blocked by each
other while one took a power-up and the other took none (the double-pickup case)."""
import glob, json, re, sys
labels = sys.argv[1:]
games = withpick = suspect = 0
for lab in labels:
    for f in glob.glob(f"${BCB_WORK}/repo/runs/*_{lab}_*.jsonl"):
        recs = []
        for line in open(f):
            try:
                recs.append(json.loads(line))
            except json.JSONDecodeError:
                pass
        if not recs or recs[-1].get("type") != "summary" or recs[-1].get("api_error"):
            continue
        games += 1
        turns = [r for r in recs if r.get("type") == "turn"]
        took = [t for t in turns if "power-up" in t.get("outcome", "") or "power-up" in t.get("p2", {}).get("outcome", "")]
        withpick += bool(took)
        for t in took:
            a, b = t.get("outcome", ""), t.get("p2", {}).get("outcome", "")
            if "blocked by a tank" in a and "blocked by a tank" in b and (("took" in a) != ("took" in b)):
                suspect += 1
                print("  possible double pickup:", f.split("/")[-1][16:80], "turn", t["turn"], "|", a[:80], "|", b[:80])
print(f"{games} finished model duels; {withpick} with any power-up taken; {suspect} turns like the double pickup")
