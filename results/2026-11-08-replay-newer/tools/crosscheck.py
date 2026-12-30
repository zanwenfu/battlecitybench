"""Check that the limited-bullets script games hashed here are exactly the games the per-game summaries describe:
every summary row's log was hashed (and nothing else), and the replayed log's own result is the row's result.
Usage: crosscheck.py PASS.jsonl BULLETS_RESULTS_DIR [OUT.md]   (BULLETS_RESULTS_DIR = results/2026-11-08-limited-bullets)"""
import json, os, sys
from pathlib import Path

rows = [json.loads(x) for x in open(sys.argv[1]) if x.strip()]
folder = Path(sys.argv[2])
groups = {"bullets-scripts-v1": sorted(p for p in (folder / "per-game").glob("*.jsonl") if not p.stem.endswith("-once")),
          "bullets-scripts-v2": sorted((folder / "per-game").glob("*-once.jsonl")),
          "bullets-scripts-v6": sorted((folder / "per-game-v6").glob("*.jsonl"))}
L = ["# Limited-bullets script games: hashed logs against the per-game summaries", "",
     "| Set | Summary rows | Logs hashed | Rows whose log was hashed | Hashed logs with no row | Result the same |", "|---|---|---|---|---|---|"]
ok = True
for name, files in groups.items():
    summary = {}
    for f in files:
        for x in open(f):
            if x.strip():
                r = json.loads(x)
                summary[r["log"]] = r
    hashed = {os.path.basename(r["log"]): r for r in rows if r["set"] == name and not r.get("not_a_game")}
    both = [k for k in summary if k in hashed]
    same = sum(1 for k in both if summary[k]["result"] == hashed[k].get("summary"))
    good = len(both) == len(summary) == len(hashed) == same
    ok &= good
    L.append(f"| {name} | {len(summary)} | {len(hashed)} | {len(both)} | {len(set(hashed) - set(summary))} | {same} |")
L += ["", f"**{'Every summary row matches one hashed log with the same result, and no hashed log is left over.' if ok else 'MISMATCH: see the table.'}**"]
text = "\n".join(L)
if len(sys.argv) > 3:
    Path(sys.argv[3]).write_text(text + "\n")
print(text)
