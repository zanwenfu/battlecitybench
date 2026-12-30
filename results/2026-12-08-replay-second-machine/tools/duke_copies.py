"""The Duke copy check (plan section 5.6), run 1, before any replay. Every game-named log written on Duke after the cut
(9,182, from the pinned keep list and manifest: duke_after.tsv) and every game log inside the two Duke archives with no
git twin is hashed by its bytes. Each must equal a log in the list or a git log (any log in results/ at the pinned
commit: git_logs.tsv). Anything else is UNMATCHED, and the job stops before pass 1.

    python3 -I duke_copies.py LIST DUKE_ROOT DUKE_AFTER.tsv GIT_LOGS.tsv OUTDIR [EXPECTED_AFTER]
EXPECTED_AFTER (default 9,182) is given only by the laptop dry run, whose fake Duke archive holds a few such logs.
Writes OUTDIR/duke_copies.tsv (one row per file checked), OUTDIR/duke_copies.md and OUTDIR/duke_copies.json.
Exit 1 on any unmatched, missing or wrong-size file.

Amendment 4 (8 Dec 2026): every listed Duke log is read first, and one that cannot be read is reported by name (in the
.md, the .json and on the console) and fails the check. Until then such a log was skipped without a word: it would
only have been missing from the byte comparison. The summary also gives the listed Duke logs read (paths), their
distinct SHA-256 values, and every group of listed Duke logs with the same bytes (all are listed and replayed; counts
are by path, Amendment 4). In the laptop dry run LIST is the dry list, whose Duke logs the fake archive holds.
"""
import collections, hashlib, json, os, sys, tarfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import a2common as A  # noqa: E402

NO_TWIN = ("full/full-samples-half1.tar.xz", "full/full-records.tar.xz")
EXPECT_AFTER = 9182

lst_p, root, after_p, git_p, out = sys.argv[1:6]
EXPECT_AFTER = int(sys.argv[6]) if len(sys.argv) > 6 else EXPECT_AFTER
lst = A.read_tsv(lst_p)
os.makedirs(out, exist_ok=True)
git = {}
for g in A.read_tsv(git_p):
    git.setdefault(g["sha256"], g)
listed = {r["member"] for r in lst if r["where"] == "duke"}
list_sha = {}  # SHA-256 of every listed Duke log, read here
listed_read, unreadable = {}, []   # Amendment 4: a listed Duke log that cannot be read fails the check, by name
for m in sorted(listed):
    try:
        sha = hashlib.sha256(Path(root, m).read_bytes()).hexdigest()
    except OSError as e:
        unreadable.append({"file": m, "error": type(e).__name__})
        continue
    listed_read[m] = sha
    list_sha.setdefault(sha, m)
by_sha = collections.defaultdict(list)
for m, sha in listed_read.items():
    by_sha[sha].append(m)
same_bytes = sorted(sorted(ms) for ms in by_sha.values() if len(ms) > 1)   # groups of listed Duke logs, same bytes
rows = []


def classify(name, data, size_want=None):
    sha = hashlib.sha256(data).hexdigest()
    in_list = name in listed or sha in list_sha
    twin = git.get(sha)
    cls = "in the list" if in_list else ("equals a git log" if twin else "UNMATCHED")
    if size_want is not None and len(data) != size_want:
        cls = "WRONG SIZE"
    rows.append({"file": name, "bytes": len(data), "sha256": sha, "class": cls,
                 "git_twin": (twin["container"] + ("::" + twin["member"] if twin and twin["member"] else "")) if twin else "",
                 "also_equals_git": bool(in_list and twin)})


after = A.read_tsv(after_p)
for a in after:
    try:
        classify(a["path"], Path(root, a["path"]).read_bytes(), int(a["bytes"]))
    except OSError as e:
        rows.append({"file": a["path"], "bytes": "", "sha256": "", "class": "MISSING " + type(e).__name__,
                     "git_twin": "", "also_equals_git": False})
not_logs = collections.Counter()
for arc in NO_TWIN:
    with tarfile.open(Path(root, arc), "r:*") as tf:
        for m in tf:
            if not m.isfile():
                continue
            data = tf.extractfile(m).read()
            if m.name.endswith(".jsonl") and A.first_record(data) is not None:
                classify(arc + "::" + m.name, data)
            else:
                not_logs[(arc, os.path.splitext(m.name)[1] or "(none)")] += 1

cols = ["file", "bytes", "sha256", "class", "git_twin", "also_equals_git"]
with open(os.path.join(out, "duke_copies.tsv"), "w") as f:
    f.write("\t".join(cols) + "\n")
    for r in rows:
        f.write("\t".join(str(r[c]) for c in cols) + "\n")
by = collections.Counter((r["file"].split("/")[0], "archive member" if "::" in r["file"] else "log", r["class"]) for r in rows)
bad = [r for r in rows if r["class"] not in ("in the list", "equals a git log")]
summary = {"after_cut_logs": len(after), "after_cut_expected": EXPECT_AFTER,
           "archive_game_logs": sum(1 for r in rows if "::" in r["file"]),
           "archive_other_files": sum(not_logs.values()), "classes": dict(collections.Counter(r["class"] for r in rows)),
           "bad": len(bad), "listed_duke_logs": len(listed), "listed_duke_logs_read": len(listed_read),
           "listed_duke_distinct_sha256": len(set(listed_read.values())), "listed_unreadable": unreadable,
           "listed_same_bytes": same_bytes,
           "pass": not bad and not unreadable and len(after) == EXPECT_AFTER}
json.dump(summary, open(os.path.join(out, "duke_copies.json"), "w"), indent=1)
L = ["# Duke copies (plan section 5.6)", "",
     f"Game-named Duke logs written after the cut: {len(after)} (expected {EXPECT_AFTER}). Game logs inside the two Duke "
     f"archives with no git twin: {summary['archive_game_logs']}; other files there (not game logs): "
     f"{summary['archive_other_files']}.", "",
     f"Listed Duke logs: {len(listed):,}; read: {len(listed_read):,}; cannot be read: {len(unreadable)}. Their distinct "
     f"SHA-256 values: {summary['listed_duke_distinct_sha256']:,}; listed Duke logs that share their bytes with another "
     f"listed Duke log: {sum(len(g) for g in same_bytes)} in {len(same_bytes)} groups (all listed and replayed; counts "
     f"are by path).", "",
     "| Top folder | What | Class | Files |", "|---|---|---|---|"]
L += [f"| {a} | {b} | {c} | {n:,} |" for (a, b, c), n in sorted(by.items())]
L += ["", "Other files in the two archives: " + (", ".join(f"{a} {e}: {n}" for (a, e), n in sorted(not_logs.items())) or "none"), ""]
L += [f"**{'PASS: every file equals a listed log or a git log, and every listed Duke log was read.' if summary['pass'] else 'STOP: ' + str(len(bad)) + ' files unmatched, missing or of the wrong size, ' + str(len(unreadable)) + ' listed Duke logs that cannot be read (below), or the count is not ' + format(EXPECT_AFTER, ',') + '.'}**", ""]
L += [f"- listed, cannot be read: {u['file']} ({u['error']})" for u in unreadable]
L += [f"- {r['file']}: {r['class']}" for r in bad[:50]]
if len(bad) > 50:
    L += [f"- ... and {len(bad) - 50} more (all in duke_copies.tsv)"]
L += ["", "Listed Duke logs with the same bytes:"] + [f"- {' = '.join(g)}" for g in same_bytes] if same_bytes else []
Path(out, "duke_copies.md").write_text("\n".join(L) + "\n")
for u in unreadable:
    print(f"LISTED DUKE LOG CANNOT BE READ: {u['file']} ({u['error']})")
print(f"Duke copies: {len(rows)} files; {summary['classes']}; listed Duke logs {len(listed)}, read {len(listed_read)}, "
      f"cannot be read {len(unreadable)}, sharing bytes {sum(len(g) for g in same_bytes)}; pass {summary['pass']}")
sys.exit(0 if summary["pass"] else 1)
