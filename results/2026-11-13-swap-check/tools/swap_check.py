"""Is the one-answer swap test biased toward the original winner? Open loop (the test as used on the model duels) against
closed loop (the scripts answer the position they are really in) on scripted duels (free; no model). Plan:
research_notes/swap_check_plan_2026-11-13.md.

    python -I results/2026-11-13-swap-check/tools/swap_check.py LOGDIR OUT.jsonl WORKERS LABEL [LABEL ...]     # repo root
        LOGDIR: the unpacked runs-full/ of results/2026-11-05-duel-habit/logs/habit.tar.xz
        LABEL: a sweep label of those games, e.g. full-n10x-mixed (its manifest is LOGDIR/sweeps/LABEL.json)

The scripts are those of results/2026-11-05-duel-habit/tools/habit_duels.py (copied here: that file runs its games when
imported). Streams as there: a game of map m, variation s has p1's stream 10000 m + s and p2's 10000 m + s + 1000.
"""
import json
import re
import sys
import tempfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "python"))
sys.path.insert(0, str(REPO / "results/2026-11-04-duel-diagnosis/tools"))
sys.path.insert(0, str(REPO / "results/2026-11-04-duel-35-maps/tools"))
from diagnose import diagnose, turned  # noqa: E402
from scripted_duels import LINE, Decision, Noisy  # noqa: E402

FACING = re.compile(r"^YOU: .*?facing (up|down|left|right)", re.M)


class Stand(Noisy):  # habit_duels.py, unchanged
    def __init__(self, seed, noise):
        super().__init__(seed, noise, "stand")


class Drive(Noisy):  # habit_duels.py, unchanged
    def __init__(self, seed, noise):
        super().__init__(seed, noise, "drive")

    def decide(self, system, user):
        d = super().decide(system, user)
        if d.plan != "Fire at the eagle.":
            return d
        m = LINE.search(user)
        return Decision(m.group(2) or FACING.search(user).group(1), True, "Drive on, firing at the eagle.", cells=1.0)


MAKE = {"stand": Stand, "drive": Drive}


class Swapped:
    """A script whose answer at one turn is replaced; it is still asked that turn, so its random stream stays in step."""
    provider = "none"

    def __init__(self, inner, turn=None, decision=None):
        self.inner, self.turn, self.decision, self.n = inner, turn, decision, 0
        self.model = inner.model

    def decide(self, system, user):
        self.n += 1
        d = self.inner.decide(system, user)
        return self.decision if self.n == self.turn else d


def logged_decision(d):
    return Decision(d.get("move"), d.get("fire"), d.get("plan") or "", cells=d.get("cells"), then_face=d.get("then_face"))


def closed(g, override=None):
    """Play the game again through the harness's duel loop; override = (side, turn, Decision). Returns (result, actions)."""
    from battle_city_bench.llm.run import run_episode
    seats = []
    for side in (0, 1):
        inner = MAKE[g["names"][side]](g["streams"][side], g["noise"])
        seats.append(Swapped(inner, override[1], override[2]) if override and override[0] == side else Swapped(inner))
    with tempfile.TemporaryDirectory() as tmp:
        log = Path(tmp) / "g.jsonl"
        s = run_episode(seats[0], p2=seats[1], stage=str(g["stage"]), seed=g["seed"], decision_ticks=30, max_seconds=180,
                        versus=True, versus_prompt="versus-4", mirrored=True, log_path=log, max_cost_usd=3.0)
        actions = [r["actions"] for r in map(json.loads, open(log)) if r.get("type") == "turn"]
    return s["result"], actions


def one(g):
    row = diagnose({"sweep": g["label"], "log": g["log"], "stage": g["stage"], "seed": g["seed"], "p1": g["names"][0],
                    "p2": g["names"][1], "path": g["path"]})
    out = {k: row[k] for k in ("sweep", "log", "stage", "seed", "p1", "p2", "result", "turns", "k", "replay_problems", "counterfactual")}
    out["noise"] = g["noise"]
    logged = [r["actions"] for r in map(json.loads, open(g["path"])) if r.get("type") == "turn"]
    res, acts = closed(g)
    out["closed_reproduces"] = res == row["result"] and acts == logged
    out["closed"] = {}
    if row["k"] is not None and row["result"] in ("p1", "p2"):
        turns = [r for r in map(json.loads, open(g["path"])) if r.get("type") == "turn"]
        t = turns[row["k"] - 1]
        dec = [t["decision"], t["p2"]["decision"]]
        w = 0 if row["result"] == "p1" else 1
        for name, side, src in (("loser_copies_winner", 1 - w, w), ("winner_copies_loser", w, 1 - w)):
            res, acts = closed(g, (side, row["k"], logged_decision(dec[src])))
            expected = [list(x) for x in logged[:row["k"]]]
            expected[-1][side] = turned(logged[row["k"] - 1][src])
            out["closed"][name] = {"result": res, "turns": len(acts),
                                   "same_as_open_through_k": [list(x) for x in acts[:row["k"]]] == expected}
    return out


def games(logdir, labels):
    out = []
    for label in labels:
        noise = int(re.search(r"-n(\d+)x", label).group(1)) / 100
        for e in json.loads((Path(logdir) / "sweeps" / f"{label}.json").read_text())["games"]:
            m, s = int(e["stage"]), int(e["seed"])
            out.append({"label": label, "log": e["log"], "path": str(Path(logdir) / e["log"]), "stage": m, "seed": s,
                        "names": [e["p1"]["name"], e["p2"]["name"]], "streams": [10000 * m + s, 10000 * m + s + 1000],
                        "noise": noise})
    return out


if __name__ == "__main__":
    logdir, target, workers, labels = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4:]
    todo = games(logdir, labels)
    print(len(todo), "games", flush=True)
    with ProcessPoolExecutor(max_workers=workers) as pool, open(target, "w") as f:
        for i, row in enumerate(pool.map(one, todo, chunksize=2)):
            f.write(json.dumps(row) + "\n")
            if (i + 1) % 100 == 0:
                print(i + 1, "done", flush=True)
