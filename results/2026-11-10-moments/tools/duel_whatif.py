"""Duels, what if: each moment of duel_moments.json replayed with other answers (free; no model; exploratory, 11 Nov 2026).

    python -I results/2026-11-10-moments/tools/duel_whatif.py WORKERS PLAYER [PLAYER ...]     # repo root

An enemy faces the player exactly lined up (duel_moments.py). Each moment is replayed exactly from its log to the start
of its answer, then for three answers (1.5 s, 90 frames, one frame at a time), from a fresh replay each:
  real    the three logged answers (must reproduce whether the tank was destroyed: the check);
  shoot   stay facing the enemy and fire, three times (shooting it out head-on);
  step    the first sideways way out that DANGER lists (its distance), then stay without firing twice;
Outcomes: the player's tank destroyed, the enemy's hits taken from the player's bullets, and whether it was destroyed by
one (ahead_whatif.outcome). One draw per variant; only totals over many moments mean anything.
Writes outputs/duel_whatif_<PLAYER>.jsonl.
"""
import json
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parents[1] / "outputs"
sys.path.insert(0, str(ROOT / "python"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from ahead_whatif import LABELS, outcome  # noqa: E402
from attack_frames import trim  # noqa: E402

STAY = {"move": "stop", "fire": False}


def run(env, cfg, turns, i, actions):
    from battle_city_bench.llm.replay import _reset
    from battle_city_bench.llm.seats import same_state, state_of
    obs = _reset(env, cfg, cfg["decision_ticks"])
    for t in turns[:i]:
        obs, *_ = env.step(t["action"])
    if i and "after" in turns[i - 1] and not same_state(turns[i - 1]["after"], state_of(obs)):
        raise RuntimeError(f"turn {turns[i]['turn']}: replay out of step with the log")
    start = trim(obs)
    frames = []
    for action in actions:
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


def way_out(prompt, letter):
    if "\nDANGER:" not in prompt:
        return None
    lines = prompt.split("\nDANGER:", 1)[1].split("\n\n", 1)[0].split("\n")
    on = False
    for ln in lines:
        if re.match(rf"^\s+Enemy {letter} is facing you", ln):
            on = True
            continue
        if on:
            m = re.match(r"^\s+(?:Safest|Or|Only way): move (up|down|left|right) ([0-9.]+) cells", ln)
            if m:
                return {"move": m[1], "fire": False, "distance": round(float(m[2]) * 8, 3)}
            if not ln.startswith("    "):
                return None
    return None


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
            logged = [turns[j]["action"] if j < len(turns) else None for j in (i, i + 1, i + 2)]
            died_log = any("YOU WERE DESTROYED" in (turns[j].get("outcome") or "") for j in (i, i + 1, i + 2) if j < len(turns))
            shoot = {"move": "stop", "face": m["toward"], "fire": True}
            variants = {"real": logged, "shoot": [shoot, shoot, shoot]}
            step = way_out(turns[i].get("prompt") or "", m["target"])
            if step is not None:
                variants["step"] = [step, STAY, STAY]
            out = dict(m, player=player, died_log=died_log, step_action=step)
            for name, acts in variants.items():
                start, frames = run(env, cfg, turns, i, acts)
                o = outcome(start, frames, m)
                o["target_hits"] = sum(h["target"] for h in o["hits"]) + int(o["target_killed"])
                out[name] = o
            out["check"] = out["real"]["died"] == died_log
            rows.append(out)
    return rows


def main(workers, players):
    picked = json.loads((OUT / "duel_moments.json").read_text())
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
        with open(OUT / f"duel_whatif_{player}.jsonl", "w") as f:
            for r in rows:
                f.write(json.dumps(r) + "\n")
        bad = [r for r in rows if not r["check"]]
        print(player, len(rows), "moments;", len(bad), "failed the check", flush=True)


if __name__ == "__main__":
    main(int(sys.argv[1]), sys.argv[2:] or list(LABELS))
