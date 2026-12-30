"""Own eagle: how often each player fires, without driving, in a direction whose LINES OF FIRE line says the bullet would
reach its own eagle or its wall ("never fire this way"), and how many eagles were lost to the player's own bullet
(free; no model; reads the archived base-game logs; exploratory, 10 Nov 2026). The rules quiz found that Haiku and GLM,
in most tries, did not know that a player's own bullet can destroy its eagle; the rules text states it.

    nice -n 10 python3 -I results/2026-11-10-moments/tools/own_eagle.py      # from the repo root
"""
import json
import re
import sys
import tarfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
R = ROOT / "results"
OUT = Path(__file__).resolve().parents[1] / "outputs"
sys.path.insert(0, str(R / "2026-11-08-limited-bullets/tools"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from read_paid import TABLE1, records  # noqa: E402

SHORT = {"claude-opus-5-5": "Opus", "global.openai.gpt-6.1-sol": "Sol", "claude-sonnet-5-5": "Sonnet", "claude-haiku-5-5": "Haiku",
         "global.openai.gpt-6-luna": "Luna", "zai.glm-5": "GLM", "jev-1.14.0": "Jev"}
ORDER = ["Opus", "Sol", "Sonnet", "Haiku", "Luna", "GLM", "Jev"]


def section(text, name):
    out, inside = [], False
    for line in text.split("\n"):
        if line.startswith(name):
            inside = True
            continue
        if inside:
            if not line.strip():
                break
            out.append(line)
    return out


wanted = {}
for model, label in TABLE1.items():
    for g in json.loads(next(R.glob(f"*/sweeps/{label}.json")).read_text())["games"]:
        if int(g["seed"]) in (6, 7, 8):
            wanted[g["log"]] = (SHORT[model], int(g["stage"]), int(g["seed"]))
games = {}
for archive in sorted(R.glob("*/logs/*.tar.xz")):
    with tarfile.open(archive) as tar:
        for member in tar:
            if member.name in wanted and wanted[member.name] not in games:
                games[wanted[member.name]] = records(tar.extractfile(member).read().decode())
assert len(games) == 735, len(games)

st = {p: Counter() for p in ORDER}
outcomes = Counter()
for (player, stage, seed), rows in sorted(games.items()):
    turns = [r for r in rows if r.get("type") == "turn"]
    s = st[player]
    if rows[-1].get("result") == "eagle":
        s["eagles_lost"] += 1
        last = turns[-1]
        o = (last.get("outcome") or "")
        if re.search(r"your (?:own )?bullet.*eagle|eagle.*your (?:own )?bullet", o, re.I):
            s["own_goal"] += 1
        outcomes[(player, o[-160:])] += 1
    for t in turns:
        text, act, dec = t.get("prompt") or "", t.get("action") or {}, t.get("decision") or {}
        if not text or not act.get("fire"):
            continue
        move = act.get("move")
        you = re.search(r"YOU \(P1\): row [0-9.]+, col [0-9.]+, facing (up|down|left|right)", text)
        if move in ("up", "down", "left", "right"):
            continue  # a drive changes where the tank fires from; counted only for answers fired in place
        face = dec.get("then_face") or (move[5:] if (move or "").startswith("face_") else (you.group(1) if you else None))
        lof = {m.group(1): m.group(2) for l in section(text, "LINES OF FIRE") if (m := re.match(r"\s+(up|down|left|right)\s+-> (.*)$", l))}
        s["fire_in_place"] += 1
        if face and "never fire this way" in lof.get(face, ""):
            s["fire_at_own_eagle"] += 1
lines = ["Own eagle (105 base games a player): answers that fire in place in a direction LINES OF FIRE marks 'never fire this",
         "way' (its bullet would reach the player's own eagle or its wall), and eagles lost whose last outcome names the player's own bullet", ""]
for p in ORDER:
    s = st[p]
    lines.append(f"  {p:7} fire in place {s['fire_in_place']:5}; toward own eagle {s['fire_at_own_eagle']:4} ({s['fire_at_own_eagle'] / max(1, s['fire_in_place']):.2%});"
                 f" eagles lost {s['eagles_lost']:3}, by own bullet (outcome text) {s['own_goal']}")
lines += ["", "Last outcome text of each lost eagle (player, end of text: count):"]
for (p, o), n in sorted(outcomes.items()):
    lines.append(f"  {p:7} {n:2}  ...{o}")
OUT.mkdir(exist_ok=True)
(OUT / "own_eagle.txt").write_text("\n".join(lines) + "\n")
print("\n".join(lines[:12]))
