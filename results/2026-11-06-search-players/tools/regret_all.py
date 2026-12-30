"""The answer judge (regret.ts) over every logged game of Table 1's players. No model and no key. Usage: regret_all.py RESULTS_DIR REGRET.mjs OUT.jsonl WORK_DIR WORKERS [GAMES_PER_PLAYER | core]
Takes each player's 105 games from its sweep manifest and its archive (or only the 12 core maps' 36), writes each log to WORK_DIR only while it is judged."""
import glob, json, os, subprocess, sys, tarfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

results, mjs, out, work, workers = Path(sys.argv[1]), sys.argv[2], sys.argv[3], Path(sys.argv[4]), int(sys.argv[5])
core = len(sys.argv) > 6 and sys.argv[6] == "core"
limit = int(sys.argv[6]) if len(sys.argv) > 6 and not core else None
CORE = {1, 10, 12, 13, 15, 17, 20, 25, 28, 29, 30, 34}
PLAYERS = {"Claude Opus 5.5": "opus-v1.2", "gpt-6.1-sol": "sol-v1.2-105", "gpt-6-luna": "luna-v1.2-125", "Claude Haiku 5.5": "haiku-v1.2-125", "Claude Sonnet 5.5": "sonnet-v1.2-125", "GLM 5 (open weights)": "glm5-v1.2",
           "TypeSafe Jev 1.14": "jev-v1.2", "Hint follower, careful (baseline)": "baseline-hint-safe", "Turret (baseline)": "baseline-turret", "Search, no enemy plans (baseline)": "search-fair"}
KEYS = {(m, v) for m in range(1, 36) for v in (6, 7, 8)}
work.mkdir(parents=True, exist_ok=True)
wanted = {}
for name, label in PLAYERS.items():
    found = glob.glob(str(results / "*" / "sweeps" / f"{label}.json"))
    if not found:
        print("no manifest yet for", name, flush=True)
        continue
    games = [g for g in json.loads(Path(found[0]).read_text())["games"] if (int(g["stage"]), int(g["seed"])) in KEYS]
    assert len(games) == 105, name
    if core:
        games = [g for g in games if int(g["stage"]) in CORE]
    for g in sorted(games, key=lambda g: (int(g["stage"]), int(g["seed"])))[:: (105 // limit if limit else 1)][: limit or 105]:
        wanted[g["log"]] = name
paths = {}
for archive in glob.glob(str(results / "*" / "logs" / "*.tar.xz")):
    if not wanted.keys() - paths.keys():
        break
    with tarfile.open(archive) as tar:
        for m in tar:
            base = os.path.basename(m.name)
            if m.isfile() and base in wanted and base not in paths:
                target = work / base
                target.write_bytes(tar.extractfile(m).read())
                paths[base] = target
assert not wanted.keys() - paths.keys(), sorted(wanted.keys() - paths.keys())[:3]
def judge(item):
    base, path = item
    subprocess.run(["node", mjs, str(path), out, wanted[base]], check=True)
    path.unlink()
with ThreadPoolExecutor(workers) as pool:
    list(pool.map(judge, paths.items()))
print(f"{len(paths)} games judged -> {out}")
