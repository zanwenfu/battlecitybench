"""Shooting ahead, what if: each moment of ahead_moments.json replayed with other answers (free; no model; exploratory,
11 Nov 2026).

    python -I results/2026-11-10-moments/tools/ahead_whatif.py WORKERS PLAYER [PLAYER ...]     # repo root

Every moment is replayed exactly from its log to the start of its answer (each replayed turn checked against the logged
state after it), and the answer is replaced by one of these, each from a fresh replay:
  real    the logged answer and the logged next answer (must reproduce whether the tank was destroyed: the check);
  logged  the logged answer, then stay without firing;
  ahead   turn in place to face the moment's direction and fire, then stay without firing;
  hold    stay without firing, twice.
The second answer is the same 'stay' in the last three, so they differ only in the first answer. Over the two answers
(1 s, 60 frames, run one frame at a time): which enemy tanks a bullet of the player's destroyed or hit, whether that
was the moment's target (for 'crossing', the enemy the moment names, found by its position; for 'spawn', a tank that
was not on the field at the start and first shows up within 1.5 cells of the spawn position), and whether the player's
tank was destroyed. The enemies draw from one seeded random stream, so a changed answer can change later draws: each
outcome is one draw, and only totals over many moments mean anything.
Writes outputs/ahead_whatif_<PLAYER>.jsonl.
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parents[1] / "outputs"
sys.path.insert(0, str(ROOT / "python"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from attack_frames import trim  # noqa: E402

LABELS = {"Opus": "opus-v1.2", "Sol": "sol-v1.2-105", "Sonnet": "sonnet-v1.2-125", "Haiku": "haiku-v1.2-125",
          "Luna": "luna-v1.2-125", "GLM": "glm5-v1.2", "Jev": "jev-v1.2"}
STAY = {"move": "stop", "fire": False}
NEAR_PX = 16  # a vanished bullet this close (box centres, Manhattan) to a destroyed or hit tank is the one that hit it


def run(env, cfg, turns, i, first, second):
    from battle_city_bench.llm.replay import _reset
    from battle_city_bench.llm.seats import same_state, state_of
    obs = _reset(env, cfg, cfg["decision_ticks"])
    for t in turns[:i]:
        obs, *_ = env.step(t["action"])
    if i and "after" in turns[i - 1] and not same_state(turns[i - 1]["after"], state_of(obs)):
        raise RuntimeError(f"turn {turns[i]['turn']}: replay out of step with the log")
    start = trim(obs)
    frames = []
    for action in (first, second):
        if action is None:
            break
        ended = False
        for f in range(1, cfg["decision_ticks"] + 1):
            obs, _, term, trunc, _ = env.step(action if f == 1 else None, ticks=1)
            frames.append(trim(obs))
            if term or trunc:
                ended = True
                break
        if ended:
            break
    return start, frames


def centre(t):
    return t["x"] + 8, t["y"] + 8


def outcome(start, frames, m):
    me0 = next((t for t in start["tanks"] if t["side"] == "player"), None)
    myid = me0 and me0["id"]
    bots0 = {t["id"]: t for t in start["tanks"] if t["side"] == "bot"}
    target = None
    if m["kind"] == "crossing":
        r, c = m["tpos"]
        best = min(bots0.values(), key=lambda t: abs(t["y"] / 8 - r) + abs(t["x"] / 8 - c), default=None)
        if best is not None and abs(best["y"] / 8 - r) + abs(best["x"] / 8 - c) <= 0.15:
            target = best["id"]
    res = {"died": False, "died_f": None, "kills": [], "hits": [], "fired_f": None, "target_found": target is not None
           or m["kind"] == "spawn", "target_killed": False, "target_hit": False}
    prev_t = {t["id"]: t for t in start["tanks"]}
    prev_b = {b["id"]: b for b in start["bullets"]}
    first_seen = {}
    for f, obs in enumerate(frames, 1):
        tanks = {t["id"]: t for t in obs["tanks"]}
        bullets = {b["id"]: b for b in obs["bullets"]}
        for tid, t in tanks.items():
            if t["side"] == "bot" and tid not in bots0 and tid not in first_seen:
                first_seen[tid] = (t["x"] / 8, t["y"] / 8)
                if m["kind"] == "spawn" and target is None:
                    r, c = m["tpos"]
                    if abs(t["y"] / 8 - r) <= 1.5 and abs(t["x"] / 8 - c) <= 1.5:
                        target = tid
        if res["fired_f"] is None and any(b["side"] == "player" and b["tankId"] == myid and bid not in prev_b
                                          for bid, b in bullets.items()):
            res["fired_f"] = f
        gone_mine = [b for bid, b in prev_b.items() if bid not in bullets and b["side"] == "player" and b["tankId"] == myid]
        for tid, t in prev_t.items():
            if t["side"] != "bot":
                continue
            cx, cy = centre(t)
            by_me = any(abs(b["x"] + 1.5 - cx) + abs(b["y"] + 1.5 - cy) <= NEAR_PX for b in gone_mine)
            if tid not in tanks and by_me:
                res["kills"].append({"f": f, "new": tid not in bots0, "target": tid == target})
                res["target_killed"] |= tid == target
                res["target_hit"] |= tid == target
            elif tid in tanks and (tanks[tid].get("hp") or 0) < (t.get("hp") or 0) and by_me:
                res["hits"].append({"f": f, "target": tid == target})
                res["target_hit"] |= tid == target
        if myid is not None and myid in prev_t and myid not in tanks and not res["died"]:
            res["died"], res["died_f"] = True, f
        prev_t, prev_b = tanks, bullets
    res["n_frames"] = len(frames)
    return res


def game_job(args):
    player, log, moments = args
    from battle_city_bench import BattleCityEnv
    recs = [json.loads(line) for line in open(ROOT / "runs" / log)]
    cfg, turns = recs[0], [r for r in recs if r["type"] == "turn"]
    pos = {t["turn"]: i for i, t in enumerate(turns)}
    rows = []
    with BattleCityEnv() as env:
        for m in moments:
            i = pos[m["turn"]]
            real, nxt = turns[i]["action"], (turns[i + 1]["action"] if i + 1 < len(turns) else None)
            died_log = any("YOU WERE DESTROYED" in (turns[j].get("outcome") or "") for j in (i, i + 1) if j < len(turns))
            variants = {"real": (real, nxt), "logged": (real, STAY), "ahead": ({"move": "stop", "face": m["dir"], "fire": True}, STAY),
                        "hold": (STAY, STAY)}
            out = dict(m, player=player, died_log=died_log, real_action=real)
            for name, (a1, a2) in variants.items():
                start, frames = run(env, cfg, turns, i, a1, a2)
                out[name] = outcome(start, frames, m)
            out["check"] = out["real"]["died"] == died_log
            rows.append(out)
    return rows


def main(workers, players):
    picked = json.loads((OUT / "ahead_moments.json").read_text())
    for player in players:
        manifest = json.loads(next((ROOT / "results").glob(f"*/sweeps/{LABELS[player]}.json")).read_text())
        logs = {(int(g["stage"]), int(g["seed"])): g["log"] for g in manifest["games"]}
        by_game = {}
        for m in picked[player]:
            by_game.setdefault((m["map"], m["variation"]), []).append(m)
        jobs = [(player, logs[k], v) for k, v in sorted(by_game.items())]
        with ProcessPoolExecutor(max_workers=workers) as pool:
            results = list(pool.map(game_job, jobs))
        rows = [r for rs in results for r in rs]
        with open(OUT / f"ahead_whatif_{player}.jsonl", "w") as f:
            for r in rows:
                f.write(json.dumps(r) + "\n")
        bad = [r for r in rows if not r["check"]]
        print(player, len(rows), "moments;", len(bad), "failed the check", flush=True)


if __name__ == "__main__":
    main(int(sys.argv[1]), sys.argv[2:] or list(LABELS))
