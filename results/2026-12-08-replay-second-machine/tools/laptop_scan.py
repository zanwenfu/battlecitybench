"""Step 6 of the A2 list: the laptop's runs/ folder. Read-only: it never writes in runs/.

Every runs/*.jsonl whose first line is a config record and whose modification time is at or after the cut and before the
end (1 Dec 2026, 00:00 ET) is hashed and placed: its bytes equal a git log's, or a Duke log has its name and size, or
it is laptop-only. Files modified at or after the end are not read (they belong to the addendum, plan section 11);
their count is printed.

Usage: python3 -I laptop_scan.py WORK RUNS_DIR
       (reads WORK/inventory.jsonl and WORK/duke_games.json; writes WORK/laptop_runs.json)
"""
import collections, datetime, hashlib, json, os, re, sys

work, R = sys.argv[1], sys.argv[2]
UTC = datetime.timezone.utc
CUT = datetime.datetime(2026, 11, 8, 22, 30, tzinfo=UTC).timestamp()   # 8 Nov 2026, 5:30 pm ET
END = datetime.datetime(2026, 12, 1, 5, 0, tzinfo=UTC).timestamp()     # 1 Dec 2026, 00:00 ET
inv = [json.loads(l) for l in open(os.path.join(work, "inventory.jsonl"))]
sha_git = {r["sha256"]: r for r in inv}
d = json.load(open(os.path.join(work, "duke_games.json")))
duke = collections.defaultdict(list)
for g in d["games"]:
    duke[os.path.basename(g["path"])].append(g)


TURN = re.compile(rb'^\{"type":\s*"(turn|step)"')


def checkpoints(cfg, data):
    """(turn records, turn records with a checkpoint), counted as in scan.py."""
    want = b"step" if cfg.get("arena") else b"turn"
    key = "at" if cfg.get("mode", "turn") == "realtime" else "after"
    n = c = 0
    for line in data.split(b"\n"):
        m = TURN.match(line[:40])
        if m and m.group(1) == want:
            n += 1
            try:
                c += key in json.loads(line)
            except Exception:
                pass
    return n, c


def last_type(data):
    try:
        return json.loads(data.rstrip(b"\n").rsplit(b"\n", 1)[-1]).get("type")
    except Exception:
        return None


c = collections.Counter(); rows = []; late = 0
for f in sorted(os.listdir(R)):
    if not f.endswith(".jsonl"):
        continue
    p = os.path.join(R, f); st = os.stat(p)
    if st.st_mtime >= END:
        late += 1
        continue
    with open(p, "rb") as fh:
        data = fh.read()
    try:
        cfg = json.loads(data.split(b"\n", 1)[0])
    except Exception:
        cfg = {}
    if not isinstance(cfg, dict) or cfg.get("type") != "config":
        c[("not-a-game", st.st_mtime >= CUT)] += 1
        continue
    h = hashlib.sha256(data).hexdigest()
    in_git = h in sha_git
    cov = sha_git[h]["cov"] if in_git else None
    in_duke = any(g["size"] == st.st_size for g in duke.get(f, []))
    k = ("after" if st.st_mtime >= CUT else "before",
         "git:" + (cov or "UNCOV") if in_git else ("duke" if in_duke else "laptop-only"))
    c[k] += 1
    rows.append({"file": f, "sha256": h, "bytes": st.st_size, "mtime": st.st_mtime, "key": k, "model": cfg.get("model"),
                 "provider": cfg.get("provider"), "mode": cfg.get("mode"), "seed": cfg.get("seed"), "stage": cfg.get("stage"),
                 "prompt_version": cfg.get("prompt_version"), "last_type": last_type(data)})
    if st.st_mtime >= CUT:
        rows[-1]["turns"], rows[-1]["checkpoints"] = checkpoints(cfg, data)
for k, n in sorted(c.items(), key=str):
    print(f"{n:6d} {k}")
print("modified at or after the end (not read):", late)
json.dump(rows, open(os.path.join(work, "laptop_runs.json"), "w"))
lo = [r for r in rows if r["key"] == ("after", "laptop-only")]
print("laptop-only after the cut:", len(lo))
for r in lo:
    print("  ", re.sub(r"_human-[^_]+_", "_human-(name withheld)_", r["file"]), r["sha256"], r["bytes"],
          datetime.datetime.fromtimestamp(r["mtime"], UTC).isoformat())
