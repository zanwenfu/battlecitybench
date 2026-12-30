"""Head-on attacks, what if: the same moment replayed with another choice (free; no model; exploratory, 11 Nov 2026).

    python -I results/2026-11-10-moments/tools/attack_whatif.py WORKERS PLAYER [PLAYER ...]     # repo root

For every attack in outputs/attack_frames_<PLAYER>.jsonl, the game is replayed exactly from its log to the start of the
attack's answer, and that answer is replaced by one of these (each from a fresh replay):
  real      the logged answer and the logged next answer (must reproduce the logged outcome: the check);
  actual    the logged answer, then the fixed next answer below;
  listed    the spot WHERE TO SHOOT FROM listed for the target (its way, distance and facing), fire, then the fixed next;
  exact     the logged answer's way and facing, with the distance that ends exactly in the target's lane (its row or col
            at the start of the answer); only when the logged answer drives sideways into the lane, then the fixed next;
  hold      stay, don't fire, for both answers (the cost of not attacking);
The fixed next answer is: stay and fire (keep shooting the way the tank faces). The engine's enemies draw from one seeded
random stream, so a changed answer can change later draws: each outcome is one draw, and only totals over many attacks
mean anything. Outcomes over the two answers (1 s, 60 frames): the player's tank destroyed, the target destroyed by the
player's bullet, and the frame-level record of attack_frames.analyse.
Writes outputs/attack_whatif_<PLAYER>.jsonl.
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
from attack_frames import LABELS, analyse, trim  # noqa: E402

AX = {"left": ("x", -1), "right": ("x", 1), "up": ("y", -1), "down": ("y", 1)}
STAY_FIRE = {"move": "stop", "fire": True}
STAY = {"move": "stop", "fire": False}


def listed_spot(prompt, letter):
    if "WHERE TO SHOOT FROM" not in prompt:
        return None
    block = prompt.split("WHERE TO SHOOT FROM", 1)[1].split("\n\n", 1)[0]
    for line in block.splitlines():
        if re.search(rf"\b{letter}\b", line):
            m = re.search(r"drive (up|down|left|right) ([0-9.]+) cells to (?:row|col) [0-9.]+, then face (up|down|left|right)",
                          line)
            if m:
                return {"move": m[1], "fire": True, "distance": round(float(m[2]) * 8, 3), "face": m[3]}
            if re.search(r"face (up|down|left|right)", line) and "drive" not in line:
                f = re.search(r"face (up|down|left|right)", line)[1]
                return {"move": "stop", "face": f, "fire": True}  # the engine's form of a turn in place
            return None
    return None


def exact_action(rec, real):
    mv, face = real.get("move"), real.get("face")
    if mv not in AX or face not in AX:
        return None
    a, sgn = AX[mv]
    if AX[face][0] == a:
        return None  # drives along the lane, not sideways into it
    me, tg = rec["me0"], rec["tgt0"]
    d = (tg[a] - me[a]) * sgn
    if d <= 0:
        return None
    return {"move": mv, "fire": True, "distance": round(d, 3), "face": face}


def play(env, cfg, turns, i, first, second, letter):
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
    r = analyse(start, frames, turns[i], letter)
    ev = r["events"]
    return {"died": bool(ev.get("me_died")), "died_f": (ev.get("me_died") or [{}])[0].get("f"),
            "died_by": (ev.get("me_died") or [{}])[0].get("by"),
            "killed": any(e["by_me"] for e in ev.get("tgt_died", [])), "tgt_fired": bool(ev.get("fire_tgt")),
            "me_fired": bool(ev.get("fire_me")), "first_shot": (ev.get("fire_me") or [None])[0],
            "cancel": any(c["bot_tank"] == "tgt" for c in ev.get("cancel", [])), "exposed": r["exposed_frames"]}


def game_job(args):
    player, log, attacks = args
    from battle_city_bench import BattleCityEnv
    recs = [json.loads(l) for l in open(ROOT / "runs" / log)]
    cfg, turns = recs[0], [r for r in recs if r["type"] == "turn"]
    pos = {t["turn"]: i for i, t in enumerate(turns)}
    rows = []
    with BattleCityEnv() as env:
        for rec in attacks:
            i = pos[rec["turn"]]
            real, nxt = turns[i]["action"], (turns[i + 1]["action"] if i + 1 < len(turns) else None)
            variants = {"real": (real, nxt), "actual": (real, STAY_FIRE), "hold": (STAY, STAY)}
            ls = listed_spot(turns[i].get("prompt") or "", rec["target"])
            if ls is not None:
                variants["listed"] = (ls, STAY_FIRE)
            ex = exact_action(rec, real)
            if ex is not None:
                variants["exact"] = (ex, STAY_FIRE)
            out = {"player": player, "map": rec["map"], "variation": rec["variation"], "turn": rec["turn"],
                   "target": rec["target"], "shield": (rec["me0"] or {}).get("helmet", 0) > 0,
                   "logged_died": rec["died_within_1s"], "real_action": real, "listed_action": ls, "exact_action": ex}
            for name, (a1, a2) in variants.items():
                out[name] = play(env, cfg, turns, i, a1, a2, rec["target"])
            out["check"] = out["real"]["died"] == rec["died_within_1s"]
            rows.append(out)
    return rows


def main(workers, players):
    for player in players:
        recs = [json.loads(l) for l in open(OUT / f"attack_frames_{player}.jsonl")]
        recs = [r for r in recs if "error" not in r]
        manifest = json.loads(next((ROOT / "results").glob(f"*/sweeps/{LABELS[player]}.json")).read_text())
        logs = {(int(g["stage"]), int(g["seed"])): g["log"] for g in manifest["games"]}
        by_game = {}
        for r in recs:
            by_game.setdefault((r["map"], r["variation"]), []).append(r)
        jobs = [(player, logs[k], v) for k, v in sorted(by_game.items())]
        with ProcessPoolExecutor(max_workers=workers) as pool:
            results = list(pool.map(game_job, jobs))
        rows = [r for rs in results for r in rs]
        with open(OUT / f"attack_whatif_{player}.jsonl", "w") as f:
            for r in rows:
                f.write(json.dumps(r) + "\n")
        bad = [r for r in rows if not r["check"]]
        print(player, len(rows), "attacks;", len(bad), "failed the check", flush=True)


if __name__ == "__main__":
    main(int(sys.argv[1]), sys.argv[2:] or list(LABELS))
