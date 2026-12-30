"""Free tests of the two new rules with scripts only: no model and no key. Do fights happen in time, does skill show, and how much is luck?
Each script reads the same hints a model would. An answer computed at frame t lands at t + delay; delay 0 with a pace of 30 frames is the game that waits.
Usage: arena_scripts.py CODE_DIR OUT_DIR PLAN [WORKERS] (run with the code's own Python). PLAN is smoke, brawl or sides. Writes per-game-PLAN.jsonl and PLAN.md."""
import collections
import json
import math
import random
import statistics as st
import sys
from multiprocessing import Pool
from pathlib import Path

code, out, plan = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
workers = int(sys.argv[4]) if len(sys.argv) > 4 else 15
sys.path.insert(0, str(code / "python"))

from battle_city_bench.env import BattleCityEnv  # noqa: E402

DIRS = ("up", "down", "left", "right")
EAGLE_X = 96
CORE = (1, 10, 12, 13, 15, 17, 20, 25, 28, 29, 30, 34)


def me_of(view, slot):
    t = view["tanks"][0] if view["tanks"] else None
    return t if t is not None and t.get("player") == slot else None


def enemies(view, slot):
    teams = view["arena"]["teams"]
    return [t for t in view["tanks"] if t.get("player") not in (None, slot) and teams[t["player"]] != teams[slot]]


def clear_line(me):
    best = [(me["sight"][d]["distance"], d) for d in DIRS if me["sight"][d]["kind"] == "bot" and me["sight"][d]["bricks"] == 0]
    return min(best)[1] if best else None


def any_line(me):
    best = [(me["sight"][d]["bricks"], me["sight"][d]["distance"], d) for d in DIRS if me["sight"][d]["kind"] == "bot"]
    return min(best)[2] if best else None


def toward(me, target):
    dx, dy = target["x"] - me["x"], target["y"] - me["y"]
    if abs(dx) >= abs(dy):
        return "right" if dx > 0 else "left"
    return "down" if dy > 0 else "up"


def still(view, slot, rng):
    return {"move": "stop", "fire": False}


def turret(view, slot, rng):
    return {"move": "stop", "fire": True}


def face_up(view, slot, rng):
    return {"move": "stop", "face": "up", "fire": True}


def wander(view, slot, rng):
    return {"move": rng.choice(DIRS + ("stop",)), "fire": rng.random() < 0.5}


def aimer(view, slot, rng):
    """Stands where it is, faces whoever it has a line to, and holds the gun on."""
    me = me_of(view, slot)
    if me is None:
        return {"move": "stop", "fire": True}
    d = any_line(me)
    return {"move": "stop", "fire": True, **({"face": d} if d else {})}


def hunter(view, slot, rng):
    """Shoots when it has a clear line; otherwise drives to the nearest spot it can shoot from, then toward the nearest enemy."""
    me = me_of(view, slot)
    if me is None:
        return {"move": "stop", "fire": True}
    d = clear_line(me)
    if d:
        return {"move": "stop", "face": d, "fire": True}
    if me.get("shots"):
        s = min(me["shots"], key=lambda x: x["ticks"])
        return {"move": s["drive"], "distance": max(1.0, s["distance"]), "face": s["face"], "fire": True}
    foes = enemies(view, slot)
    if foes:
        near = min(foes, key=lambda t: abs(t["x"] - me["x"]) + abs(t["y"] - me["y"]))
        return {"move": toward(me, near), "fire": True}
    return {"move": "stop", "fire": True}


def dodger(view, slot, rng):
    """A hunter that first gets out of incoming bullets and lines of fire, and prefers shooting spots no one else covers."""
    me = me_of(view, slot)
    if me is None:
        return {"move": "stop", "fire": True}
    for threat in sorted(me.get("threats") or [], key=lambda x: x["ticks"]):
        ways = [w for w in threat.get("dodges") or [] if w.get("clear", True)]
        if ways:
            return {"move": ways[0]["direction"], "distance": max(1.0, ways[0].get("distance") or 16.0), "fire": True}
    d = clear_line(me)
    if d:
        return {"move": "stop", "face": d, "fire": True}
    for t in enemies(view, slot):
        aim = t.get("aim") or {}
        if aim.get("kind") == "bot" and aim.get("tankId") == me["id"] and aim.get("bricks") == 0:
            ways = [w for w in aim.get("dodges") or [] if w.get("clear", True)]
            if ways:
                return {"move": ways[0]["direction"], "distance": max(1.0, ways[0].get("distance") or 16.0), "fire": True}
    if me.get("shots"):
        safe = [s for s in me["shots"] if not [x for x in s.get("intoLineOf") or [] if x != s["tankId"]]] or me["shots"]
        s = min(safe, key=lambda x: x["ticks"])
        return {"move": s["drive"], "distance": max(1.0, s["distance"]), "face": s["face"], "fire": True}
    foes = enemies(view, slot)
    if foes:
        near = min(foes, key=lambda t: abs(t["x"] - me["x"]) + abs(t["y"] - me["y"]))
        return {"move": toward(me, near), "fire": True}
    return {"move": "stop", "fire": True}


def raider(view, slot, rng):
    """With eagles: shoots a clear line if it has one, else lines up with the other side's eagle and fires at it."""
    me = me_of(view, slot)
    if me is None:
        return {"move": "stop", "fire": True}
    d = clear_line(me)
    if d:
        return {"move": "stop", "face": d, "fire": True}
    way = "up" if view["arena"]["teams"][slot] == 0 else "down"
    dx = EAGLE_X - me["x"]
    if abs(dx) > 2:
        return {"move": "right" if dx > 0 else "left", "distance": abs(dx), "face": way, "fire": True}
    return {"move": way, "fire": True}


POLICIES = {f.__name__: f for f in (still, turret, face_up, wander, aimer, hunter, dodger, raider)}


def play(game):
    """Runs one game; every `checkpoints` second the kills so far are noted."""
    rng = random.Random(f"{game['stage']}/{game['seed']}/{game.get('rotation', 0)}/{game['tag']}")
    seats, delays = game["seats"], game["delays"]
    n = len(seats)
    pace = game.get("pace", 30)
    seconds = game["seconds"]
    with BattleCityEnv() as env:
        obs, _ = env.reset(stage=str(game["stage"]), seed=game["seed"], players=["agent"] * n, ticks_per_step=1, max_ticks=seconds * 60, text=False, arena=game["arena"])
        first_tick = obs["tick"]
        ask = [first_tick] * n
        landing = [None] * n  # (frame, action)
        marks = {}
        done, info = False, {}
        steps = 0
        while not done:
            now = obs["tick"]
            for i in range(n):
                if landing[i] is None and now >= ask[i]:
                    action = POLICIES[seats[i]](obs["views"][i], i, rng)
                    landing[i] = (now + delays[i], action)
            actions = [None] * n
            for i in range(n):
                if landing[i] is not None and landing[i][0] <= now:
                    actions[i] = landing[i][1]
                    landing[i] = None
                    ask[i] = now + max(1, pace if delays[i] == 0 else 1)
            due = [x for x in ask + [l[0] for l in landing if l is not None]]
            pending = [t for t in due if t > now]
            ticks = max(1, (min(pending) - now) if pending else 1)
            for c in game.get("checkpoints", ()):
                mark = c * 60
                if now < mark < now + ticks:
                    ticks = mark - now
            obs, _, term, trunc, info = env.step(actions, ticks=ticks)
            steps += 1
            done = term or trunc
            for c in game.get("checkpoints", ()):
                if c not in marks and obs["tick"] >= c * 60:
                    marks[c] = [sum(row) for row in obs["arena"]["kills"]]
        a = obs["arena"]
        return {"tag": game["tag"], "stage": game["stage"], "seed": game["seed"], "rotation": game.get("rotation", 0), "pace": pace, "order": game.get("order"), "seats": seats, "delays": delays, "teams": a["teams"], "result": info.get("result"), "end_s": obs["tick"] / 60, "kills": [sum(r) for r in a["kills"]], "matrix": a["kills"], "deaths": a["deaths"], "freezes": a["freezes"], "lives": a["lives"], "marks": marks, "steps": steps}


FFA = list(range(7))
ROSTER = ["dodger", "hunter", "aimer", "turret", "face_up", "wander", "still"]


def brawl_games(maps, seeds, seats, delays, seconds, tag, rotations=7, **extra):
    return [{"tag": tag, "stage": m, "seed": s, "rotation": r, "seats": seats, "delays": delays, "seconds": seconds, "checkpoints": (60, 120), "arena": {"teams": FFA, "rotation": r, **extra}} for m in maps for s in seeds for r in range(rotations)]


def rotated_games(maps, seeds, players, pace, seconds, tag, delays=None):
    """The sweep's design (llm/arena_sweep.py): each player takes each tank number on each map, so also each start, restart
    sequence and place in the engine's order. No answer delay: the game waits for every answer, then plays `pace` frames."""
    n = len(players)
    games = []
    for m in maps:
        for sd in seeds:
            for r in range(n):
                order = [(i + r) % n for i in range(n)]
                games.append({"tag": tag, "stage": m, "seed": sd, "rotation": r, "order": order, "pace": pace, "seats": [players[o] for o in order], "delays": [delays[o] for o in order] if delays else [0] * n,
                              "seconds": seconds, "checkpoints": (), "arena": {"teams": list(range(n))}})
    return games


def side_games(lone, pair, eagles, maps, seeds, delays, seconds, tag, pace=30):
    games = []
    for m in maps:
        for s in seeds:
            for teams in ([0, 1, 1], [1, 0, 0]):
                games.append({"tag": tag, "stage": m, "seed": s, "seats": [lone, *pair], "delays": delays, "seconds": seconds, "pace": pace, "checkpoints": (60,), "arena": {"teams": teams, "starts": "sides", "respawn": "start", "eagles": eagles}})
    return games


def build():
    if plan == "smoke":
        return brawl_games((1,), (6,), ROSTER, [0] * 7, 60, "smoke-turn", rotations=2) + brawl_games((1,), (6,), ROSTER, [120] * 7, 60, "smoke-2s", rotations=2) + side_games("dodger", ["hunter", "hunter"], False, (1,), (6,), [0, 0, 0], 60, "smoke-sides") + side_games("raider", ["raider", "raider"], True, (1,), (6,), [0, 0, 0], 60, "smoke-eagles")
    if plan == "brawl":
        games = []
        # Turn pace and real-time delays, the same mixed roster. Rotations, so each seat takes each start.
        games += brawl_games(CORE, (6,), ROSTER, [0] * 7, 180, "roster-turn")
        games += brawl_games(CORE, (6,), ROSTER, [120] * 7, 180, "roster-2s")
        # Same skill everywhere, to see how much a seat's luck moves its kills, and how many kills a game has.
        games += brawl_games(CORE, (6,), ["hunter"] * 7, [0] * 7, 180, "hunters-turn")
        games += brawl_games(CORE, (6,), ["dodger"] * 7, [0] * 7, 180, "dodgers-turn")
        # Same skill, each seat with one of the models' typical answer times: how much does speed alone give?
        model_delays = [12, 96, 102, 204, 228, 450, 930]
        games += brawl_games(CORE, (6,), ["hunter"] * 7, model_delays, 180, "hunters-model-delays")
        # A restart at the old start instead, to compare spawn camping.
        games += brawl_games(CORE, (6,), ROSTER, [0] * 7, 180, "roster-turn-fixed-restart", respawn="start")
        return games
    if plan == "sides":
        games = []
        for lone, pair, name in (("dodger", ["hunter", "hunter"], "dodger-v-2hunters"), ("hunter", ["hunter", "hunter"], "hunter-v-2hunters"), ("dodger", ["aimer", "aimer"], "dodger-v-2aimers"), ("dodger", ["wander", "wander"], "dodger-v-2wanderers"), ("hunter", ["dodger", "dodger"], "hunter-v-2dodgers"), ("dodger", ["dodger", "dodger"], "dodger-v-2dodgers")):
            games += side_games(lone, pair, False, CORE, (6, 7, 8), [0, 0, 0], 120, "noeagles-" + name)
        for lone, pair, name in (("raider", ["raider", "raider"], "raider-v-2raiders"), ("raider", ["hunter", "hunter"], "raider-v-2hunters"), ("hunter", ["raider", "raider"], "hunter-v-2raiders"), ("raider", ["wander", "wander"], "raider-v-2wanderers")):
            games += side_games(lone, pair, True, CORE, (6, 7, 8), [0, 0, 0], 120, "eagles-" + name)
        return games
    if plan == "paced":
        games = []
        for pace in (30, 60, 120, 240):
            games += rotated_games(CORE, (6,), ROSTER, pace, 60, f"ffa-roster-pace{pace}")
        games += rotated_games(CORE, (6,), ["hunter"] * 7, 120, 60, "ffa-hunters-pace120")
        games += rotated_games(CORE, (6,), ["dodger"] * 7, 120, 60, "ffa-dodgers-pace120")
        games += rotated_games(CORE, (6,), ["dodger", "hunter", "aimer", "turret", "wander", "still"], 120, 60, "ffa-six-pace120")
        # How much speed alone gives in real time, with each answer time taking each tank number.
        games += rotated_games(CORE, (6,), ["hunter"] * 7, 30, 60, "ffa-hunters-model-delays", delays=[12, 96, 102, 204, 228, 450, 930])
        games += rotated_games(CORE, (6,), ["dodger"] * 7, 30, 60, "ffa-dodgers-model-delays", delays=[12, 96, 102, 204, 228, 450, 930])
        for pace in (30, 120):
            for lone, pair, name in (("dodger", ["hunter", "hunter"], "dodger-v-2hunters"), ("dodger", ["aimer", "aimer"], "dodger-v-2aimers"), ("dodger", ["wander", "wander"], "dodger-v-2wanderers"),
                                     ("hunter", ["dodger", "dodger"], "hunter-v-2dodgers"), ("dodger", ["dodger", "dodger"], "dodger-v-2dodgers"), ("hunter", ["aimer", "aimer"], "hunter-v-2aimers")):
                games += side_games(lone, pair, False, CORE, (6, 7, 8), [0, 0, 0], 60, f"ota-pace{pace}-{name}", pace=pace)
        return games
    raise SystemExit(f"unknown plan {plan}")


def boot(values, n=4000):
    rng = random.Random(0)
    means = sorted(st.mean(rng.choices(values, k=len(values))) for _ in range(n))
    return means[int(0.025 * n)], means[int(0.975 * n) - 1]


def report_brawl(rows):
    L = ["# Free test of the free-for-all, scripts only", "", "All 7 seats; each rotation gives a seat a different start. Kills per game, up to 60 s, 120 s and the 180 s limit. No model. Exploratory.", ""]
    for tag in dict.fromkeys(r["tag"] for r in rows):
        g = [r for r in rows if r["tag"] == tag]
        L += [f"## {tag}: {len(g)} games", "", f"Game length {st.mean(r['end_s'] for r in g):.0f} s; ended early {sum(r['result'] != 'timeout' for r in g)} of {len(g)}; kills in a game, all tanks: {st.mean(sum(r['marks'].get(60, r['kills'])) for r in g):.1f} by 60 s, {st.mean(sum(r['marks'].get(120, r['kills'])) for r in g):.1f} by 120 s, {st.mean(sum(r['kills']) for r in g):.1f} by the end; lives lost {st.mean(sum(r['deaths']) for r in g):.1f}.", "",
              "| Seat | Script | Answer delay, frames | Kills by 60 s (95%) | by 120 s | by end | Lives lost | Top kills by 60 s, games |", "|---|---|---|---|---|---|---|---|"]
        for i, seat in enumerate(g[0]["seats"]):
            k60 = [r["marks"].get(60, r["kills"])[i] for r in g]
            k120 = [r["marks"].get(120, r["kills"])[i] for r in g]
            ke = [r["kills"][i] for r in g]
            lo, hi = boot(k60)
            top = sum(k60[j] == max(g[j]["marks"].get(60, g[j]["kills"])) and k60[j] > 0 for j in range(len(g)))
            L.append(f"| {i} | {seat} | {g[0]['delays'][i]} | {st.mean(k60):.2f} ({lo:.2f}-{hi:.2f}) | {st.mean(k120):.2f} | {st.mean(ke):.2f} | {st.mean(r['deaths'][i] for r in g):.2f} | {top} |")
        a = [v for r in g for v in r["marks"].get(60, r["kills"])]
        L += ["", f"Spread of one seat's kills by 60 s in one game: SD {st.pstdev(a):.2f}, mean {st.mean(a):.2f}.", ""]
    return L


def report_paced(rows):
    L = ["# Free test at a fair pace, scripts only", "", "The game waits for every answer, then plays the pace (120 frames = 2 s), so answer speed can't matter. Each player takes each tank number on each map. 60 s, 3 lives. No model. Exploratory.", ""]
    for tag in dict.fromkeys(r["tag"] for r in rows if r["order"]):
        g = [r for r in rows if r["tag"] == tag]
        n = len(g[0]["order"])
        names = [None] * n
        for slot, o in enumerate(g[0]["order"]):
            names[o] = g[0]["seats"][slot]
        per = {i: {"k": [], "d": [], "top": 0} for i in range(n)}
        for r in g:
            best = max(r["kills"])
            for slot, o in enumerate(r["order"]):
                per[o]["k"].append(r["kills"][slot])
                per[o]["d"].append(r["deaths"][slot])
                per[o]["top"] += r["kills"][slot] == best and best > 0
        a = [v for r in g for v in r["kills"]]
        L += [f"## {tag}: {len(g)} games", "", f"Kills in a game, all tanks: {st.mean(sum(r['kills']) for r in g):.1f}; ended early {sum(r['result'] != 'timeout' for r in g)} of {len(g)}; game length {st.mean(r['end_s'] for r in g):.0f} s; SD of one tank's kills in a game {st.pstdev(a):.2f}, mean {st.mean(a):.2f}.", "",
              "| Player | Kills (95%) | Lives lost | Top kills, games |", "|---|---|---|---|"]
        for i in sorted(per, key=lambda i: -st.mean(per[i]["k"])):
            lo, hi = boot(per[i]["k"])
            delay = next(r["delays"][slot] for r in g[:1] for slot, o in enumerate(r["order"]) if o == i)
            label = f"{names[i]}, answers in {delay / 60:.1f} s" if delay else names[i]
            L.append(f"| {i} {label} | {st.mean(per[i]['k']):.2f} ({lo:.2f}-{hi:.2f}) | {st.mean(per[i]['d']):.2f} | {per[i]['top']} |")
        L.append("")
    sides = [r for r in rows if not r["order"]]
    if sides:
        L += ["## One against two", ""] + report_sides(sides)[2:]
    return L


def report_sides(rows):
    L = ["# Free test of one against two, scripts only", "", "12 core maps x 3 variations x both sides: the lone tank at the bottom and at the top. Turn pace; 120 s limit; 3 lives each. No model. Exploratory.", "",
         "| Match-up | Games | Lone wins | Pair wins | Draw or time up | Game s | Median s | Lone kills | Pair kills | Lone wins or leads on kills at 60 s | Friendly freezes a game |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for tag in dict.fromkeys(r["tag"] for r in rows):
        g = [r for r in rows if r["tag"] == tag]
        wins = sum((r["result"] == f"team{r['teams'][0]}") for r in g)
        lost = sum(r["result"] in ("team0", "team1") and r["result"] != f"team{r['teams'][0]}" for r in g)
        lead = sum((r["marks"].get(60, r["kills"])[0] > sum(r["marks"].get(60, r["kills"])[1:])) or r["result"] == f"team{r['teams'][0]}" for r in g)
        L.append(f"| {tag} | {len(g)} | {wins} | {lost} | {len(g) - wins - lost} | {st.mean(r['end_s'] for r in g):.0f} | {st.median(r['end_s'] for r in g):.0f} | {st.mean(r['kills'][0] for r in g):.2f} | {st.mean(sum(r['kills'][1:]) for r in g):.2f} | {lead} | {st.mean(sum(r['freezes']) for r in g):.2f} |")
    return L


if __name__ == "__main__":
    games = build()
    with Pool(workers) as pool:
        rows = pool.map(play, games, chunksize=1)
    out.mkdir(parents=True, exist_ok=True)
    (out / f"per-game-{plan}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    lines = report_paced(rows) if plan == "paced" else report_sides([r for r in rows if len(r["seats"]) == 3]) if plan == "sides" else report_brawl([r for r in rows if len(r["seats"]) == 7])
    if plan == "smoke":
        lines += report_sides([r for r in rows if len(r["seats"]) == 3])
    text = "\n".join(lines) + "\n"
    (out / f"{plan}.md").write_text(text)
    print(text)
