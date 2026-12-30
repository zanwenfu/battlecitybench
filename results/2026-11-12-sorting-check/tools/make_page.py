"""The 30-kill check as an easy page (13 Nov 2026): the same 30 kills, the same hidden key and the same scoring as
make_sample.py, one kill at a time, with the two hint sections that decide the answer shown first.

    python3 -I results/2026-11-12-sorting-check/tools/make_page.py TABLEDIR        # repo root; writes sample/check.html

It draws the sample with make_sample.py's own rule and stops if the draw differs from sample/key.json in any field.
"""
import html
import json
import random
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import make_sample as MS  # noqa: E402

KR, ROOT, OUT = MS.KR, MS.ROOT, MS.OUT
e = html.escape


def draw(tabledir):
    pool = {k: [] for k in MS.WANT}
    for player in MS.LABELS:
        rows, _ = KR.table(tabledir, player)
        for k in map(json.loads, open(MS.MOMENTS / "outputs" / f"kill_frames_{player}.jsonl")):
            row = rows.get((k["map"], k["variation"], k.get("fired_turn")))
            kind, letter = KR.classify(k, row)
            if kind in pool and row is not None:
                pool[kind].append((player, k, letter or KR.letter_at(row, k.get("target_at_start"))))
    rng = random.Random(1)
    picked = []
    for kind, n in MS.WANT.items():
        for item in rng.sample(sorted(pool[kind], key=lambda x: (x[0], x[1]["map"], x[1]["variation"], x[1]["turn"], x[1]["i"])), n):
            picked.append((kind, *item))
    rng.shuffle(picked)
    return picked


def lines_of(p, head):
    b = MS.block(p, head)
    return b.split("\n")[1:] if b else []


def mark(text, letter):
    t = e(text)
    if letter:
        t = re.sub(rf"\b([Ee]nemy {letter})\b", r"<mark>\1</mark>", t)
        t = re.sub(rf"^(\s*){letter}:", rf"\1<mark>{letter}:</mark>", t)
    return t


def lofhit(p, d):
    """What LINES OF FIRE said a bullet fired this way would hit first, and how far (cells from the tank's front)."""
    for line in lines_of(p, "LINES OF FIRE ("):
        if m := re.match(rf"\s+{d}\s+-> (.+?) at ([0-9.]+) cells", line):
            return {"what": m.group(1), "cells": float(m.group(2))}
    return None


def spot(p, letter):
    """The firing spot WHERE TO SHOOT FROM listed for this enemy, if any."""
    if not letter:
        return None
    for line in lines_of(p, "WHERE TO SHOOT FROM ("):
        if m := re.match(rf"\s+Enemy {letter} \(.*?\): drive (up|down|left|right) ([0-9.]+) cells to (row|col) ([0-9.]+), then face (up|down|left|right)", line):
            return {"drive": m.group(1), "cells": float(m.group(2)), "axis": m.group(3), "to": float(m.group(4)), "face": m.group(5)}
    return None


def answer_words(d):
    mv, cells, tf, fire = d.get("move") or "stop", d.get("cells"), d.get("then_face"), d.get("fire")
    if mv == "stop":
        s = "stay where it was"
    elif mv.startswith("face_"):
        s = f"turn in place to face {mv[5:]}"
    else:
        s = f"drive {mv} {cells:g} cells" if cells is not None else f"drive {mv}"
        if tf:
            s += f", then face {tf}"
    return s + (", and fire" if fire else ", without firing")


def main(tabledir):
    key = json.loads((OUT / "key.json").read_text())
    picked = draw(tabledir)
    for n, (kind, player, k, letter) in enumerate(picked, 1):
        want = key[str(n)]
        got = {"label": kind, "player": player, "map": k["map"], "variation": k["variation"], "turn": k["fired_turn"],
               "kill_index": k["i"], "letter": letter}
        assert got == want, (n, got, want)
    FR = json.loads((OUT / "frames.json").read_text())
    logs, cards = {}, []
    for n, (kind, player, k, letter) in enumerate(picked, 1):
        man = json.loads(next((ROOT / "results").glob(f"*/sweeps/{MS.LABELS[player]}.json")).read_text())
        g = next(x for x in man["games"] if int(x["stage"]) == k["map"] and int(x["seed"]) == k["variation"])
        if g["log"] not in logs:
            logs[g["log"]] = [json.loads(l) for l in open(ROOT / "runs" / g["log"])]
        t = next(r for r in logs[g["log"]] if r["type"] == "turn" and r["turn"] == k["fired_turn"])
        p, d = t["prompt"], t["decision"]
        start = k.get("target_at_start")
        who = f"enemy {letter}" if letter else "an enemy"
        if start:
            where = (f"When the answer began, {who} was on the field at row {start['y'] / 8:.1f}, col {start['x'] / 8:.1f}, "
                     f"facing {start['direction']}.")
        else:
            where = "When the answer began, that enemy was not on the field yet: it appeared after the model asked to fire."
        you = next((l for l in p.split("\n") if l.startswith("YOU (")), "")
        cards.append({
            "n": n, "title": f"{player} · map {k['map']} · game {k['variation']} · turn {k['fired_turn']}",
            "answer": answer_words(d), "dir": k["dir"], "level": k["level"], "who": who, "where": where,
            "secs": f"{k['frames_to_kill'] / 60:.2f}", "plan": d.get("plan") or "",
            "you": mark(you, letter),
            "lof": "\n".join(mark(l, letter) for l in lines_of(p, "LINES OF FIRE (")) or "(none listed)",
            "spots": "\n".join(mark(l, letter) for l in lines_of(p, "WHERE TO SHOOT FROM (")) or "(no firing spots were listed)",
            "enemies": "\n".join(mark(l, letter) for l in lines_of(p, "ENEMIES ON THE FIELD:")) or "(none on the field)",
            "full": e(p), "run": g["log"], "fr": FR[str(n)], "letter": letter,
            "lofhit": lofhit(p, k["dir"]), "spot": spot(p, letter)})
    data = json.dumps(cards)
    page = PAGE.replace("__N__", str(len(cards))).replace("__DATA__", data.replace("</", "<\\/"))
    (OUT / "check.html").write_text(page)
    print(len(cards), "cards; the draw matches key.json in every field;", (OUT / "check.html").stat().st_size, "bytes")


PAGE = (Path(__file__).resolve().parent / "check_page.html").read_text()


if __name__ == "__main__":
    main(sys.argv[1])
