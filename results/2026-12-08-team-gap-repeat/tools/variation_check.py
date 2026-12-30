"""A3b plan section 3: before each launch, check on the laptop (free, read-only) that no recorded game uses variation 17,
18 or 19, other than A3b's own earlier batch. If one is found, nothing is launched.

    python3 -I variation_check.py REPO COMMIT [--control]

--control is the check's positive control: it looks for 14, 15 and 16 instead, which A3a's test used, so it must find
them (in the partial-view test's rows and logs).

Where it looks (the plan's list):
  1. git at COMMIT: every path's name (a game log or row file named with seed 17-19, or _v17 and the like); and every
     data file added or changed since b992566 (the commit of A2's full scan, which found variations 0-13 and 20-25 only):
     per-game rows (.jsonl, .json, .tsv, .csv with a map or stage and a seed or variation), and the members of archives
     (names, and the first line of each game log);
  2. the laptop's runs/ (names, and each log's first line; read only);
  3. the partial-view folders in the working copy (results/2026-12-07-partial-view*, results/2026-12-08-partial-view-*),
     committed or not: names, rows, archives and logs;
  4. A2's list of Duke logs at COMMIT (results/2026-12-08-replay-second-machine/game_list.tsv, its seed column).
A3b's own folder (results/2026-12-08-team-gap-repeat) is left out: its earlier batch is expected there.
Exit 0 and "NO GAME ON 17-19" only if nothing is found; every hit is printed with where it is.
"""
import csv
import io
import json
import lzma
import re
import subprocess
import sys
import tarfile
from pathlib import Path

B0 = "b992566ac56dff8ac8d3f732d656eb6afb7b6544"
OWN = "results/2026-12-08-team-gap-repeat/"
RESERVED = {17, 18, 19}
if "--control" in sys.argv:
    RESERVED = {14, 15, 16}
NAME = re.compile(r"(?:seed|_v|variation[_-]?)(%s)(?!\d)" % "|".join(str(v) for v in sorted(RESERVED)), re.I)
DATA = (".jsonl", ".json", ".tsv", ".csv")
ARCH = (".tar.xz", ".tar.gz", ".tgz", ".tar", ".json.xz")
MAP_KEYS, VAR_KEYS = ("stage", "map"), ("seed", "variation")


def as_int(x):
    try:
        return int(x)
    except (TypeError, ValueError):
        return None


def game_dicts(obj):
    """Every dict, at any depth, that names a map (stage) and a variation (seed)."""
    stack = [obj]
    while stack:
        o = stack.pop()
        if isinstance(o, dict):
            if any(k in o for k in MAP_KEYS) and any(k in o for k in VAR_KEYS):
                yield o
            stack.extend(o.values())
        elif isinstance(o, list):
            stack.extend(o)


def hits_in_text(name, text):
    out = []
    if name.endswith((".jsonl", ".json")):
        docs = []
        if name.endswith(".jsonl"):
            for line in text.splitlines():
                if line.strip():
                    try:
                        docs.append(json.loads(line))
                    except ValueError:
                        pass
        else:
            try:
                docs.append(json.loads(text))
            except ValueError:
                pass
        for d in docs:
            for g in game_dicts(d):
                v = next((as_int(g[k]) for k in VAR_KEYS if k in g), None)
                if v in RESERVED:
                    out.append(f"{name}: a row with map {next((g[k] for k in MAP_KEYS if k in g), '?')}, variation {v}")
    elif name.endswith((".tsv", ".csv")):
        rows = csv.DictReader(io.StringIO(text), delimiter="\t" if name.endswith(".tsv") else ",")
        for r in rows:
            if any(k in r for k in MAP_KEYS):
                v = next((as_int(r[k]) for k in VAR_KEYS if k in r), None)
                if v in RESERVED:
                    out.append(f"{name}: a row with variation {v}")
    return out


def hits_in_archive(name, data):
    out = []
    if name.endswith(".json.xz"):
        return hits_in_text(name[:-3], lzma.decompress(data).decode("utf-8", "replace"))
    with tarfile.open(fileobj=io.BytesIO(data)) as t:
        for m in t.getmembers():
            if not m.isfile():
                continue
            if NAME.search(m.name.rsplit("/", 1)[-1]):
                out.append(f"{name}: member {m.name}")
            if m.name.endswith(".jsonl"):
                first = t.extractfile(m).readline().decode("utf-8", "replace")
                out += [f"{name}: member {m.name}, {h.split(': ', 1)[1]}" for h in hits_in_text(m.name, first)]
    return out


def git(repo, *args):
    return subprocess.run(["git", "-C", repo, *args], capture_output=True, check=True).stdout


def main(repo, commit):
    hits = []
    # 1. git at the commit
    names = git(repo, "-c", "core.quotepath=off", "ls-tree", "-r", "--name-only", commit).decode().splitlines()
    for n in names:
        if not n.startswith(OWN) and n.endswith(DATA + ARCH) and NAME.search(n.rsplit("/", 1)[-1]):
            hits.append(f"git name: {n}")
    changed = git(repo, "-c", "core.quotepath=off", "diff", "--name-only", "--diff-filter=AM", B0, commit).decode().splitlines()
    scanned = 0
    for n in changed:
        if n.startswith(OWN):
            continue
        if n.endswith(ARCH):
            hits += [f"git: {h}" for h in hits_in_archive(n, git(repo, "show", f"{commit}:{n}"))]
            scanned += 1
        elif n.endswith(DATA):
            hits += [f"git: {h}" for h in hits_in_text(n, git(repo, "show", f"{commit}:{n}").decode("utf-8", "replace"))]
            scanned += 1
    print(f"git {commit[:12]}: {len(names)} paths by name; {scanned} data files added or changed since {B0[:7]} read")
    # 2. the laptop's runs/
    runs = sorted((Path(repo) / "runs").glob("*"))
    for p in runs:
        if NAME.search(p.name):
            hits.append(f"runs/: {p.name}")
        if p.suffix == ".jsonl" and p.is_file():
            with open(p, encoding="utf-8", errors="replace") as f:
                hits += [f"runs/: {h}" for h in hits_in_text(p.name, f.readline())]
    print(f"runs/: {len(runs)} files by name and first line")
    # 3. the partial-view folders in the working copy
    n_pv = 0
    for top in sorted(list((Path(repo) / "results").glob("2026-12-07-partial-view*"))
                      + list((Path(repo) / "results").glob("2026-12-08-partial-view-*"))):
        for p in sorted(top.rglob("*")) if top.is_dir() else []:
            if not p.is_file():
                continue
            rel = str(p.relative_to(repo))
            n_pv += 1
            if p.name.endswith(DATA + ARCH) and NAME.search(p.name):
                hits.append(f"partial view: {rel}")
            if p.name.endswith(ARCH):
                hits += [f"partial view: {h}" for h in hits_in_archive(rel, p.read_bytes())]
            elif p.name.endswith(".jsonl") and p.parent.name.startswith("runs"):
                with open(p, encoding="utf-8", errors="replace") as f:
                    hits += [f"partial view: {h}" for h in hits_in_text(rel, f.readline())]
            elif p.name.endswith(DATA):
                hits += [f"partial view: {h}" for h in hits_in_text(rel, p.read_text(encoding="utf-8", errors="replace"))]
    print(f"partial-view folders: {n_pv} files")
    # 4. A2's list of Duke logs
    lst = git(repo, "show", f"{commit}:results/2026-12-08-replay-second-machine/game_list.tsv").decode()
    rows = list(csv.DictReader(io.StringIO(lst), delimiter="\t"))
    seeds = sorted({as_int(r["seed"]) for r in rows if as_int(r["seed"]) is not None})
    hits += [f"A2 list: {r['where']} {r['member']} variation {r['seed']}" for r in rows if as_int(r["seed"]) in RESERVED]
    print(f"A2's list: {len(rows)} game logs ({sum(r['where'] == 'duke' for r in rows)} on Duke); variations seen {seeds}")
    for h in hits[:200]:
        print("FOUND", h)
    vs = "-".join(str(v) for v in (min(RESERVED), max(RESERVED)))
    print(f"FOUND {len(hits)} records on variations {vs}: do not launch" if hits else f"NO GAME ON {vs} (outside A3b's own folder)")
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], subprocess.run(["git", "-C", sys.argv[1], "rev-parse", "--verify", sys.argv[2] + "^{commit}"],
                                              capture_output=True, text=True, check=True).stdout.strip()))
