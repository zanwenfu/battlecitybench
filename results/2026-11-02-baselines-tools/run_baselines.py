"""Run the trivial baselines on the common 105 games (maps 1-35 x variations 6-8; turn mode, 30 frames an answer,
180 s limit, one player, hints on): "idle" never moves or fires; "random" answers a uniformly random move and fire
from a generator seeded per game. Writes sweep-style manifests and logs (prompts not logged; actions replay exactly).
Usage: run_baselines.py CODE_PYTHON_DIR RUNS_DIR [WORKERS]"""
import json, subprocess, sys
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timezone
from pathlib import Path


def play(args):
    code, runs, kind, stage, seed, log = args
    sys.path.insert(0, code)
    from battle_city_bench.llm.run import IdlePlayer, RandomPlayer, run_episode
    player = IdlePlayer() if kind == "idle" else RandomPlayer(seed=f"{stage}-{seed}")
    s = run_episode(player, stage=str(stage), seed=seed, decision_ticks=30, max_seconds=180, assist=True,
                    log_path=Path(runs) / log, log_prompts=False, progress_every=0)
    return kind, s["result"]


if __name__ == "__main__":
    code, runs = sys.argv[1], Path(sys.argv[2])
    commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=code, capture_output=True, text=True).stdout.strip()
    started = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    jobs = []
    for kind in ("idle", "random"):
        label = f"baseline-{kind}"
        games = [{"stage": m, "seed": v, "log": f"{started}_{label}_none-{kind}_turn_stage{m}_seed{v}.jsonl"}
                 for m in range(1, 36) for v in (6, 7, 8)]
        manifest = {"label": label, "started": started, "commit": commit, "games": games,
                    "settings": {"provider": "none", "model": kind, "effort": "default", "mode": "turn", "decision_ticks": 30,
                                 "max_seconds": 180, "max_cost": None, "dry_run": False, "turn_lookahead": False,
                                 "prompt_version": "1.2"},
                    "note": "trivial baseline, no API calls (results/2026-11-02-baselines-tools/run_baselines.py)"}
        (runs / "sweeps" / f"{label}.json").write_text(json.dumps(manifest, indent=1))
        jobs += [(code, str(runs), kind, g["stage"], g["seed"], g["log"]) for g in games]
    with ProcessPoolExecutor(max_workers=int(sys.argv[3]) if len(sys.argv) > 3 else 8) as pool:
        results = list(pool.map(play, jobs))
    for kind in ("idle", "random"):
        mine = [r for k, r in results if k == kind]
        print(kind, len(mine), "games:", {r: mine.count(r) for r in sorted(set(mine))})
