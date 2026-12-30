"""Step 3 of the A2 list: which git logs the 5 Nov, 6 Nov and 8 Nov whole-state passes already hashed. Read-only.

Covered when: the 8 Nov pass lists the same log bytes (SHA-256); or the 5 Nov or 8 Nov pass lists the same container and
file name (for a loose log, the 8 Nov pass may list its folder); or the log is in a results/2026-11-06-search-players/logs/
file added before 7 Nov that the 8 Nov pass does not list (the 6 Nov search-player sets); or its bytes equal a covered
log's. The two passes' records are read from the pinned commit with `git show`, not from the working copy.

Usage: python3 -I cover.py REPO COMMIT WORK   (reads WORK/scan.jsonl and WORK/added.tsv; writes WORK/inventory.jsonl)
"""
import collections, io, json, lzma, os, subprocess, sys

repo, commit, work = sys.argv[1], sys.argv[2], sys.argv[3]


def show(path):
    return subprocess.run(["git", "-C", repo, "show", f"{commit}:{path}"], capture_output=True, check=True).stdout


rows = [json.loads(l) for l in open(os.path.join(work, "scan.jsonl"))]
bad = [r for r in rows if "error" in r]
if bad:
    raise SystemExit(f"scan errors: {bad[:3]}")

covered_names = collections.defaultdict(set)   # container -> member basenames
covered_sha = set()
cov5 = 0
for l in io.TextIOWrapper(lzma.LZMAFile(io.BytesIO(show("results/2026-11-05-replay-full/outputs/run1.jsonl.xz")))):
    d = json.loads(l); cov5 += 1
    a = d["archive"]; parts = a.split("/")
    covered_names["results/" + parts[0] + "/logs/" + "/".join(parts[1:])].add(os.path.basename(d["log"]))
    covered_names["results/" + a].add(os.path.basename(d["log"]))
cov8 = 0
for l in io.TextIOWrapper(lzma.LZMAFile(io.BytesIO(show("results/2026-11-08-replay-newer/outputs/pass1.jsonl.xz")))):
    d = json.loads(l); cov8 += 1
    covered_names[d["source"]].add(os.path.basename(d["log"]))
    if d.get("log_sha256"):
        covered_sha.add(d["log_sha256"])
src8 = {s for s in covered_names if s.startswith("results/2026-11-06-search-players/")}

added = {}
with open(os.path.join(work, "added.tsv")) as fh:
    for l in fh:
        d, p = l.rstrip("\n").split("\t", 1)
        added[p] = d   # git log lists newest first, so the last write is the oldest add


def is_cov(r):
    c = r["container"]; m = r["member"]
    base = os.path.basename(m) if m else os.path.basename(c)
    if r["sha256"] in covered_sha:
        return "8nov-sha"
    if base in covered_names.get(c, ()):
        return "name"
    folder = os.path.dirname(c)   # loose logs: the 8 Nov pass lists the folder as the source
    if m is None and base in covered_names.get(folder, ()):
        return "name-folder"
    if c.startswith("results/2026-11-06-search-players/logs/") and c not in src8 and added.get(c, "") < "2026-11-07":
        return "6nov"
    return None


for r in rows:
    r["cov"] = is_cov(r)
    r["added"] = added.get(r["container"])
cov_sha = {r["sha256"] for r in rows if r["cov"]}
for r in rows:
    if not r["cov"] and r["sha256"] in cov_sha:
        r["cov"] = "dup-of-covered"
with open(os.path.join(work, "inventory.jsonl"), "w") as fo:
    for r in rows:
        fo.write(json.dumps(r) + "\n")

print("covered rows read: 5nov", cov5, "8nov", cov8)
print("logs in git:", len(rows), "unique bytes:", len({r['sha256'] for r in rows}))
print(collections.Counter(r["cov"] for r in rows))
unc = [r for r in rows if not r["cov"]]
print("uncovered logs:", len(unc), "unique:", len({r['sha256'] for r in unc}))
for c, n in sorted(collections.Counter(r["container"] for r in unc).items()):
    print(f"{n:6d}  {added.get(c, '?')[:16]}  {c}")
