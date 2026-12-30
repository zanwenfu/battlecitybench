"""Two full-state replay runs, compared log by log. Usage: compare_runs.py RUN1.jsonl RUN2.jsonl [OUT.md]"""
import collections, json, sys
from pathlib import Path
read = lambda p: {(r["archive"], r["log"]): r for r in map(json.loads, open(p))}
a, b = read(sys.argv[1]), read(sys.argv[2])
same = sum(1 for k in a if k in b and "digest" in a[k] and a[k].get("digest") == b[k].get("digest"))
diff = [k for k in a if k in b and "digest" in a[k] and "digest" in b[k] and a[k]["digest"] != b[k]["digest"]]
err = [(k, a[k]["error"]) for k in a if "error" in a[k]]
prob = [(k, a[k]["problems"][0]) for k in a if a[k].get("problems")]
nochk = sum(1 for r in a.values() if r.get("no_checkpoints"))
by = collections.Counter(k[0].split("/")[0] for k in a)
L = ["# Full-state replay of every archived game", "", f"Logs: {len(a)} in run 1, {len(b)} in run 2, in {len(by)} results folders. Steps hashed: {sum(r.get('steps', 0) for r in a.values()):,}.", "",
     f"- **Whole-state hash the same on both machines:** {same} of {len(a)}.", f"- **Different:** {len(diff)}.", f"- **Replay failed with an error:** {len(err)}.",
     f"- **Differs from a logged checkpoint (frame, tank positions, score):** {len(prob)}.", f"- **Logs too old to have checkpoints** (replayed, and hashed on both machines, but nothing logged to compare with): {nochk}.", ""]
for title, rows in (("Different", diff[:20]), ("Errors", err[:20]), ("Checkpoint differences", prob[:20])):
    if rows:
        L += [f"## {title} (first 20)", ""] + [f"- {r}" for r in rows] + [""]
text = "\n".join(L)
if len(sys.argv) > 3:
    Path(sys.argv[3]).write_text(text + "\n")
print(text)
