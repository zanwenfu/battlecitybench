"""Step 5 of the A2 list: the Duke logs that join the list. Read-only.

(a) Every game-named Duke log modified at or after the cut with no git log of the same size and the same file name, with
or without a `<map>_<variation>_` prefix (one review folder added it); and (b) the side-bias test of 4 Nov
(results/2026-11-04-duel-35-maps), never hashed by any pass: Duke logs before the cut under repo/runs/ whose name holds
`_sb-engine-` or `_sb-mirrored-` and matches no git log's name. build_list.py places each by the folder table.

(c) Amendment 4 (8 Dec 2026): the Duke logs listed by their path. Rule (a) takes a git log of the same name and size as
a copy, without reading bytes. Run 1b's Duke copy check (plan section 5.6) read every after-cut Duke log's bytes and
found 70 that equal no git log and no listed log, though a git log has their name and size (only the summary's
wall_seconds differs). Every file that check marks UNMATCHED joins the list by its Duke path and size, whatever git log
shares its name and size. The check's table, outputs/run1b/out/job/duke_copies.tsv, is pinned by SHA-256 here, and each
of its UNMATCHED files must be an after-cut game log of the keep list with the size the manifest records and a git
log of its name and size (the reason (a) left it out), and must not already be in the list. BY_PATH "none" leaves (c)
out and rebuilds the list of 8 Dec (its fingerprints, plan section 3.3).

Usage: python3 -I duke_only.py WORK BY_PATH
       (reads WORK/duke_games.json, WORK/inventory.jsonl and BY_PATH; writes WORK/duke_only_after.json)
"""
import collections, csv, hashlib, json, os, re, sys

BY_PATH_SHA256 = "0b018a5e42487475d4406c1fe183b106535bb7f6d7675ecfc7c481ab093fc28c"  # run 1b's duke_copies.tsv
BY_PATH_N = 70   # its UNMATCHED rows (69 under moments-2026-11-11/scripts35_runs/, 1 under .../check_focus/)

work, by_path_p = sys.argv[1], sys.argv[2]
d = json.load(open(os.path.join(work, "duke_games.json")))
inv = [json.loads(l) for l in open(os.path.join(work, "inventory.jsonl"))]
by = collections.defaultdict(list)
for r in inv:
    by[os.path.basename(r["member"] or r["container"])].append(r)


def grp(p):
    s = p.split("/")
    return "/".join(s[:2]) if len(s) > 2 else s[0]


c = collections.Counter(); out = []
for g in d["games"]:
    if not g["after"]:
        continue
    b = os.path.basename(g["path"])
    if any(x["bytes"] == g["size"] for x in by.get(b, [])):
        continue
    b2 = re.sub(r"^\d+_\d+_", "", b)
    st = "prefix-copy" if any(x["bytes"] == g["size"] for x in by.get(b2, [])) else "duke-only"
    c[(grp(g["path"]), st)] += 1
    if st == "duke-only":
        out.append(g)
for k, n in sorted(c.items()):
    print(f"{n:6d} {k}")
names = set(by)
sb = [g for g in d["games"] if not g["after"] and g["path"].startswith("repo/runs/")
      and re.search(r"_sb-(engine|mirrored)-", g["path"]) and os.path.basename(g["path"]) not in names]
print("side-bias logs added:", len(sb))
out += sb

if by_path_p != "none":   # (c), Amendment 4
    got = hashlib.sha256(open(by_path_p, "rb").read()).hexdigest()
    if got != BY_PATH_SHA256:
        raise SystemExit(f"{by_path_p}: SHA-256 {got}, pinned {BY_PATH_SHA256}")
    with open(by_path_p, newline="", encoding="utf-8") as f:
        unmatched = [r for r in csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE) if r["class"] == "UNMATCHED"]
    if len(unmatched) != BY_PATH_N:
        raise SystemExit(f"{by_path_p}: {len(unmatched)} UNMATCHED rows, pinned {BY_PATH_N}")
    games = {g["path"]: g for g in d["games"]}
    have = {g["path"] for g in out}
    added = []
    for u in unmatched:
        g = games.get(u["file"])
        if g is None or not g["after"]:
            raise SystemExit(f"by path: {u['file']} is not an after-cut game log of the keep list")
        if str(g["size"]) != u["bytes"]:
            raise SystemExit(f"by path: {u['file']} is {u['bytes']} bytes in the copy check, {g['size']} in the manifest")
        if not any(x["bytes"] == g["size"] for x in by.get(os.path.basename(g["path"]), [])):
            raise SystemExit(f"by path: {u['file']} has no git log of its name and size (rule (a) should have listed it)")
        if g["path"] in have:
            raise SystemExit(f"by path: {u['file']} is in the list already")
        added.append(dict(g, by_path=True)); have.add(g["path"])
    print(f"by path (Amendment 4): {len(added)} Duke logs from {os.path.basename(by_path_p)} (SHA-256 pinned): "
          + ", ".join(f"{n} {k}" for k, n in sorted(collections.Counter(grp(g['path']) for g in added).items())))
    out += added
else:
    print("by path (Amendment 4): left out (BY_PATH none: the list of 8 Dec)")
json.dump(out, open(os.path.join(work, "duke_only_after.json"), "w"))
print("duke logs for the list:", len(out))
