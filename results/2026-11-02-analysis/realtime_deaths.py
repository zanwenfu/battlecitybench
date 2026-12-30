"""Why lives are lost in real time. Replay each real-time game one frame at a time from its input records, find the
bullet behind each death and the frame it was fired, and compare it with what the model had seen: the state behind
the order the tank was carrying out, and any newer state the model was still thinking about when it died.
Run on the Duke cluster (replays are CPU-heavy): realtime_deaths.py REPO RUNS OUT.jsonl LABEL...

Causes, in this order:
  before the first answer   no model order had taken effect yet (the tank stood still)
  point-blank               no bullet was seen: fired and hit within one frame
  seen when the order was decided
                            the killing bullet was already flying, or its shooter already faced the tank with a
                            clear shot, in the state behind the order in force
  seen, answer still on its way
                            not in that state, but in a newer one the model was answering when it died
  never seen                fired after the newest state the model had: no answer could have used it
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path


def facing(obs, me):
    """Enemies facing this tank with nothing in between, as DANGER reports them."""
    if me is None:
        return set()
    return {t["id"] for t in obs["tanks"] if t["side"] == "bot" and t["aim"]["kind"] == "player"
            and t["aim"]["tankId"] == me["id"] and t["aim"]["bricks"] == 0}


def analyse(args):
    repo, runs, label, log = args
    sys.path.insert(0, f"{repo}/python")
    from battle_city_bench import BattleCityEnv
    from battle_city_bench.llm.prompt import Labels, my_tank
    from battle_city_bench.llm.replay import _reset
    recs = [json.loads(line) for line in open(Path(runs) / log)]
    cfg, summary = recs[0], recs[-1]
    turns = {r["turn"]: r for r in recs if r["type"] == "turn"}
    inputs = {r["tick"]: r for r in recs if r["type"] == "input"}
    # A question is asked at the start, and again the frame after each answer is taken (realtime.py), so these are
    # the states the model saw, including the one it was answering when the game ended.
    asked = {r["asked_tick"] for r in turns.values()}
    if turns and summary["end_tick"] > turns[max(turns)]["tick"] + 1:
        asked.add(turns[max(turns)]["tick"] + 1)
    prompt_turn = {r["asked_tick"]: n for n, r in turns.items()}  # states whose prompt was logged
    labels = Labels()  # letters exactly as the prompts gave them: each question labels every tank, in id order
    seen, born, rows, order = {}, {}, [], None
    with BattleCityEnv() as env:
        obs = _reset(env, cfg, 1)
        asked.add(obs["tick"])
        seen[obs["tick"]] = (set(), facing(obs, my_tank(obs)))
        for t in sorted(obs["tanks"], key=lambda t: t["id"]):
            labels.of(t)
        while obs["tick"] < summary["end_tick"]:
            inp = inputs.get(obs["tick"])
            if inp is not None and inp.get("source", "model") == "model":
                order = inp
            before = {b["id"]: b for b in obs["bullets"] if b["side"] == "bot"}
            me_prev = my_tank(obs)
            obs, _, terminated, truncated, info = env.step([inp["action"] if inp else None], ticks=1)
            tick = obs["tick"]
            for b in obs["bullets"]:
                if b["side"] == "bot" and b["id"] not in born:
                    shooter = next((t for t in obs["tanks"] if t["id"] == b["tankId"]), None)
                    born[b["id"]] = (tick, b["tankId"], shooter and shooter["level"])
            if tick in asked:
                seen[tick] = ({b["id"] for b in obs["bullets"] if b["side"] == "bot"}, facing(obs, my_tank(obs)))
                for t in sorted(obs["tanks"], key=lambda t: t["id"]):
                    labels.of(t)
            if info["events"][0]["deaths"] and me_prev is not None:
                now = {b["id"] for b in obs["bullets"]}
                gone = sorted((b for bid, b in before.items() if bid not in now),
                              key=lambda b: abs(b["x"] + 1.5 - me_prev["x"] - 8) + abs(b["y"] + 1.5 - me_prev["y"] - 8))
                bullet = gone[0]["id"] if gone else None
                fired, shooter, level = born.get(bullet, (None, None, None))
                states = sorted(t for t in seen if t <= tick)
                row = {"label": label, "log": log, "stage": cfg["stage"], "seed": cfg["seed"], "death_tick": tick,
                       "fired_tick": fired, "shooter_level": level, "order_turn": order and order["turn"],
                       "newest_state_tick": states[-1] if states else None, "shooter_id": shooter,
                       "shooter_letter": labels.enemies.get(shooter),
                       # The model's prompts from the order's state to the death (logged ones), and newer states
                       # whose prompt was not logged (the game ended before their answer arrived).
                       "states_after_order": [prompt_turn.get(t) for t in states
                                              if order is not None and t >= turns[order["turn"]]["asked_tick"]]}
                if order is None:
                    row["cause"] = "before the first answer"
                elif bullet is None:
                    row["cause"] = "point-blank"
                else:
                    decided = turns[order["turn"]]["asked_tick"]
                    row["order_state_tick"], row["order_latency_s"] = decided, turns[order["turn"]]["decision"]["latency_s"]
                    if bullet in seen[decided][0] or shooter in seen[decided][1]:
                        row["cause"] = "seen when the order was decided"
                    elif any(bullet in seen[t][0] or shooter in seen[t][1] for t in states if t > decided):
                        row["cause"] = "seen, answer still on its way"
                    else:
                        row["cause"] = "never seen"
                rows.append(row)
            if terminated or truncated:
                break
    return rows


def main():
    repo, runs, out = sys.argv[1], sys.argv[2], sys.argv[3]
    jobs = []
    for label in sys.argv[4:]:
        manifest = json.loads((Path(runs) / "sweeps" / f"{label}.json").read_text())
        jobs += [(repo, runs, label, g["log"]) for g in manifest["games"]]
    with ProcessPoolExecutor(max_workers=16) as pool:
        rows = [r for game in pool.map(analyse, jobs) for r in game]
    with open(out, "w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    print(f"{len(jobs)} games, {len(rows)} deaths -> {out}")


if __name__ == "__main__":
    main()
