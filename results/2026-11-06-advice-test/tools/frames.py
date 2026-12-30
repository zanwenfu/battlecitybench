"""What the tank really did in a real-time game, frame by frame, from replaying its log: not what its last order said. A drive order can
run out, or be blocked, long before the next answer, so counting orders overstates driving. The caller puts the code's python/ folder on sys.path."""
from battle_city_bench.env import BattleCityEnv
from battle_city_bench.llm.prompt import my_tank
from battle_city_bench.llm.replay import _reset

DRIVE = ("up", "down", "left", "right")
EMPTY = dict(alive=0, moving=0, drive_order=0, drive_order_still=0, fire_order=0, still_fire=0, still_no_fire=0, moving_fire=0, moving_no_fire=0, near_start=0, shots=0, far_cells=0.0)


def play_frames(recs):
    """Counts frames from the first answer on, while the tank is alive. Also returns the replayed kills and end frame, to compare with the log."""
    config = next(r for r in recs if r["type"] == "config")
    summary = next(r for r in recs if r["type"] == "summary")
    inputs = {r["tick"]: r["action"] for r in recs if r["type"] == "input" and r.get("player", 0) == 0}
    end = summary["end_tick"]
    first = min(inputs) if inputs else end
    c = dict(EMPTY)
    kills = deaths = 0
    order = {}
    with BattleCityEnv() as env:
        obs = _reset(env, config, 1)
        start = my_tank(obs)
        start_at = (start["x"], start["y"]) if start else (64, 192)
        done = False
        while obs["tick"] < end and not done:
            tick = obs["tick"]
            action = inputs.get(tick)
            if action is not None:
                order = action
            before = my_tank(obs)
            obs, _, terminated, truncated, info = env.step([action], ticks=1)
            done = terminated or truncated
            ev = info["events"][0]
            kills += sum(ev["kills"].values())
            deaths += ev["deaths"]
            after = my_tank(obs)
            if tick < first or before is None or after is None:
                continue
            moved = (before["x"], before["y"]) != (after["x"], after["y"])
            fire, drive = bool(order.get("fire")), order.get("move") in DRIVE
            c["alive"] += 1
            c["moving"] += moved
            c["drive_order"] += drive
            c["drive_order_still"] += drive and not moved
            c["fire_order"] += fire
            c["still_fire"] += (not moved) and fire
            c["still_no_fire"] += (not moved) and not fire
            c["moving_fire"] += moved and fire
            c["moving_no_fire"] += moved and not fire
            c["shots"] += ev["shots"]
            far = max(abs(after["x"] - start_at[0]), abs(after["y"] - start_at[1])) / 8
            c["far_cells"] += far
            c["near_start"] += far <= 2
    logged = summary["kills"] if isinstance(summary["kills"], int) else sum(summary["kills"].values())
    return {"stage": int(config["stage"]), "seed": config["seed"], "kills": logged, "replay_kills": kills, "deaths": deaths, "logged_deaths": summary.get("deaths"), "end": end, "first": first, "last_tick": obs["tick"], "answers": len(inputs), **c}
