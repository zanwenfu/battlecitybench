"""Whole-state replay of the games the first passes did not cover (played 5-8 Nov 2026). Adapted from
results/2026-11-05-replay-full/tools/full_state.py: the same hash (every observation the engine reports, after the
reset and after every step, as sorted compact JSON, into one SHA-256 per game), driven by a manifest instead of a
glob, so loose logs, .tar.xz and .tar.gz archives, Rule 1 and Rule 2 (arena) logs, the limited-bullets logs and the
person's games all go through it. replay.verify_log of commit ce656c3 already replays every one of these kinds.
Each row also records the SHA-256 of the log file itself, so passes can be shown to have read the same bytes.
Free: no model, no key.
Usage: full_state.py MANIFEST.json ROOT WORK_DIR OUT.jsonl [WORKERS] [SET,SET,...]"""
import hashlib, json, os, sys, tarfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from battle_city_bench.env import BattleCityEnv
from battle_city_bench.llm import replay


class Hashing(BattleCityEnv):
    last = None

    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.sha, self.steps, self.final = hashlib.sha256(), 0, None
        Hashing.last = self

    def _note(self, obs):
        self.sha.update(json.dumps(obs, sort_keys=True, separators=(",", ":")).encode())
        self.steps += 1
        self.final = obs

    def reset(self, *a, **k):
        out = super().reset(*a, **k)
        self._note(out[0])
        return out

    def step(self, *a, **k):
        out = super().step(*a, **k)
        self._note(out[0])
        return out


replay.BattleCityEnv = Hashing


def kind_of(config):
    """A short label for the kind of log, from its config record."""
    k = [config.get("mode", "turn")]
    if config.get("arena"):
        k.append("arena:" + str(config.get("arena_game")))
    if config.get("versus"):
        k.append("versus:" + str(config.get("versus_game") or "duel"))
    if config.get("ammo") is not None:
        k.append(f"ammo{config['ammo']}" + ("-once" if config.get("fire_once") is True else ""))
    k.append("human" if config.get("provider") == "human" else ("script" if config.get("provider") in (None, "none") else "model"))
    return "/".join(k)


def one(args):
    path, set_name, source, name = args
    row = {"set": set_name, "source": source, "log": name}
    try:
        data = Path(path).read_bytes()
        row["log_sha256"] = hashlib.sha256(data).hexdigest()
        lines = [x for x in data.decode("utf-8").splitlines() if x.strip()]
        first = json.loads(lines[0]) if lines else {}
        if first.get("type") != "config":  # e.g. a per-game summary file packed next to the logs: not a game
            row.update(not_a_game=True, first_keys=sorted(first)[:8])
            return row
        config = first
        row["kind"] = kind_of(config)
        Hashing.last = None
        problems = replay.verify_log(path)
        h = Hashing.last
        row.update(digest=h.sha.hexdigest(), steps=h.steps, tick=h.final.get("tick"), status=h.final.get("status"),
                   problems=[p for p in problems if p != replay.NO_CHECKPOINTS][:3], no_checkpoints=replay.NO_CHECKPOINTS in problems)
        s = json.loads(lines[-1])
        row["summary"] = s.get("result") if s.get("type") == "summary" else None
    except Exception as e:
        row["error"] = f"{type(e).__name__}: {str(e)[:200]}"
    return row


def expand(manifest, root, work, only):
    """Every log of every set in the manifest: (path to read, set, source, name inside the source)."""
    jobs = []
    for s in manifest["sets"]:
        if only and s["set"] not in only:
            continue
        for src in s["sources"]:
            p = Path(src) if os.path.isabs(src) else root / src
            if p.is_dir():
                jobs += [(str(f), s["set"], src, f.name) for f in sorted(p.glob("*.jsonl")) if not f.name.startswith("._")]
                continue
            folder = work / s["set"] / p.name.split(".tar")[0]
            folder.mkdir(parents=True, exist_ok=True)
            with tarfile.open(p, "r:*") as tar:
                members = [m for m in tar.getmembers() if m.isfile() and m.name.endswith(".jsonl") and not os.path.basename(m.name).startswith("._")]
                tar.extractall(folder, members=members, filter="data")
            jobs += [(str(folder / m.name), s["set"], src, m.name.removeprefix("./")) for m in sorted(members, key=lambda m: m.name)]
    return jobs


if __name__ == "__main__":
    manifest, root, work, out = json.loads(Path(sys.argv[1]).read_text()), Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4])
    workers = int(sys.argv[5]) if len(sys.argv) > 5 else 16
    only = set(sys.argv[6].split(",")) if len(sys.argv) > 6 and sys.argv[6] else None
    jobs = expand(manifest, root, work, only)
    print(len(jobs), "logs", flush=True)
    with ProcessPoolExecutor(workers) as pool, open(out, "w") as f:
        for i, row in enumerate(pool.map(one, jobs, chunksize=4)):
            f.write(json.dumps(row) + "\n")
            if (i + 1) % 500 == 0:
                print(i + 1, "done", flush=True)
    print("written", out, flush=True)
