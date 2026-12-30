"""Duels: an enemy faces the player exactly lined up, and what each player did; armor tanks (2+ hp) against 1-hp enemies
(free; reads the turn table built by turn_table.py; exploratory, 11 Nov 2026).

    python3 -I results/2026-11-10-moments/tools/duel_moments.py TABLEDIR          # repo root

A moment: DANGER names exactly one enemy facing the player with a clear shot, exactly lined up (bullets meet), the
player's gun can fire and none of that enemy's bullets is already on the way. The rules text says an armor tank takes 4
hits: "don't shoot it out head-on; get out of its line and hit it from the side or from behind"; DANGER ranks shooting
last for it ("its shots can get through between yours"). The answer 'shoots back' when it stays or turns in place (or
drives toward the enemy) facing it and fires; 'steps out' when it drives one of DANGER's sideways ways out.
Writes outputs/duel_moments.json: every armor moment (2+ hp) and up to 100 1-hp moments per player (fixed seed), for
duel_whatif.py.
"""
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from ahead_moments import PLAYERS, face_after, games  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "outputs"
OPP = {"up": "down", "down": "up", "left": "right", "right": "left"}


def main(tabledir):
    rnd = random.Random(12)
    picked = {}
    for p in PLAYERS:
        armor, one = [], []
        for g in games(tabledir, p):
            h = g["head"]
            for r in g["turns"]:
                if not r.get("me") or len(r["dng"]) != 1:
                    continue
                letter, typ, hp, dist, lined, opts, cant, onway = r["dng"][0]
                e = r["en"].get(letter)
                if lined is not True or cant or onway or not e:
                    continue
                toward = OPP[e[4]]
                mv, cells, tf, fire = r["a"]
                fa = face_after(r["a"], r["me"])
                shoot = bool(fire) and fa == toward and (mv == "stop" or (mv or "").startswith("face_") or mv == toward)
                step = (not shoot) and mv in [o for o in opts if o != "shoot"]
                m = {"map": h["map"], "variation": h["variation"], "turn": r["t"], "kind": "crossing", "target": letter,
                     "tpos": e[2:4], "type": typ, "hp": hp, "dist": dist, "toward": toward, "opts": opts,
                     "chose": "shoot" if shoot else "step" if step else "other", "logged_died": r["died"]}
                (armor if typ == "armor" and hp >= 2 else one).append(m)
        picked[p] = armor + rnd.sample(one, min(100, len(one)))
        print(p, len(armor), "armor moments,", min(100, len(one)), "of", len(one), "1-hp moments")
    (OUT / "duel_moments.json").write_text(json.dumps(picked))


if __name__ == "__main__":
    main(sys.argv[1])
