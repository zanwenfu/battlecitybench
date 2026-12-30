"""The turn table (turn_table.py's format) for players whose logs hold no turn text: the search players (free; no model;
exploratory, 11 Nov 2026).

    python -I results/2026-11-10-moments/tools/search_turns.py WORKERS OUTDIR LABEL LOGDIR     # repo root

The search players (results/2026-11-06-search-players) read the game state, not the text, so their logs have no prompt.
Each base game is replayed exactly from its log (every turn checked against the logged state after it), and at every
turn the prompt-v1.2 turn text is rebuilt from the state with the harness's own render_turn and the same enemy letters
the harness would have given, as if the search player had been told it. 'YOUR LAST TURNS' is left empty (a fresh memory),
which no measure here reads. Writes OUTDIR/turns_<LABEL>.jsonl.gz. hintsoff.py calls game_job with force_assist=True to
rebuild, for games played with the hints off, the hints the player was not shown.
"""
import gzip
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "python"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from turn_table import make_row  # noqa: E402


def game_job(path, force_assist=False):
    from battle_city_bench import BattleCityEnv
    from battle_city_bench.llm.prompt import Labels, Memory, render_turn
    from battle_city_bench.llm.replay import _reset
    from battle_city_bench.llm.seats import same_state, state_of
    recs = [json.loads(line) for line in open(path)]
    cfg, turns = recs[0], [r for r in recs if r["type"] == "turn"]
    summ = next((r for r in recs if r["type"] == "summary"), {})
    stage, seed = int(cfg["stage"]), int(cfg["seed"])
    rows = []
    with BattleCityEnv() as env:
        obs = _reset(env, cfg, cfg["decision_ticks"])
        labels = Labels()
        deaths = 0
        for t in turns:
            p = render_turn(obs, t["turn"], Memory(), labels, cfg["decision_ticks"], cfg["max_seconds"],
                            True if force_assist else cfg.get("assist", True), deaths=deaths)
            rows.append(make_row(t, p))
            obs, _, term, trunc, _ = env.step(t["action"])
            if "after" in t and not (term or trunc) and not same_state(t["after"], state_of(obs)):
                raise RuntimeError(f"{path.name} turn {t['turn']}: replay out of step with the log")
            deaths += "YOU WERE DESTROYED" in (t.get("outcome") or "")
    head = {"type": "game", "player": cfg.get("model"), "map": stage, "variation": seed, "result": summ.get("result"),
            "won": summ.get("won"), "kills": summ.get("kills"), "deaths": summ.get("deaths"),
            "game_seconds": summ.get("game_seconds"), "turns": len(turns), "ice": []}
    return head, rows


def main(workers, outdir, label, logdir):
    paths = []
    for path in sorted(Path(logdir).glob("*.jsonl")):
        cfg = json.loads(open(path).readline())
        if 1 <= int(cfg["stage"]) <= 35 and 6 <= int(cfg["seed"]) <= 8 and cfg.get("mode") == "turn":
            paths.append(path)
    Path(outdir).mkdir(parents=True, exist_ok=True)
    n = 0
    with ProcessPoolExecutor(max_workers=workers) as pool, gzip.open(Path(outdir) / f"turns_{label}.jsonl.gz", "wt") as out:
        for head, rows in pool.map(game_job, paths):
            out.write(json.dumps(head) + "\n")
            for row in rows:
                out.write(json.dumps(row, separators=(",", ":")) + "\n")
                n += 1
    print(label, len(paths), "games,", n, "answers", flush=True)


if __name__ == "__main__":
    main(int(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4])
