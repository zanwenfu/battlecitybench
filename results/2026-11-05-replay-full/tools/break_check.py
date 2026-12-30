"""Prove the full-state check can fail: replay one game as logged twice, then with one late answer's action changed in a way a tank-only check could miss, and compare the hashes.
Usage: break_check.py LOG.jsonl TOOLS_DIR WORK_DIR"""
import json, sys
from pathlib import Path

sys.path.insert(0, sys.argv[2])
sys.argv, log, work = [sys.argv[0], "", "", ""], Path(sys.argv[1]), Path(sys.argv[3])
from full_state import Hashing, replay


def digest(path):
    problems = replay.verify_log(path)
    return Hashing.last.sha.hexdigest(), problems


recs = [json.loads(x) for x in log.read_text().splitlines() if x.strip()]
a, b = digest(log), digest(log)
print("as logged, twice: same hash", a[0] == b[0], "; replay problems", len(a[1]))
turns = [r for r in recs if r["type"] == "turn"]
for t in reversed(turns[:-1]):  # the latest answer that fired: turn the fire off, and leave the moves alone
    acts = t.get("action") or {}
    if isinstance(acts, dict) and acts.get("fire"):
        acts["fire"] = False
        print("changed: the fire button of turn", t["turn"], "of", len(turns))
        break
else:
    raise SystemExit("no firing answer found")
changed = work / "changed.jsonl"
changed.write_text("".join(json.dumps(r) + "\n" for r in recs))
c = digest(changed)
print("after the change: same hash", c[0] == a[0], "; the usual check's problems", len(c[1]))
changed.unlink()
