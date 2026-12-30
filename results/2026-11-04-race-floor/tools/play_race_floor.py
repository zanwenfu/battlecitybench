"""Scripted players in the power-up race, on the race games the models played (Table V4): maps 1, 3, 4, 8, 12, 15, 22,
34 x variations 6 and 7, turn mode, 30 frames an answer, 60 s, prompt collect-2, a hit sends the tank back to its start,
the mirrored versus rules without fair pickups (as those games were played at 3a2eb34). No model, no API call.

Players:
  text    reads only the turn text a model gets: drives the first drive of the route to the power-up RIGHT NOW names
          (the soonest one it gets to first, else its best other one), else of the route to the waiting spot, firing
          on FIRING drives; else stands still. The race text test's player (python/tests/test_versus.py TextFollower),
          except that a route's drive given as "0.0 cells" (a slight alignment) is driven as 0.1 cells, the least a
          reply can give, since a drive needs cells > 0.
  random  a uniformly random move and fire each answer, seeded per game (run.py RandomPlayer).
  shooter text, but first takes the shot RIGHT NOW offers ("You have a clear shot at the opponent: fire" or "face D and
          fire"), unless the opponent has a shield; a hit sends the opponent back to its start (user's yes, 2026-11-04
          evening, after the models beat text mostly by shooting it).

Games (SET floor, the default): text against itself (one game a map and variation; both sides the same script), text
against random from both sides, random against itself. SET shooter: shooter against text from both sides, and shooter
against itself.

Usage: play_race_floor.py CODE_PYTHON_DIR RUNS_DIR OUT_JSONL [WORKERS] [SET]
  Logs (no prompts) go to RUNS_DIR; one JSON line per game to OUT_JSONL.
"""
import json, re, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

MAPS = (1, 3, 4, 8, 12, 15, 22, 34)
SEEDS = (6, 7)
DRIVE = re.compile(r"drive (up|down|left|right) ([0-9.]+) cells( FIRING)?")
SHOT = re.compile(r"You have a clear shot at the opponent( \(it has a shield now\))?: (fire|face (up|down|left|right) and fire)")


class Text:
    model = "text-follower"
    provider = "none"

    def decide(self, system, user):
        from battle_city_bench.llm.claude import Decision
        lines = user.splitlines()
        m = (re.search(r"The soonest power-up you get to before the opponent: at (row [0-9.]+, col [0-9.]+)", user)
             or re.search(r"Your soonest power-up other than that one: at (row [0-9.]+, col [0-9.]+)", user))
        route = None
        if m:
            line = next((l for l in lines if l.startswith(f"  power-up at {m.group(1)}")), "")
            route = DRIVE.search(line.split("To take it:")[1]) if "To take it:" in line else None
        elif "Where to wait for the next pair" in user:
            route = DRIVE.search(next(l for l in lines if "Where to wait" in l).split("To get there:")[1])
        if route is None:
            return Decision("stop", False, "nothing to do")
        return Decision(route.group(1), bool(route.group(3)), "following the text", cells=max(0.1, float(route.group(2))))


class Shooter(Text):
    model = "shooter"

    def decide(self, system, user):
        from battle_city_bench.llm.claude import Decision
        m = SHOT.search(user)
        if m and not m.group(1):
            return Decision("stop" if m.group(2) == "fire" else f"face_{m.group(3)}", True, "taking the shot")
        return super().decide(system, user)


PAIRS = {"floor": (("text", "text"), ("text", "random"), ("random", "text"), ("random", "random")),
         "shooter": (("shooter", "text"), ("text", "shooter"), ("shooter", "shooter"))}


def games(which="floor"):
    return [(stage, seed, p1, p2) for stage in MAPS for seed in SEEDS for p1, p2 in PAIRS[which]]


def player(name, stage, seed, side):
    from battle_city_bench.llm.run import RandomPlayer
    if name == "random":
        return RandomPlayer(f"race-floor-{stage}-{seed}-{side}")
    return Text() if name == "text" else Shooter()


def play(job):
    code, runs, (stage, seed, p1, p2) = job
    sys.path.insert(0, code)
    from battle_city_bench.llm.run import run_episode
    log = Path(runs) / f"race-floor_{p1}_vs_{p2}_stage{stage}_seed{seed}.jsonl"
    s = run_episode(player(p1, stage, seed, 1), p2=player(p2, stage, seed, 2), stage=str(stage), seed=seed,
                    decision_ticks=30, max_seconds=60, versus=True, versus_game="collect", collect_hit="respawn",
                    mirrored=True, fair_pickups=False, log_path=log, log_prompts=False, progress_every=0)
    return {"stage": stage, "seed": seed, "p1": p1, "p2": p2, "result": s["result"], "collected": s["collected"],
            "game_seconds": s["game_seconds"], "turns": s["turns"], "log": log.name}


def main():
    code, runs, out = sys.argv[1:4]
    workers = int(sys.argv[4]) if len(sys.argv) > 4 else 4
    which = sys.argv[5] if len(sys.argv) > 5 else "floor"
    sys.path.insert(0, code)  # so errors raised in the workers can be shown here
    Path(runs).mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(max_workers=workers) as pool:
        rows = list(pool.map(play, [(code, runs, g) for g in games(which)]))
    Path(out).write_text("".join(json.dumps(r) + "\n" for r in rows))
    print(f"{len(rows)} games -> {out}")


if __name__ == "__main__":
    main()
