"""Step 4 of the A2 list: the Duke archive's kept files that are game logs or log archives. Read-only.

Reads the archive's keep list and full manifest (copies from Drive, `battle-city-bench-archive-2026-11/duke-cluster/`,
also in S3 under duke-cluster/final-2026-11-21/) and stops unless both have the pinned SHA-256. A game log is a kept
file named like `..._stage<N>_seed<N>.jsonl`. For each it notes its size, whether it was modified at or after the cut,
and how many git logs have the same file name and size.

Usage: python3 -I duke_scan.py WORK DUKE_DIR   (reads WORK/inventory.jsonl; writes WORK/duke_games.json)
"""
import collections, datetime, gzip, hashlib, json, os, re, sys

work, duke = sys.argv[1], sys.argv[2]
PINNED = {  # SHA-256 of the two Duke records (their MD5s match the archive's own MD5SUMS.txt)
    "keep-list.txt.gz": "5d3892be64ed99be82a6a4c9ce4f4acf584c166f9c2d075cf6a78a2527afcb87",
    "manifest-all.tsv.gz": "c1a0821343d69afd1d22e4d3e0f2278fab09d4a228a9259eeec27af1d8438849",
}
for f, want in PINNED.items():
    got = hashlib.sha256(open(os.path.join(duke, f), "rb").read()).hexdigest()
    if got != want:
        raise SystemExit(f"{f}: SHA-256 {got}, pinned {want}")
keep = set(l.rstrip("\n") for l in gzip.open(os.path.join(duke, "keep-list.txt.gz"), "rt"))
man = {}
for l in gzip.open(os.path.join(duke, "manifest-all.tsv.gz"), "rt"):
    t, size, mt, path = l.rstrip("\n").split("\t", 3)
    man[path] = (t, int(size), float(mt))
CUT = datetime.datetime(2026, 11, 8, 22, 30, tzinfo=datetime.timezone.utc).timestamp()
game_re = re.compile(r"_stage\d+_seed\d+\.jsonl$")
inv = [json.loads(l) for l in open(os.path.join(work, "inventory.jsonl"))]
git_by_name = collections.defaultdict(list)
for r in inv:
    git_by_name[os.path.basename(r["member"] or r["container"])].append(r)
rows = []
arch = []
for p in sorted(keep):
    if p not in man:
        continue
    t, size, mt = man[p]
    b = os.path.basename(p)
    if game_re.search(b):
        g = git_by_name.get(b, [])
        same = [r for r in g if r["bytes"] == size]
        rows.append({"path": p, "size": size, "mtime": mt, "after": mt >= CUT, "git_same": len(same), "git_name": len(g),
                     "git_cov": sorted({r["cov"] or "UNCOVERED" for r in same})})
    elif re.search(r"\.(tar\.xz|tar\.gz|tgz|tar)$", b):
        arch.append({"path": p, "size": size, "mtime": mt, "after": mt >= CUT})
json.dump({"games": rows, "archives": arch}, open(os.path.join(work, "duke_games.json"), "w"))
print("keep list and manifest: pinned SHA-256 OK")
print("game-named logs kept on Duke:", len(rows), " after cut:", sum(r["after"] for r in rows))
c = collections.Counter()
for r in rows:
    top = r["path"].split("/")[0]
    if top == "repo" or top.startswith("code"):
        top = "/".join(r["path"].split("/")[:3])
    key = (top, r["after"], "in-git" if r["git_same"] else ("name-only" if r["git_name"] else "duke-only"),
           ",".join(r["git_cov"]))
    c[key] += 1
for k, n in sorted(c.items()):
    print(f"{n:6d}  {k}")
print("\narchives kept:", len(arch), " after cut:", sum(a["after"] for a in arch))
