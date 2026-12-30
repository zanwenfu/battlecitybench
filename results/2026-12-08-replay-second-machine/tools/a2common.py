"""Shared helpers for the A2 replay tools (plan.md sections 4-6). Pure Python, no game code: safe to import anywhere.

- the game list and the code map, read the same way by every tool;
- which code replays which game (plan section 4), as code ids;
- where a game's log and a code's files are on the machine;
- a log's kind (exactly build_list.kind, from the config record) and its checkpoint counts (scan.py's, with the one
  real-time arena change of Amendment 2), and the frames the real-time check compares.
"""
import csv, hashlib, json, os, re

CURRENT = "b992566ac56dff8ac8d3f732d656eb6afb7b6544"  # plan section 5.3, code_map.tsv role "current"
LAPTOP_D4F = "d4f2c3bfd88998f314c1c23178904355cd1368bf"  # the 4 laptop files of 10 Nov
ARCHIVES = (".tar.xz", ".tar.gz", ".tgz", ".tar")
# The Duke folders the review named (plan section 8, run 1): at least one game of each goes into run 1's sample.
DUKE_FOLDERS = ("code36", "code37", "code38", "code42", "moments-2026-11-11", "model-vs-script-2026-11-14",
                "talk-2026-11-14", "positive-control-2026-11-15", "joint-2026-11-17", "luna-2026-11-17")


def read_tsv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f, delimiter="\t", quoting=csv.QUOTE_NONE))


def gid(row):
    """One game's key, the list's own: where, source, member."""
    return f'{row["where"]}|{row["source"]}|{row["member"]}'


def withheld(name):
    """Another person's name in a laptop file name is never written anywhere (as build_list.py)."""
    return re.sub(r"_human-[^_]+_", "_human-withheld_", name)


def code_id(cm):
    """A code_map row -> the id of its code: git:<sha12>, git:<sha12>+duke:<folder> or duke:<folder>."""
    if cm["code_kind"] == "git":
        return "git:" + cm["code"][:12]
    if cm["code_kind"] == "git+duke-server":
        return "git:" + cm["code"][:12] + "+duke:" + cm["server"].split("/")[0]
    if cm["code_kind"] == "duke-folder":
        return "duke:" + cm["code"]
    raise SystemExit("unknown code kind " + cm["code_kind"])


def codes_for(row, cmap):
    """[(role, code id)] for one game of the list: "played" (exactly one), "also" (the 1 Nov games), "current"."""
    base = os.path.basename(row["member"] or row["source"])
    # A per-game row names the file first ("<name> sha256=<hex>" for the laptop files).
    hits = [cm for cm in cmap if cm["role"] in ("played", "also") and cm["results_folder"] == row["folder"] and
            ((cm["games"] == "all" and cm["family"] == row["family"]) or
             (cm["games"] != "all" and cm["games"].split()[0] == base))]
    played = [cm for cm in hits if cm["role"] == "played"]
    if len(played) != 1:
        raise SystemExit(f"{len(played)} played codes for {gid(row)}")
    out = [("played", code_id(played[0]))] + [("also", code_id(cm)) for cm in hits if cm["role"] == "also"]
    cur = [cm for cm in cmap if cm["role"] == "current"]
    assert len(cur) == 1 and cur[0]["code"] == CURRENT, "code_map.tsv: the current code is not b992566"
    return out + [("current", code_id(cur[0]))]


def git_commits(cmap, roles=("played", "also", "current")):
    """{sha40: what is needed from it}: 'full' (python/, env/, battle-city/; server built here) or 'python'."""
    need = {}
    for cm in cmap:
        if cm["role"] in roles and cm["code_kind"] in ("git", "git+duke-server"):
            k = "full" if cm["code_kind"] == "git" else "python"
            if need.get(cm["code"]) != "full":
                need[cm["code"]] = k
    return need


def code_paths(cid, work):
    """(python folder, server file) of a code id on the machine. work = the A2 work folder ($W/a2)."""
    if cid.startswith("duke:"):
        f = cid[5:]
        return f"{work}/duke/{f}/python", f"{work}/duke/{f}/env/dist/server.mjs"
    sha12, _, duke = cid[4:].partition("+duke:")
    py = f"{work}/codes/{sha12}/python"
    return py, (f"{work}/duke/{duke}/env/dist/server.mjs" if duke else f"{work}/codes/{sha12}/env/dist/server.mjs")


def log_path(row, work, inputs):
    """Where a listed log is on the machine: git loose logs in inputs/logs/, archive members unpacked under work/x/,
    Duke logs unpacked under work/duke/. Laptop logs are never on the machine."""
    if row["where"] == "git":
        if row["source"].endswith(ARCHIVES):
            return os.path.join(work, "x", row["source"], row["member"])
        return os.path.join(inputs, "logs", row["source"])
    if row["where"] == "duke":
        return os.path.join(work, "duke", row["member"])
    raise SystemExit("laptop logs never leave the laptop: " + gid(row))


def kind_of(cfg):
    """A log's kind from its config record: exactly build_list.kind() applied to scan.py's row of that config."""
    if cfg.get("model") == "human" or cfg.get("provider") == "human":
        return "realtime/human"
    prov = cfg.get("provider")
    who = "script" if prov == "none" else ("practice" if prov == "practice" else "model")
    players = len(cfg.get("players", []) or [])
    if cfg.get("arena_game"):
        shape = "arena-" + cfg["arena_game"]
    elif cfg.get("versus"):
        shape = "duel"
    elif players >= 2 or isinstance(cfg.get("p2"), dict):
        shape = "team" + ("-joint" if cfg.get("joint") else "") + ("-talk" if cfg.get("talk") else "")
    else:
        shape = "solo"
    rule = cfg.get("prompt_version") or "1.2"
    extra = [k for k in ("ammo", "fire_once", "still_limit") if cfg.get(k) not in (None, False)]
    extra += [k for k in ("armor_pair", "eagle_open") if k in cfg]
    if cfg.get("assist") is False:
        extra.append("no-hints")
    return f'{cfg.get("mode") or "turn"}/{who}/{shape}/{rule}' + ("/" + "+".join(extra) if extra else "")


TURN = re.compile(rb'^\{"type":\s*"(turn|step)"')


def checkpoints(cfg, data):
    """(turn records, turn records with a checkpoint), counted as scan.py does: "after" in turn mode, "at" in real
    time; a turn-mode arena game's turns are its "step" records.
    Amendment 2: a real-time arena game's turns are its "turn" records, with "at", as in every real-time game (scan.py
    looked for "step" records, which a real-time arena log does not have, and counted 0). No listed log is a real-time
    arena game, so every count of the list (checkpoints.tsv) is unchanged."""
    rt = cfg.get("mode", "turn") == "realtime"
    want = b"step" if cfg.get("arena") and not rt else b"turn"
    key = "at" if rt else "after"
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


def checkpoint_frames(cfg, data):
    """Real time only (Amendment 2): (frames with a checkpoint, extra records at those frames that disagree).
    The checkpoint check compares one state per frame (replay._verify_realtime keys the checkpoints by frame), so two
    answers given at the same frame give one comparison, and the two records must hold the same state. In turn mode
    every checkpoint is compared on its own: (None, None)."""
    if cfg.get("mode", "turn") != "realtime":
        return None, None
    by = {}
    for line in data.split(b"\n"):
        m = TURN.match(line[:40])
        if m and m.group(1) == b"turn":
            try:
                r = json.loads(line)
            except Exception:
                continue
            if "at" in r:
                by.setdefault(r.get("tick"), set()).add(json.dumps(r["at"], sort_keys=True))
    return len(by), sum(len(v) - 1 for v in by.values())


def first_record(data):
    try:
        cfg = json.loads(data.split(b"\n", 1)[0])
    except Exception:
        return None
    return cfg if isinstance(cfg, dict) and cfg.get("type") == "config" else None


def last_type(data):
    try:
        return json.loads(data.rstrip(b"\n").rsplit(b"\n", 1)[-1]).get("type")
    except Exception:
        return None


def sha256_file(path, block=1 << 20):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while True:
            b = f.read(block)
            if not b:
                return h.hexdigest()
            h.update(b)


def read_jsonl(path):
    """Rows of a .jsonl or .jsonl.xz file."""
    if path.endswith(".xz"):
        import lzma
        with lzma.open(path, "rt", encoding="utf-8") as f:
            return [json.loads(x) for x in f if x.strip()]
    with open(path, encoding="utf-8") as f:
        return [json.loads(x) for x in f if x.strip()]
