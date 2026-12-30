"""Lives lost to an enemy that turns: was it already in the player's line, how often players stand in such lines, what
they do there, and whether plans ever weigh the turn (free; reads outputs/death_whatif_* and the turn tables;
exploratory, 11 Nov 2026).

    python3 -I results/2026-11-10-moments/tools/latent_lines.py TABLEDIR          # repo root

A latent line: at the start of the answer LINES OF FIRE names an enemy first in one of the player's lines, and DANGER
names no enemy facing the player (so the enemy faces elsewhere). Response in that answer: fire at it (fire in place
that way), leave (drive across the line), other (stay without firing at it, drive along the line, turn). Lives lost
'turned' (section 13: the killer was on the field at the start and not facing that spot) are split by whether the
killer stood within one tank of the player's row or column at the start. Plan words: calls it safe (facing away, no
threat, can't hit me) / weighs the turn (before it turns, could turn, if it turns ...). Per 1,000 answers.
Writes outputs/latent_lines.txt.
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import death_report as DR  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "outputs"
PLAYERS = ["Opus", "Sol", "Sonnet", "Haiku", "Luna", "GLM", "Jev", "search-fair", "search-plans", "turret", "idle"]
PLANS = {"Opus", "Sol", "Sonnet", "Haiku", "Luna", "GLM"}
DIRS = ("up", "down", "left", "right")
SAFE = re.compile(r"(facing away|faces away|not facing (me|us|my)|isn't facing me|is not facing me|points away|"
                  r"pointing away|no (immediate )?threat|poses no|can't hit me|cannot hit me|not a threat|harmless)", re.I)
TURN = re.compile(r"(before it turns|before (it|he|they) (can )?(turn|face)|could turn|may turn|might turn|if it turns|"
                  r"in case it turns|turns (to|toward|towards) (me|us)|it turns around|it could face)", re.I)


def fire_dir(row):
    mv = row["a"][0] or ""
    if mv == "stop":
        return row["me"][2]
    return mv[5:] if mv.startswith("face_") else None


def main(tabledir):
    L = []
    say = L.append
    say("Enemies that turn (latent_lines.py). Per 1,000 answers.")
    say(f"{'player':13}{'in a latent line':>17}{'fire at it':>11}{'leave':>7}{'other':>7}{'turned, in line':>17}"
        f"{'turned, elsewhere':>19}{'plan: safe':>12}{'plan: could turn':>18}")
    for p in PLAYERS:
        f = OUT / f"death_whatif_{p}.jsonl"
        if not f.exists():
            continue
        rows, per_game = DR.table(tabledir, p)
        answers = sum(per_game.values())
        c = Counter()
        for r in rows.values():
            if not r.get("me") or not r.get("a") or r.get("dng"):
                continue
            lat = [d for d, v in r["lof"].items() if v and v[0] == "enemy" and v[2]]
            if not lat:
                continue
            c["lat"] += 1
            mv, fire = r["a"][0], r["a"][3]
            if fire and fire_dir(r) in lat:
                c["fire"] += 1
            elif mv in DIRS and all(mv not in (d, {"up": "down", "down": "up", "left": "right", "right": "left"}[d])
                                    for d in lat):
                c["leave"] += 1
            else:
                c["other"] += 1
            pl = r.get("plan") or ""
            c["safe"] += bool(SAFE.search(pl))
            c["turn"] += bool(TURN.search(pl))
        for d in map(json.loads, open(f)):
            if not d["check"]:
                continue
            _, why, _ = DR.classify(d, rows.get((d["map"], d["variation"], d["turn"])),
                                    rows.get((d["map"], d["variation"], d["turn"] - 1)))
            if why != "turned":
                continue
            o, me = d["real"]["owner_at_start"], d["real"].get("me0") or d["real"]["me_last"]
            c["in line" if abs(o["x"] - me["x"]) < 16 or abs(o["y"] - me["y"]) < 16 else "elsewhere"] += 1
        n = max(c["lat"], 1)
        plan = (f"{100 * c['safe'] / n:>11.1f}%{100 * c['turn'] / n:>17.1f}%" if p in PLANS else f"{'':>12}{'':>18}")
        say(f"{p:13}{1000 * c['lat'] / answers:>17.0f}{100 * c['fire'] / n:>10.0f}%{100 * c['leave'] / n:>6.0f}%"
            f"{100 * c['other'] / n:>6.0f}%{1000 * c['in line'] / answers:>17.1f}{1000 * c['elsewhere'] / answers:>19.1f}"
            + plan)
    (OUT / "latent_lines.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main(sys.argv[1])
