"""Replay every baseline log through the engine (verify_log) and check it against the per-game file.
Writes validation.json in the layout of the other results folders ("games": one entry per log, with its problems).
Usage: validate_baselines.py CODE_PYTHON_DIR LOGS_DIR PER_GAME_DIR OUT_JSON [WORKERS]
LOGS_DIR holds one folder per policy, as play_baselines.py wrote them."""
import hashlib, json, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path


def check(args):
    code, path = args
    sys.path.insert(0, code)
    from battle_city_bench.llm.replay import verify_log
    rows = [json.loads(l) for l in open(path)]
    summary = next(r for r in rows if r["type"] == "summary")
    config = next(r for r in rows if r["type"] == "config")
    return {"log": Path(path).name, "stage": int(config["stage"]), "seed": int(config["seed"]),
            "mismatches": verify_log(path)[:3], "result": summary["result"],
            "kills": sum(summary["kills"].values()), "lives_lost": summary["deaths"], "turns": summary["turns"],
            "sha256": hashlib.sha256(Path(path).read_bytes()).hexdigest()}


if __name__ == "__main__":
    code, logs, per_game, out = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]), Path(sys.argv[4])
    sys.path.insert(0, code)
    workers = int(sys.argv[5]) if len(sys.argv) > 5 else 4
    commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=code, capture_output=True, text=True).stdout.strip()
    report, problems, games = {"commit": commit, "sets": {}}, [], []
    for folder in sorted(p for p in logs.iterdir() if p.is_dir()):
        expected = {r["log"]: r for r in map(json.loads, open(per_game / f"{folder.name}.jsonl"))}
        with ProcessPoolExecutor(max_workers=workers) as pool:
            got = list(pool.map(check, [(code, str(p)) for p in sorted(folder.glob("*.jsonl"))]))
        for g in got:
            e = expected.get(g["log"])
            mine = [f"does not replay: {g['mismatches']}"] if g["mismatches"] else []
            if e is None or any(e[k] != g[k] for k in ("result", "kills", "lives_lost", "turns")):
                mine.append("summary differs from the per-game file")
            problems += [f"{g['log']}: {m}" for m in mine]
            games.append({"label": f"baseline-{folder.name}", "log": g["log"], "stage": g["stage"], "seed": g["seed"],
                          "result": g["result"], "turns": g["turns"], "sha256": g["sha256"], "problems": mine})
        if set(expected) != {g["log"] for g in got}:
            problems.append(f"{folder.name}: logs and per-game file list different games")
        report["sets"][folder.name] = {"games": len(got), "replayed_exactly": sum(not g["mismatches"] for g in got)}
    report["games"], report["problems"] = games, problems
    out.write_text(json.dumps(report, indent=1))
    for name, s in report["sets"].items():
        print(f"{name}: {s['games']} logs, {s['replayed_exactly']} replayed exactly")
    print(f"{len(problems)} problems", *problems[:10], sep="\n")
