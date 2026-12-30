"""Why the turret loses lives slowly: the side each killing shot came from, time at the start spot, and how games
ended (free; reads outputs/death_whatif_* and the turn tables; exploratory, 11 Nov 2026). Tests the user's
explanation: the turret sits in the bottom corner beside the base, so no shot can come from below or from the right,
and its constant fire covers the front.

    python3 -I results/2026-11-10-moments/tools/standin_sides.py TABLEDIR          # repo root

Side = the killing bullet's direction of travel (moving right = came from the left); for a point-blank loss with no
bullet, the killer's position at the start of the answer. Start spot = the player tank's spawn cell (row 24, column 8
in 8 px cells). Per 1,000 answers as in sections 13 and 19. Writes outputs/standin_sides.txt.
"""
import gzip
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kill_report as KR  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "outputs"
PLAYERS = ["Opus", "Sol", "Sonnet", "Haiku", "Luna", "GLM", "Jev", "hint-careful", "hint-literal", "hint-home",
           "turret", "idle"]
SIDES = ["from above", "from the left", "from the right", "from below", "unknown"]
FROM = {"down": "from above", "right": "from the left", "left": "from the right", "up": "from below"}


def side(d):
    r = d["real"]
    b = r.get("bullet")
    if b and b.get("direction") in FROM:
        return FROM[b["direction"]]
    o, me = r.get("owner_at_start"), r.get("me0") or r.get("me_last")
    if o and me:
        dx, dy = o["x"] - me["x"], o["y"] - me["y"]
        if abs(dx) > abs(dy):
            return "from the left" if dx < 0 else "from the right"
        return "from above" if dy < 0 else "from below"
    return "unknown"


def main(tabledir):
    L = []
    say = L.append
    say("Lives lost per 1,000 answers by the side the killing shot came from (standin_sides.py).")
    say(f"{'player':13}{'answers':>8}{'lives':>7}" + "".join(f"{s:>16}" for s in SIDES)
        + f"{'at start spot':>15}{'near it':>9}{'won':>5}{'base lost':>11}{'out of lives':>14}")
    for p in PLAYERS:
        f = OUT / f"death_whatif_{p}.jsonl"
        if not f.exists():
            continue
        _, per_game = KR.table(tabledir, p)
        answers = sum(per_game.values())
        deaths = [d for d in map(json.loads, open(f)) if d["check"]]
        c = Counter(side(d) for d in deaths)
        n = at = near = 0
        ends = Counter()
        for line in gzip.open(Path(tabledir) / f"turns_{p}.jsonl.gz", "rt"):
            r = json.loads(line)
            if r.get("type") == "game":
                ends[r.get("result")] += 1
            elif r.get("type") == "turn" and r.get("me"):
                row, col = r["me"][0], r["me"][1]
                n += 1
                at += row == 24 and col == 8
                near += row >= 22 and 6 <= col <= 10
        say(f"{p:13}{answers:>8}{1000 * len(deaths) / answers:>7.1f}"
            + "".join(f"{1000 * c[s] / answers:>16.1f}" for s in SIDES)
            + f"{100 * at / n:>14.1f}%{100 * near / n:>8.1f}%{ends['won']:>5}{ends['eagle']:>11}{ends['dead']:>14}")
    say("")
    say("Near it = within about one tank (rows 22-24, columns 6-10). Games: 105 a player (35 maps x 3 variations).")
    (OUT / "standin_sides.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main(sys.argv[1])
