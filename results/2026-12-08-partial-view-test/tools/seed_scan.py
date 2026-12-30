"""Pre-check: do variations (seeds) 14-16 appear in any game log on disk? Loose .jsonl files (config line, file name,
and small row files' fields) and archive member names. Read-only."""
import json, os, re, sys, tarfile, time
from pathlib import Path
REPO = Path("${BCB_REPO}")
SP = Path(sys.argv[1])
TARGET = {14, 15, 16}
NAME = re.compile(r"(?:seed|_v)(\d+)(?:[._-]|$)")
hits, stats = [], {"jsonl_files": 0, "config_logs": 0, "row_files_scanned": 0, "archives": 0, "archive_members": 0}
def skip(p: Path) -> bool:
    s = str(p)
    return "/node_modules/" in s or "/.git/" in s
def scan_jsonl(p: Path, where: str):
    stats["jsonl_files"] += 1
    for m in NAME.finditer(p.name):
        if int(m[1]) in TARGET:
            hits.append((where, str(p), f"name {m[0]}"))
    try:
        with p.open("rb") as f:
            first = f.readline()
        rec = json.loads(first)
    except Exception:
        return
    if isinstance(rec, dict) and rec.get("type") == "config":
        stats["config_logs"] += 1
        if rec.get("seed") in TARGET or str(rec.get("seed")) in {"14", "15", "16"}:
            hits.append((where, str(p), f"config seed {rec.get('seed')}"))
        return
    if p.stat().st_size < 20_000_000:
        stats["row_files_scanned"] += 1
        for line in p.open(encoding="utf-8", errors="replace"):
            try:
                r = json.loads(line)
            except Exception:
                continue
            if isinstance(r, dict) and ("map" in r or "stage" in r):
                for k in ("seed", "variation"):
                    if r.get(k) in TARGET:
                        hits.append((where, str(p), f"row {k} {r.get(k)}"))
                        return
for where, root in (("repo", REPO), ("scratchpad", SP)):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in ("node_modules", ".git")]
        for fn in filenames:
            p = Path(dirpath) / fn
            if fn.endswith(".jsonl"):
                scan_jsonl(p, where)
# archives: those made since 7 Dec 6 pm in the repo (newer than the A2 list's sources), and all in the scratchpad
cut = time.mktime(time.strptime("2026-12-07 18:00", "%Y-%m-%d %H:%M"))
for where, root in (("repo", REPO), ("scratchpad", SP)):
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in ("node_modules", ".git")]
        for fn in filenames:
            p = Path(dirpath) / fn
            if not re.search(r"\.(tar\.xz|tar\.gz|tgz)$", fn):
                continue
            if where == "repo" and p.stat().st_mtime < cut:
                continue
            stats["archives"] += 1
            try:
                with tarfile.open(p) as t:
                    for mem in t:
                        stats["archive_members"] += 1
                        base = mem.name.rsplit("/", 1)[-1]
                        for m in NAME.finditer(base):
                            if int(m[1]) in TARGET and (base.endswith(".jsonl") or "stage" in base):
                                hits.append((where, f"{p}::{mem.name}", f"member name {m[0]}"))
            except Exception as e:
                hits.append((where, str(p), f"UNREADABLE archive: {e}"))
print(json.dumps({"stats": stats, "hits": hits[:50], "n_hits": len(hits)}, indent=1))
