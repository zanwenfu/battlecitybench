"""The data files the A2 jobs read, built on the laptop from pinned records only (run by build_inputs_a2.sh).

    python3 -I input_lists.py LIST CHAIN_WORK DUKE_DIR OUTDIR

- git_logs.tsv: every game log in results/ at commit b992566 (SHA-256, bytes, container, member), from the list chain's
  scan of that commit (CHAIN_WORK/scan.jsonl): what a Duke copy may equal (plan section 5.6);
- duke_after.tsv: every kept, game-named Duke log modified at or after the cut (path, bytes), from the pinned keep list
  and manifest (duke_scan.py's rule): 9,182 logs;
- duke_extract.txt: the only Duke archive members the jobs unpack: the Duke folders' python/ packages, servers, COMMIT
  files and links, code22's and code35's servers, the listed Duke logs, the logs above, and the two Duke archives with
  no git twin. Every path must be in the keep list.
Reads nothing from runs/ and holds no link.
"""
import datetime, gzip, hashlib, json, os, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import a2common as A  # noqa: E402

PINNED = {"keep-list.txt.gz": "5d3892be64ed99be82a6a4c9ce4f4acf584c166f9c2d075cf6a78a2527afcb87",
          "manifest-all.tsv.gz": "c1a0821343d69afd1d22e4d3e0f2278fab09d4a228a9259eeec27af1d8438849"}
CUT = datetime.datetime(2026, 11, 8, 22, 30, tzinfo=datetime.timezone.utc).timestamp()
NO_TWIN = ("full/full-samples-half1.tar.xz", "full/full-records.tar.xz")

lst_p, chain, duke, out = sys.argv[1:5]
os.makedirs(out, exist_ok=True)
lst = A.read_tsv(lst_p)
for f, want in PINNED.items():
    got = hashlib.sha256(open(os.path.join(duke, f), "rb").read()).hexdigest()
    if got != want:
        raise SystemExit(f"{f}: SHA-256 {got}, pinned {want}")
keep = set(l.rstrip("\n") for l in gzip.open(os.path.join(duke, "keep-list.txt.gz"), "rt"))
man = {}
for l in gzip.open(os.path.join(duke, "manifest-all.tsv.gz"), "rt"):
    t, size, mt, path = l.rstrip("\n").split("\t", 3)
    man[path] = (t, int(size), float(mt))

# git logs
n = 0
with open(os.path.join(out, "git_logs.tsv"), "w") as f:
    f.write("sha256\tbytes\tcontainer\tmember\n")
    for l in open(os.path.join(chain, "scan.jsonl")):
        r = json.loads(l)
        if "error" in r:
            raise SystemExit("scan.jsonl holds an error row")
        f.write(f'{r["sha256"]}\t{r["bytes"]}\t{r["container"]}\t{r["member"] or ""}\n'); n += 1
print("git logs:", n)

# Duke logs after the cut
game = re.compile(r"_stage\d+_seed\d+\.jsonl$")
after = sorted(p for p in keep if p in man and game.search(os.path.basename(p)) and man[p][2] >= CUT)
with open(os.path.join(out, "duke_after.tsv"), "w") as f:
    f.write("path\tbytes\n")
    for p in after:
        f.write(f"{p}\t{man[p][1]}\n")
print("Duke game logs after the cut:", len(after))
if len(after) != 9182:
    raise SystemExit("expected 9,182 (plan section 3.1)")

# What to unpack from the Duke archive
want = set(after) | set(NO_TWIN) | {r["member"] for r in lst if r["where"] == "duke"}
want |= {"code22/env/dist/server.mjs", "code35/env/dist/server.mjs"}
for fo in A.DUKE_FOLDERS:
    want |= {p for p in keep if p.startswith(fo + "/python/")}
    want |= {p for p in (fo + "/env/dist/server.mjs", fo + "/COMMIT", fo + "/env") if p in keep}
missing = sorted(want - keep)
if missing:
    raise SystemExit(f"not in the Duke keep list: {missing[:5]}")
links = sorted(p for p in want if man[p][0] == "l")
with open(os.path.join(out, "duke_extract.txt"), "w") as f:
    for p in sorted(want):
        f.write(p + "\n")
print(f"Duke members to unpack: {len(want)} ({sum(man[p][1] for p in want if man[p][0] == 'f') / 1e9:.2f} GB), links {links}")
