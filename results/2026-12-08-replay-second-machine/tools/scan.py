"""Step 1 of the A2 list: every game log in results/ at one pinned commit, read from the commit itself.

The files come from `git archive <commit> results` (the repo has no .gitattributes, so nothing is left out), never from
the working copy. A game log is a .jsonl file whose first line is a config record, loose or inside a .tar.xz, .tar.gz,
.tgz or .tar archive. For each one it writes a JSON row: its container and member, SHA-256, size, config fields, the
type of its last record, and its checkpoint counts (turn records, and how many of them carry the values the playing
machine wrote down: "after" in turn mode, "at" in real time; an arena game's turns are its "step" records, as in
replay.verify_log). Read-only.

Usage: python3 -I scan.py REPO COMMIT OUT.jsonl
"""
import hashlib, io, json, re, subprocess, sys, tarfile

repo, commit, out = sys.argv[1], sys.argv[2], sys.argv[3]
full = subprocess.run(["git", "-C", repo, "rev-parse", "--verify", commit + "^{commit}"], capture_output=True, text=True,
                      check=True).stdout.strip()

ARCHIVES = (".tar.xz", ".tar.gz", ".tgz", ".tar")
KEYS = ["mode", "provider", "model", "stage", "seed", "prompt_version", "talk", "team", "view_window", "arena_game",
        "versus", "ammo", "fire_once", "still_limit", "joint", "player", "practice", "decision_ticks", "speed",
        "while_thinking", "max_seconds", "assist", "turn_lookahead", "hints", "self_play", "fair_pickups", "variant"]
TURN = re.compile(rb'^\{"type":\s*"(turn|step)"')


def checkpoints(cfg, data):
    """(turn records, turn records with a checkpoint), counted the way replay.verify_log reads them."""
    want = b"step" if cfg.get("arena") else b"turn"
    key = "at" if cfg.get("mode", "turn") == "realtime" else "after"
    n = c = 0
    for line in data.split(b"\n"):
        m = TURN.match(line[:40])
        if not m or m.group(1) != want:
            continue
        n += 1
        try:
            if key in json.loads(line):
                c += 1
        except Exception:
            pass
    return n, c


def describe(data, container, member):
    first = data.split(b"\n", 1)[0]
    try:
        cfg = json.loads(first)
    except Exception:
        return None
    if not isinstance(cfg, dict) or cfg.get("type") != "config":
        return None
    row = {"container": container, "member": member, "sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data),
           "lines": data.count(b"\n")}
    for k in KEYS:
        if k in cfg:
            row[k] = cfg[k]
    if isinstance(cfg.get("p2"), dict):
        row["p2"] = {k: cfg["p2"].get(k) for k in ("provider", "model")}
    if isinstance(cfg.get("seats"), list):
        row["seats"] = [s.get("model") for s in cfg["seats"] if isinstance(s, dict)]
    row["players"] = len(cfg.get("players", []) or [])
    row["cfg_keys"] = sorted(k for k in cfg.keys() if k not in ("system", "p2_system"))
    tail = data.rstrip(b"\n").rsplit(b"\n", 1)[-1]
    try:
        row["last_type"] = json.loads(tail).get("type")
    except Exception:
        row["last_type"] = None
    row["turns"], row["checkpoints"] = checkpoints(cfg, data)
    return row


n = containers = 0
links = []
proc = subprocess.Popen(["git", "-C", repo, "archive", "--format=tar", full, "results"], stdout=subprocess.PIPE)
with open(out, "w") as fo, tarfile.open(fileobj=proc.stdout, mode="r|") as outer:
    for m in outer:
        name = m.name
        if not (name.endswith(".jsonl") or name.endswith(ARCHIVES)):
            continue
        if m.issym() or m.islnk():
            links.append(name)
            continue
        if not m.isfile():
            continue
        containers += 1
        data = outer.extractfile(m).read()
        try:
            if name.endswith(".jsonl"):
                r = describe(data, name, None)
                if r:
                    fo.write(json.dumps(r) + "\n"); n += 1
            else:
                mode = "r|xz" if name.endswith(".xz") else ("r|gz" if name.endswith("gz") else "r|")
                with tarfile.open(fileobj=io.BytesIO(data), mode=mode) as tf:
                    for mm in tf:
                        if not mm.isfile() or not mm.name.endswith(".jsonl"):
                            continue
                        r = describe(tf.extractfile(mm).read(), name, mm.name)
                        if r:
                            fo.write(json.dumps(r) + "\n"); n += 1
        except Exception as e:
            fo.write(json.dumps({"container": name, "error": repr(e)}) + "\n")
if proc.wait() != 0:
    raise SystemExit("git archive failed")
print("commit:", full)
print("game logs:", n, "containers:", containers)
print("links named like logs or archives (not followed):", len(links), links[:10])
