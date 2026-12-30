"""Head-on attacks, frame by frame (free; no model; replays the archived base-game logs; exploratory, 11 Nov 2026).

    nice -n 10 .venv/bin/python -I results/2026-11-10-moments/tools/attack_frames.py PLAYER [PLAYER ...]   # repo root

The attacks are the ones named_lines.py found (outputs/named_lines_samples.json): a calm answer that ends in the line of
fire of an enemy the turn text named, fires or turns to face at the end of its drive, and whose plan names that enemy.
Each game is replayed exactly from its log; the attack's answer and the next one (1 s of game time, 60 frames) are run one
frame at a time with the logged actions, and every replayed turn is checked against the logged state after it.
Per attack it records what the turn text cannot show: the player's tank (stars, shield), the target's hit points, the
frame each side first fired, the two tanks' distance and sideways offset at those frames, the frames in which the
target's own fire rule could pick the player (it faces the player, offset 8 px or less, 96 px or nearer: the enemy then
fires with probability 0.5 at each fire check, every 200-300 ms; battle-city/src/engine/ai/env.ts determineFire), and
how it ended (who died, by whose bullet, bullets cancelled).
Writes outputs/attack_frames_<PLAYER>.jsonl.
"""
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parents[1] / "outputs"
sys.path.insert(0, str(ROOT / "python"))
from battle_city_bench import BattleCityEnv  # noqa: E402
from battle_city_bench.llm.replay import _reset  # noqa: E402
from battle_city_bench.llm.seats import same_state, state_of  # noqa: E402

LABELS = {"Opus": "opus-v1.2", "Sol": "sol-v1.2-105", "Sonnet": "sonnet-v1.2-125", "Haiku": "haiku-v1.2-125",
          "Luna": "luna-v1.2-125", "GLM": "glm5-v1.2"}
FIRE_RANGE, FIRE_OFFSET = 96, 8  # ai/env.ts FireThreshold.playerTank, determineFire


def enemy_letters(prompt):
    if "ENEMIES ON THE FIELD:" not in prompt:
        return {}
    block = prompt.split("ENEMIES ON THE FIELD:", 1)[1].split("\n\n", 1)[0]
    out = {}
    for m in re.finditer(r"^\s+([A-Z]\w*): (\w+), (\d+) hp, row ([\d.]+), col ([\d.]+), facing (\w+)", block, re.M):
        out[m[1]] = {"level": m[2], "hp": int(m[3]), "row": float(m[4]), "col": float(m[5]), "facing": m[6]}
    return out


def you_line(prompt):
    m = re.search(r"^YOU \(P1\): (.*)$", prompt, re.M)
    return m[1] if m else ""


def find_target(obs, info):
    best, gap = None, 99
    for t in obs["tanks"]:
        if t["side"] != "bot":
            continue
        d = abs(t["y"] / 8 - info["row"]) + abs(t["x"] / 8 - info["col"])
        if d < gap:
            best, gap = t, d
    return best if gap <= 0.15 else None


def forward(subject, obj, direction):
    """ai/env.ts RelativePosition.getForwardInfo: length along `direction` from subject to obj, and sideways offset."""
    dx, dy = obj["x"] - subject["x"], obj["y"] - subject["y"]
    return {"left": (-dx, abs(dy)), "right": (dx, abs(dy)), "up": (-dy, abs(dx)), "down": (dy, abs(dx))}[direction]


def snap(t):
    return None if t is None else {"x": t["x"], "y": t["y"], "dir": t["direction"], "level": t["level"], "hp": t.get("hp"),
                                   "helmet": t.get("helmet", 0), "cooldown": t.get("cooldown"), "moving": t.get("moving")}


def trim(obs):
    return {"tanks": [{k: x.get(k) for k in ("id", "side", "x", "y", "direction", "level", "hp", "helmet", "cooldown", "moving")}
                      for x in obs["tanks"]],
            "bullets": [{k: b.get(k) for k in ("id", "side", "tankId", "x", "y", "direction")} for b in obs["bullets"]]}


def me_of(obs):
    return next((x for x in obs["tanks"] if x["side"] == "player"), None)


def analyse(start, frames, t, target_letter):
    """start: the state before the attack's answer; frames: the trimmed states after each frame of that answer and the
    next (60 at most). Returns the attack's record."""
    prompt = t.get("prompt") or ""
    letters = enemy_letters(prompt)
    me0 = me_of(start)
    tgt0 = find_target(start, letters[target_letter]) if target_letter in letters else None
    rec = {"turn": t["turn"], "target": target_letter, "you": you_line(prompt), "me0": snap(me0), "tgt0": snap(tgt0),
           "tgt_text": letters.get(target_letter), "n_enemies": len(letters)}
    if me0 is None or tgt0 is None:
        rec["error"] = "no tank" if me0 is None else "target not found"
    tid = tgt0 and tgt0["id"]
    myid = me0 and me0["id"]
    per = []
    me_alive_prev, tgt_alive_prev = me0 is not None, tgt0 is not None
    bullets_prev = {b["id"]: b for b in start["bullets"]}
    me_prev, tgt_prev = me0, tgt0
    ev = defaultdict(list)
    for f, obs in enumerate(frames, 1):
        tanks = {x["id"]: x for x in obs["tanks"]}
        me = tanks.get(myid) if myid is not None else None
        tgt = tanks.get(tid) if tid is not None else None
        bullets = {b["id"]: b for b in obs["bullets"]}
        for bid, b in bullets.items():
            if bid not in bullets_prev:
                who = "me" if (b["side"] == "player" and b["tankId"] == myid) else ("tgt" if b["tankId"] == tid else "other")
                shooter = me_prev if who == "me" else tgt_prev if who == "tgt" else tanks.get(b["tankId"])
                other = tgt_prev if who == "me" else me_prev
                geo = forward(shooter, other, b["direction"]) if shooter is not None and other is not None else None
                ev["fire_" + who].append({"f": f, "dir": b["direction"], "len": geo and geo[0], "off": geo and geo[1]})
        gone = [bullets_prev[bid] for bid in bullets_prev if bid not in bullets]
        gone_me = [b for b in gone if b["side"] == "player"]
        gone_bot = [b for b in gone if b["side"] == "bot"]
        for a in gone_me:
            for c in gone_bot:
                if abs(a["x"] - c["x"]) + abs(a["y"] - c["y"]) <= 16:
                    ev["cancel"].append({"f": f, "bot_tank": "tgt" if c["tankId"] == tid else "other"})
        if me_alive_prev and me is None:
            ref = me_prev
            gone_bot.sort(key=lambda b: abs(b["x"] + 1.5 - ref["x"] - 8) + abs(b["y"] + 1.5 - ref["y"] - 8))
            k = gone_bot[0] if gone_bot else None
            ev["me_died"].append({"f": f, "by": None if k is None else ("tgt" if k["tankId"] == tid else "other")})
            me_alive_prev = False
        if tgt_alive_prev and tgt is None:
            by_me = any(abs(b["x"] + 1.5 - tgt_prev["x"] - 8) + abs(b["y"] + 1.5 - tgt_prev["y"] - 8) <= 16 for b in gone_me)
            ev["tgt_died"].append({"f": f, "by_me": by_me})
            tgt_alive_prev = False
        elif tgt is not None and tgt_prev is not None and (tgt.get("hp") or 0) < (tgt_prev.get("hp") or 0):
            ev["tgt_hit"].append({"f": f})
        if me is not None and tgt is not None:
            ln, off = forward(tgt, me, tgt["direction"])
            me_ln, me_off = forward(me, tgt, me["direction"])
            per.append({"f": f, "tgt_aims": 0 <= ln <= FIRE_RANGE and off <= FIRE_OFFSET,
                        "me_aims": 0 <= me_ln and me_off <= 9.5, "len": ln, "off": off, "me_moving": me.get("moving"),
                        "tgt_cd": tgt.get("cooldown"), "me_dir": me["direction"], "tgt_dir": tgt["direction"],
                        "me_xy": (me["x"], me["y"]), "tgt_xy": (tgt["x"], tgt["y"]), "me_cd": me.get("cooldown")})
        bullets_prev, me_prev, tgt_prev = bullets, (me or me_prev), (tgt or tgt_prev)
    rec["events"] = dict(ev)
    exposed = [x["f"] for x in per if x["tgt_aims"]]
    rec["first_exposed"] = exposed[0] if exposed else None
    rec["exposed_frames"] = len(exposed)
    aims = [x["f"] for x in per if x["me_aims"]]
    rec["first_me_aims"] = aims[0] if aims else None
    rec["frames"] = per
    rec["n_frames"] = len(frames)
    return rec


def main(players):
    samples = json.loads((OUT / "named_lines_samples.json").read_text())
    for player in players:
        attacks = defaultdict(dict)
        for a in samples[player]["attack"]:
            attacks[(a["map"], a["variation"])][a["turn"]] = a
        manifest = json.loads(next((ROOT / "results").glob(f"*/sweeps/{LABELS[player]}.json")).read_text())
        out = open(OUT / f"attack_frames_{player}.jsonl", "w")
        n = 0
        for g in manifest["games"]:
            key = (int(g["stage"]), int(g["seed"]))
            if key not in attacks:
                continue
            recs = [json.loads(l) for l in open(ROOT / "runs" / g["log"])]
            cfg, turns = recs[0], [r for r in recs if r["type"] == "turn"]
            want = attacks[key]
            idx = {i for i, t in enumerate(turns) if t["turn"] in want}
            starts, frames = {}, defaultdict(list)
            with BattleCityEnv() as env:
                obs = _reset(env, cfg, cfg["decision_ticks"])
                for i, t in enumerate(turns):
                    if i in idx:
                        starts[i] = trim(obs)
                    if i in idx or (i - 1) in idx:
                        ended = False
                        for f in range(1, cfg["decision_ticks"] + 1):
                            obs, _, term, trunc, info = env.step(t["action"] if f == 1 else None, ticks=1)
                            frames[i].append(trim(obs))
                            if term or trunc:
                                ended = True
                                break
                    else:
                        obs, _, term, trunc, info = env.step(t["action"])
                        ended = term or trunc
                    if "after" in t and not ended and not same_state(t["after"], state_of(obs)):
                        raise RuntimeError(f"{g['log']} turn {t['turn']}: replay out of step with the log")
                    if ended:
                        break
            for i in sorted(idx):
                a = want[turns[i]["turn"]]
                rec = analyse(starts[i], frames[i] + frames.get(i + 1, []), turns[i], a["enemy"])
                nx = turns[i + 1] if i + 1 < len(turns) else None
                rec.update(player=player, map=key[0], variation=key[1], died_within_1s=a["died_within_1s"], plan=a["plan"],
                           move=a["move"], fire=a["fire"], then_face=a["then_face"], cells=(turns[i]["decision"] or {}).get("cells"),
                           next_action=nx and nx["action"], next_plan=nx and (nx.get("decision") or {}).get("plan"),
                           next_cells=nx and (nx.get("decision") or {}).get("cells"),
                           next_then_face=nx and (nx.get("decision") or {}).get("then_face"))
                out.write(json.dumps(rec) + "\n")
                n += 1
        out.close()
        print(player, n, "attacks of", len(samples[player]["attack"]), flush=True)


if __name__ == "__main__":
    main(sys.argv[1:] or list(LABELS))
