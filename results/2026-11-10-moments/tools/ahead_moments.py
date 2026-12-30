"""Shooting ahead: moments when an enemy is about to come into a line of fire, and what each player did (free; reads the
turn table built by turn_table.py; exploratory, 11 Nov 2026).

    python3 -I results/2026-11-10-moments/tools/ahead_moments.py TABLEDIR          # repo root

A moment: the player's tank is on the field with its gun ready, no enemy is in any of its four lines of fire (LINES OF
FIRE: nothing to shoot now), and for at least one direction, facing it from where the tank stands, either an enemy is
appearing on that line ahead ('spawn'), or an enemy ahead is driving across that line and is at most 6 cells from it
('crossing'), with nothing in between (ahead = between the tank's front and the first thing the line hits). Positions are
the turn text's (cells; a tank's position is its top-left corner; a bullet path is the tank's centre line, 3 px wide).
The answer 'fires ahead' when it stays or turns in place, fires, and faces such a direction after the answer.
Writes outputs/ahead_moments.txt (rates by player) and outputs/ahead_moments.json (every moment where the player fired
ahead, and up to 250 others per player drawn at random with a fixed seed, for the replays of ahead_whatif.py).
"""
import gzip
import json
import random
import sys
from collections import Counter
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "outputs"
PLAYERS = ["Opus", "Sol", "Sonnet", "Haiku", "Luna", "GLM", "Jev"]
HALF = 1.5 / 8  # half a bullet path, in cells
GAP = 6.0  # an enemy driving across a line counts when it is at most this many cells from it
OTHERS = 250


def games(tabledir, p):
    g = None
    for line in gzip.open(Path(tabledir) / f"turns_{p}.jsonl.gz", "rt"):
        r = json.loads(line)
        if r["type"] == "game":
            if g:
                yield g
            g = {"head": r, "turns": []}
        else:
            g["turns"].append(r)
    if g:
        yield g


def face_after(a, me):
    mv, cells, tf, fire = a
    if mv is None:
        return None
    if tf:
        return tf
    if mv.startswith("face_"):
        return mv[5:]
    if mv in ("up", "down", "left", "right"):
        return mv
    return me[2] if mv == "stop" else None


def ahead(r, d):
    """What could come into line d (facing it from where the tank stands): ('spawn', [row, col], 0), ('crossing',
    letter, gap) or None. The nearest first."""
    me = r["me"]
    line_info = r["lof"].get(d)
    if not line_info or line_info[0] == "enemy":
        return None
    row, col = me[0], me[1]
    free = line_info[1] if line_info[1] is not None else 0.0
    vert = d in ("up", "down")
    line = (col + 1) if vert else (row + 1)

    def is_ahead(er, ec):
        if d == "up":
            return er + 2 <= row + 0.01 and row - (er + 2) <= free + 0.01
        if d == "down":
            return er >= row + 2 - 0.01 and er - (row + 2) <= free + 0.01
        if d == "left":
            return ec + 2 <= col + 0.01 and col - (ec + 2) <= free + 0.01
        return ec >= col + 2 - 0.01 and ec - (col + 2) <= free + 0.01

    for ar, ac in r.get("app", []):
        lo = ac if vert else ar
        if lo - HALF < line < lo + 2 + HALF and is_ahead(ar, ac):
            return ("spawn", [ar, ac], 0.0)
    best = None
    for letter, e in r["en"].items():
        er, ec, face = e[2], e[3], e[4]
        if not is_ahead(er, ec):
            continue
        lo = ec if vert else er
        if vert and face == "left" and lo > line:
            gap = lo - line
        elif vert and face == "right" and lo + 2 < line:
            gap = line - (lo + 2)
        elif not vert and face == "up" and lo > line:
            gap = lo - line
        elif not vert and face == "down" and lo + 2 < line:
            gap = line - (lo + 2)
        else:
            continue
        if gap <= GAP and (best is None or gap < best[2]):
            best = ("crossing", letter, gap)
    return best


def main(tabledir):
    rnd = random.Random(11)
    lines, picked = [], {}
    say = lines.append
    pc = lambda k, n: f"{100 * k / n:.0f}%" if n else "-"
    say("Shooting ahead. A moment: gun ready, no enemy in any line of fire now, and for some direction an enemy appearing on")
    say(f"that line ahead or driving across it within {GAP:g} cells. What the answer did there, and how often it fired ahead")
    say("(stayed or turned in place, fired, facing such a direction). Base games, every answer with the tank on the field.")
    say("")
    say(f"{'player':8}{'answers':>9}{'moments':>9}{'fired ahead':>13}{'other fire':>12}{'no fire':>9}{'drove':>8}"
        f"{'ahead/1000 answers':>20}")
    for p in PLAYERS:
        c = Counter()
        moments = []
        for g in games(tabledir, p):
            h = g["head"]
            for r in g["turns"]:
                me = r.get("me")
                if not me:
                    continue
                c["answers"] += 1
                if me[4] != "ready" or any(v[0] == "enemy" for v in r["lof"].values()):
                    continue
                opts = {d: ahead(r, d) for d in ("up", "down", "left", "right")}
                opts = {d: v for d, v in opts.items() if v}
                if not opts:
                    continue
                mv, cells, tf, fire = r["a"]
                in_place = mv == "stop" or (mv or "").startswith("face_")
                fa = face_after(r["a"], me)
                chose = "ahead" if (fire and in_place and fa in opts) else "other fire" if fire else "no fire"
                c["moments"] += 1
                c[chose] += 1
                c["drove"] += chose == "no fire" and mv in ("up", "down", "left", "right")
                d = fa if chose == "ahead" else min(opts, key=lambda k: opts[k][2])
                kind, target, gap = opts[d]
                moments.append({"map": h["map"], "variation": h["variation"], "turn": r["t"], "dir": d, "kind": kind,
                                "target": target, "gap": round(gap, 2), "chose": chose, "dirs": sorted(opts),
                                "tpos": target if kind == "spawn" else r["en"][target][2:4],
                                "me": me[:3], "logged_died": r["died"]})
        ahead_m = [m for m in moments if m["chose"] == "ahead"]
        rest = [m for m in moments if m["chose"] != "ahead"]
        picked[p] = ahead_m + rnd.sample(rest, min(OTHERS, len(rest)))
        n = c["moments"]
        say(f"{p:8}{c['answers']:>9}{n:>9}{pc(c['ahead'], n):>13}{pc(c['other fire'], n):>12}{pc(c['no fire'], n):>9}"
            f"{pc(c['drove'], n):>8}{1000 * c['ahead'] / c['answers']:>20.1f}")
    (OUT / "ahead_moments.txt").write_text("\n".join(lines) + "\n")
    (OUT / "ahead_moments.json").write_text(json.dumps(picked))
    print("\n".join(lines))
    print({p: len(v) for p, v in picked.items()})


if __name__ == "__main__":
    main(sys.argv[1])
