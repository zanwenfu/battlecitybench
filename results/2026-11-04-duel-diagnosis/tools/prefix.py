"""How many answers decided each duel: for a decided game with first difference at turn k (diagnose.py), the loser
plays the winner's answers (turned) on turns k .. k+j-1 and its own logged answers after that; the winner plays as
logged. For every j from 1 to the end, record the result. j = 1 is diagnose.py's "loser_copies_winner"; copying every
remaining answer must give a draw if the rules treat the two sides the same (a check of the mirrored rules).

Usage, from the repository root: python results/2026-11-04-duel-diagnosis/tools/prefix.py LOGDIR DIAG.jsonl OUT.jsonl [WORKERS]"""
from __future__ import annotations

import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from diagnose import play, turned  # noqa: E402

LOGDIR = Path(sys.argv[1])


def prefixes(row: dict) -> dict:
    from battle_city_bench.env import BattleCityEnv
    recs = [json.loads(line) for line in (LOGDIR / row["log"]).read_text().splitlines() if line.strip()]
    config = next(r for r in recs if r["type"] == "config")
    actions = [t["actions"] for t in recs if t["type"] == "turn"]
    w = 0 if row["result"] == "p1" else 1
    k = row["k"] - 1
    out = []
    with BattleCityEnv() as env:
        for j in range(1, len(actions) - k + 1):
            alt = [list(a) for a in actions]
            for t in range(k, k + j):
                alt[t][1 - w] = turned(actions[t][w])
            cf = play(env, config, alt)
            out.append({"j": j, "result": cf["result"], "tick": cf["tick"]})
    return {"log": row["log"], "result": row["result"], "k": row["k"], "turns": row["turns"], "outcomes": out}


if __name__ == "__main__":
    rows = [json.loads(line) for line in open(sys.argv[2])]
    todo = [r for r in rows if r["result"] in ("p1", "p2") and r["k"] is not None]
    workers = int(sys.argv[4]) if len(sys.argv) > 4 else 4
    with ProcessPoolExecutor(max_workers=workers) as pool, open(sys.argv[3], "w") as f:
        for i, res in enumerate(pool.map(prefixes, todo, chunksize=2)):
            f.write(json.dumps(res) + "\n")
            if (i + 1) % 100 == 0:
                print(i + 1, "done", flush=True)
