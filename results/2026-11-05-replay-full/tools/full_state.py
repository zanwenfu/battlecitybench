"""Replay every archived game and hash the WHOLE game state after every step: tanks, bullets, terrain, eagle, power-ups, enemies to come. The usual check
(replay.verify_log) compares only frame, tank positions and score. Free: no model, no key. Run it on two machines and compare with tools/compare_runs.py.
Usage: full_state.py RESULTS_DIR WORK_DIR OUT.jsonl [WORKERS]"""
import glob, hashlib, json, os, sys, tarfile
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


def one(args):
    path, archive = args
    row = {"log": os.path.basename(path), "archive": archive}
    try:
        problems = replay.verify_log(path)
        h = Hashing.last
        row.update(digest=h.sha.hexdigest(), steps=h.steps, tick=h.final["tick"], status=h.final["status"],
                   problems=[p for p in problems if p != replay.NO_CHECKPOINTS][:3], no_checkpoints=replay.NO_CHECKPOINTS in problems)
        last = None
        for line in open(path, encoding="utf-8"):
            if line.strip():
                last = line
        s = json.loads(last)
        row["summary"] = s.get("result") if s.get("type") == "summary" else None
    except Exception as e:
        row["error"] = f"{type(e).__name__}: {str(e)[:200]}"
    return row


if __name__ == "__main__":
    results, work, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
    workers = int(sys.argv[4]) if len(sys.argv) > 4 else 16
    jobs = []
    for archive in sorted(results.glob("*/logs/*.tar.xz")):
        folder = work / archive.parts[-3] / archive.name.replace(".tar.xz", "")
        folder.mkdir(parents=True, exist_ok=True)
        with tarfile.open(archive) as tar:
            members = [m for m in tar.getmembers() if m.isfile() and m.name.endswith(".jsonl") and not os.path.basename(m.name).startswith("._")]
            tar.extractall(folder, members=members, filter="data")
        jobs += [(str(folder / m.name), f"{archive.parts[-3]}/{archive.name}") for m in members]
    print(len(jobs), "logs", flush=True)
    with ProcessPoolExecutor(workers) as pool, open(out, "w") as f:
        for i, row in enumerate(pool.map(one, jobs, chunksize=4)):
            f.write(json.dumps(row) + "\n")
            if (i + 1) % 500 == 0:
                print(i + 1, "done", flush=True)
