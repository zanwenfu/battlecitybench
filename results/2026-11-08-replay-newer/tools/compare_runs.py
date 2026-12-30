"""Compare whole-state passes log by log, set by set. Adapted from results/2026-11-05-replay-full/tools/compare_runs.py
for more than two passes and for passes that cover only some sets (the laptop's).
Usage: compare_runs.py MANIFEST.json OUT.md NAME=PASS.jsonl NAME=PASS.jsonl [NAME=PASS.jsonl ...]
The first two passes are the full ones (two cluster machines); later passes may cover a subset."""
import json, sys
from pathlib import Path

manifest, out = json.loads(Path(sys.argv[1]).read_text()), Path(sys.argv[2])
passes, skips = [], {}
for arg in sys.argv[3:]:
    name, path = arg.split("=", 1)
    rows = [json.loads(x) for x in open(path) if x.strip()]
    skipped = [r for r in rows if r.get("not_a_game")]
    rows = [r for r in rows if not r.get("not_a_game")]
    passes.append((name, {(r["set"], r["source"], r["log"]): r for r in rows}, len(rows)))
    skips.setdefault(name, skipped)
(n1, a, _), (n2, b, _) = passes[0], passes[1]
for name, rows, count in passes:
    assert count == len(rows), f"{name}: {count} rows but {len(rows)} distinct logs"

T = dict(games=0, steps=0, frames=0, same=0, diff=0, err=0, prob=0, nochk=0, bytes_diff=0, lap=0, lap_same=0, lap_diff=0, lap_err=0)
table, issues = [], {"Different": [], "Errors": [], "Checkpoint differences": [], "Log bytes differ between passes": [], "Missing from a pass": [], "Count differs from the manifest": []}
for s in manifest["sets"]:
    keys = sorted(k for k in a if k[0] == s["set"])
    keys2 = {k for k in b if k[0] == s["set"]}
    if set(keys) != keys2:
        issues["Missing from a pass"].append((s["set"], f"{n1} {len(keys)}, {n2} {len(keys2)}"))
    if len(keys) != s["expect"]:
        issues["Count differs from the manifest"].append((s["set"], f"expected {s['expect']}, found {len(keys)}"))
    c = dict(games=len(keys), steps=sum(a[k].get("steps", 0) for k in keys), frames=sum(a[k].get("tick") or 0 for k in keys))
    c["same"] = sum(1 for k in keys if k in b and "digest" in a[k] and a[k]["digest"] == b[k].get("digest"))
    d = [k for k in keys if k in b and "digest" in a[k] and "digest" in b[k] and a[k]["digest"] != b[k]["digest"]]
    e = [(k, x[k]["error"]) for x in (a, b) for k in keys if k in x and "error" in x[k]]
    p = [(k, x[k]["problems"][0]) for x in (a, b) for k in keys if k in x and x[k].get("problems")]
    c.update(diff=len(d), err=len(e), prob=len(p), nochk=sum(1 for k in keys if a[k].get("no_checkpoints")))
    issues["Different"] += d
    issues["Errors"] += e
    issues["Checkpoint differences"] += p
    bd = [k for k in keys for _, x, _ in passes[1:] if k in x and x[k].get("log_sha256") != a[k].get("log_sha256")]
    issues["Log bytes differ between passes"] += bd
    c["bytes_diff"] = len(bd)
    lap = dict(lap=0, lap_same=0, lap_diff=0, lap_err=0)
    for name, x, _ in passes[2:]:
        lk = [k for k in x if k[0] == s["set"]]
        lap["lap"] += len(lk)
        lap["lap_same"] += sum(1 for k in lk if k in a and "digest" in x[k] and x[k]["digest"] == a[k].get("digest") == (b.get(k) or {}).get("digest"))
        ld = [k for k in lk if k in a and "digest" in x[k] and "digest" in a[k] and x[k]["digest"] != a[k]["digest"]]
        lap["lap_diff"] += len(ld)
        issues["Different"] += [(name, k) for k in ld]
        le = [(name, k, x[k]["error"]) for k in lk if "error" in x[k]]
        lap["lap_err"] += len(le)
        issues["Errors"] += le
        issues["Missing from a pass"] += [(name, k) for k in lk if k not in a]
    c.update(lap)
    for key in T:
        T[key] += c[key]
    table.append((s["set"], s["what"], c))

lapname = " + ".join(n for n, _, _ in passes[2:]) or "none"
L = ["# Whole-state replay of the games the first passes did not cover", "",
     f"Passes: {', '.join(f'{n} ({len(x)} games)' for n, x, _ in passes)}. The first two are compared on every game; the later ones on the games they cover.", "",
     f"| Set | Games | Steps hashed | Frames replayed | Same on {n1} and {n2} | Different | Errors | Differ from a logged checkpoint | No checkpoints in the log | Same log bytes in every pass | Hashed on {lapname} | Same there as on both | Different there |",
     "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
for name, what, c in table + [("**All**", "", T)]:
    L.append(f"| {name} | {c['games']:,} | {c['steps']:,} | {c['frames']:,} | {c['same']:,} | {c['diff']} | {c['err']} | {c['prob']} | {c['nochk']} | "
             f"{'yes' if c['bytes_diff'] == 0 else 'NO (' + str(c['bytes_diff']) + ')'} | {c['lap'] or '-'} | {c['lap_same'] if c['lap'] else '-'} | {c['lap_diff'] if c['lap'] else '-'} |")
L += [""] + [f"- **{name}:** {what}" for name, what, _ in table] + [""]
for name, rows in skips.items():
    if rows:
        L += [f"Not game logs, skipped in {name} (no config record first; e.g. per-game summary files packed with the logs): " + ", ".join(f"{r['set']}/{r['log']}" for r in rows), ""]
for title, rows in issues.items():
    if rows:
        L += [f"## {title} ({len(rows)}; first 20)", ""] + [f"- {r}" for r in rows[:20]] + [""]
if not any(issues.values()):
    L += ["No differences, errors, checkpoint mismatches, missing games or count mismatches.", ""]
text = "\n".join(L)
out.write_text(text + "\n")
print(text)
