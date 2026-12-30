"""The listed Duke logs read for the first time (plan sections 3.3, 5.2 and 5.6): for each of the 4,251, its bytes
(SHA-256 and size against the list), its kind from the config, and its turns and checkpoints counted as scan.py counts
them. Run in every run, before any replay; the kinds feed the break check.

    python3 -I duke_counts.py LIST DUKE_ROOT OUTDIR
Writes OUTDIR/duke_logs.tsv (one row per log) and OUTDIR/duke_counts.tsv (by family, the columns of checkpoints.tsv),
and prints the logs without a checkpoint on every turn. Exit 1 if a log is missing, unreadable or not the listed size.
"""
import collections, hashlib, os, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import a2common as A  # noqa: E402

lst, root, out = A.read_tsv(sys.argv[1]), sys.argv[2], sys.argv[3]
os.makedirs(out, exist_ok=True)
rows, bad = [], []
for r in (r for r in lst if r["where"] == "duke"):
    try:
        data = Path(root, r["member"]).read_bytes()
    except OSError as e:
        bad.append((r["member"], type(e).__name__))
        continue
    cfg = A.first_record(data)
    turns, chk = A.checkpoints(cfg, data) if cfg else (None, None)
    row = {"member": r["member"], "bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(), "tier": r["tier"],
           "folder": r["folder"], "family": r["family"], "kind": A.kind_of(cfg) if cfg else "(no config)",
           "turns": turns, "checkpoints": chk, "complete": A.last_type(data) == "summary"}
    if str(row["bytes"]) != r["sha256_or_bytes"]:
        bad.append((r["member"], f'{row["bytes"]} bytes, listed {r["sha256_or_bytes"]}'))
    if cfg is None:
        bad.append((r["member"], "no config record first"))
    rows.append(row)
cols = list(rows[0]) if rows else []
with open(os.path.join(out, "duke_logs.tsv"), "w") as f:
    f.write("\t".join(cols) + "\n")
    for row in rows:
        f.write("\t".join(str(row[c]) for c in cols) + "\n")
fam = collections.OrderedDict()
for row in rows:
    fam.setdefault((row["tier"], row["folder"], row["family"]), []).append(row)
with open(os.path.join(out, "duke_counts.tsv"), "w") as f:
    f.write("tier\tfolder\tfamily\tlogs\tno_turn\tturns_no_checkpoint\tsome_turns_without\tall_turns_with\tkinds\n")
    for (t, fo, fa), rs in fam.items():
        z = sum(1 for r in rs if r["turns"] == 0)
        nc = sum(1 for r in rs if r["turns"] and not r["checkpoints"])
        part = sum(1 for r in rs if r["turns"] and r["checkpoints"] and r["checkpoints"] < r["turns"])
        full = sum(1 for r in rs if r["turns"] and r["checkpoints"] == r["turns"])
        kinds = ";".join(f"{k}={n}" for k, n in sorted(collections.Counter(r["kind"] for r in rs).items()))
        f.write(f"{t}\t{fo}\t{fa}\t{len(rs)}\t{z}\t{nc}\t{part}\t{full}\t{kinds}\n")
without = [r for r in rows if not r["turns"] or r["checkpoints"] != r["turns"]]
print(f"Duke logs read: {len(rows)}; without a checkpoint on every turn: {len(without)}; problems: {len(bad)}")
for r in without[:20]:
    print("  no full checkpoints:", r["member"], r["turns"], r["checkpoints"])
for b in bad[:20]:
    print("  PROBLEM:", *b)
sys.exit(1 if bad else 0)
