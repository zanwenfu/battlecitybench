"""Replay the games of ONE code (plan section 5.2): for each game, the SHA-256 of the log's bytes, then the checkpoint
check wrapped by the whole-state hash, 600 s at most, one row per game.

    A2_CODE_PY=<code>/python BATTLE_CITY_SERVER=<code server> python3 -I replay_code.py ITEMS.jsonl OUT.jsonl WORKERS RUN

ITEMS.jsonl comes from plan_pass.py (one game a line, with its path on this machine and what the list says of its
bytes). Rows are appended to OUT.jsonl in the items' order. RUN names the machine run (run1, run2, run3, laptop).
Free: no model, no key.
"""
import hashlib, json, os, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import a2common as A  # noqa: E402
from full_state import CODE_PY, replay_one  # noqa: E402  (imports the code named by A2_CODE_PY)

KEEP = ("where", "source", "member", "tier", "folder", "family", "role", "code")


def one(item):
    row = {k: item[k] for k in KEEP}
    row["run"] = RUN
    try:
        data = Path(item["path"]).read_bytes()
    except OSError as e:
        row["error"] = f"unreadable log: {type(e).__name__}"
        return row
    row["log_sha256"] = hashlib.sha256(data).hexdigest()
    row["bytes"] = len(data)
    want = item["list_sha256_or_bytes"]
    row["bytes_as_listed"] = (row["log_sha256"] == want) if len(want) == 64 else (str(row["bytes"]) == want)
    cfg = A.first_record(data)
    if cfg is None:
        row["error"] = "no config record first"
        return row
    row["kind"] = A.kind_of(cfg)
    row["kind_listed"] = item["kind"]
    row["turns"], row["checkpoints_in_log"] = A.checkpoints(cfg, data)
    frames, conflicts = A.checkpoint_frames(cfg, data)   # real time only (Amendment 2; criterion 3)
    if frames is not None:
        row["checkpoint_frames"], row["checkpoint_conflicts"] = frames, conflicts
    row["complete"] = A.last_type(data) == "summary"
    row.update(replay_one(item["path"]))
    return row


if __name__ == "__main__":
    items_path, out, workers, RUN = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
    os.environ["A2_RUN"] = RUN
    items = [json.loads(x) for x in open(items_path) if x.strip()]
    print(f"{len(items)} games with code {items[0]['code'] if items else '-'} ({CODE_PY})", flush=True)
    done = err = prob = 0
    with ProcessPoolExecutor(max(1, min(workers, len(items)))) as pool, open(out, "a") as f:
        for row in pool.map(one, items, chunksize=1):
            f.write(json.dumps(row) + "\n")
            f.flush()
            done += 1
            err += "error" in row
            prob += bool(row.get("problems_n"))
    print(f"done {done} errors {err} with_checkpoint_problems {prob}", flush=True)
else:
    RUN = os.environ.get("A2_RUN", "?")
