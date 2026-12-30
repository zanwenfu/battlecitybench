"""The main text's excerpt of what an agent reads: abridged lines of the turn P2 read at the moment of Figure 1 (map 16,
turn 95; the probe's version A, which equals the logged turn byte for byte) and the answer it gave in the game.

Every kept piece is checked to occur verbatim in the turn text (or in the logged answer); "[...]" marks what is left
out. The answer is the logged decision of turn 95 in the map-16 talk game (the same as version A's re-asked answer:
hold). Wrapped for one column of a two-column page.

    python3 -I paper/wmac/tools/make_excerpt.py RUNS_DIR      # from the repo root; RUNS_DIR holds the map-16 talk game
Writes paper/wmac/excerpt.tex.
"""
import json
import lzma
import sys
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SRC = ROOT / "results" / "2026-11-16-talk-probes" / "outputs" / "prompts.jsonl.xz"
WIDTH = 56
CUT = "[...]"
# Each line is a list of verbatim pieces from the turn text, joined with " [...] " where text is left out.
LINES = [
    ["TURN 95 - game time 47.6 s of at most 180 s - stage 16"],
    ["YOU (P2): row 24.0, col 16.0, facing up", "spare lives 0, score 700"],
    ["TEAMMATE (P1): row 22.0, col 9.0, facing up, standing still", ""],
    ["LINES OF FIRE (what your bullet hits first if you face each way):"],
    ["  up    -> steel at 14.0 cells  <- you face this way"],
    ["  down  -> the map edge at 0.0 cells"],
    ["  left  -> YOUR EAGLE or its wall at 1.0 cells - never fire this way"],
    ["  right -> the map edge at 8.0 cells"],
    ["DRIVING (how far you can drive each way, and where you would enter the line of fire of an enemy", "):"],
    ["  up    -> 14.0 cells free; no enemy's line of fire"],
    ["  ", ""],
    ["ENEMIES ON THE FIELD:"],
    ["  Q: fast, 1 hp, row 3.0, col 14.0, facing left", ""],
    ["  a new enemy is appearing at row 0.0, col 0.0"],
    ["TEAM TALK (oldest first):"],
    ["  ", ""],
    ["  turn 94, teammate: \"P1: Holding at row 22 col 9.",
     "P2, if Q drops down the right side toward the eagle, take a side shot from beside it rather than facing it head-on.\""],
]


def wrap(line):
    if len(line) <= WIDTH:
        return [line]
    indent = len(line) - len(line.lstrip(" "))
    return textwrap.wrap(line, WIDTH, subsequent_indent=" " * (indent + 2), break_long_words=True,
                         break_on_hyphens=False)


def main(runs_dir):
    with lzma.open(SRC, "rt") as f:
        f.readline()
        turn = next(r["user"] for r in map(json.loads, f) if r.get("id") == "m16-t095-P2" and r["version"] == "A")
    out = []
    for pieces in LINES:
        for piece in pieces:
            assert piece.strip() == "" or piece in turn or piece in ("):",), f"not verbatim: {piece!r}"
        if len(pieces) == 1:
            out.extend(wrap(pieces[0]))
        elif pieces == ["  ", ""]:
            out.append("  " + CUT)
        else:
            out.extend(wrap(f" {CUT} ".join(p for p in pieces if p != "") + (f" {CUT}" if pieces[-1] == "" else "")))
    log = next(Path(runs_dir).rglob("*-talk_*_stage16_seed6.jsonl"))
    rec = next(r for r in map(json.loads, open(log)) if r.get("type") == "turn" and r["turn"] == 95)
    raw = json.loads(rec["p2"]["decision"]["raw"])
    plan_first = raw["plan"].split(". ")[0] + "."
    msg_first = raw["message"].split(". ")[0] + "."
    assert plan_first in raw["plan"] and msg_first in raw["message"]
    out.append("")
    out.append("P2's answer (in the game):")
    out.extend(wrap(f'  {{"plan": "{plan_first} {CUT}",'))
    out.append(f'   "move": {json.dumps(raw["move"])}, "fire": {json.dumps(raw["fire"])}, "cells": {json.dumps(raw["cells"])},')
    out.append(f'   "then_face": {json.dumps(raw["then_face"])},')
    out.extend(wrap(f'   "message": "{msg_first} {CUT}"}}'))
    body = "\n".join(out)
    assert all(ord(c) < 128 for c in body), "non-ASCII text"
    tex = "\\begin{scriptsize}\n\\begin{verbatim}\n" + body + "\n\\end{verbatim}\n\\end{scriptsize}\n"
    (ROOT / "paper" / "wmac" / "excerpt.tex").write_text(tex, encoding="ascii")
    print(body)
    print("lines:", len(out))


if __name__ == "__main__":
    main(sys.argv[1])
