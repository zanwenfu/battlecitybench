"""When the offered shooting spot is not exactly in the enemy's lane, does the player drive the offered distance or line
up exactly? (free; reads the archived base-game logs; exploratory, 11 Nov 2026)

    python3 -I results/2026-11-10-moments/tools/spot_override.py      # repo root; writes outputs/spot_override.txt

Every answer in the 105 base games a player (alive, with turn text). For each WHERE TO SHOOT FROM line, whose drive is
"drive WAY D cells to row/col X, then face F", the answer goes for that spot when it drives WAY and then faces F. The spot
is 'exact' when its end is within 3 px of the enemy's row or col (bullet paths meet; the rules text: shooting first wins
only when exactly lined up), else 'beside'. For an answer that goes for a 'beside' spot, its own distance is: 'offered'
(within 0.05 cells of D), 'exact' (ends within 3 px of the enemy's lane), or 'other'. Split by whether the line says the
enemy faces that spot (head-on: alignment decides the exchange) or not (its bullet can't come back at once).
Positions come from the turn text (YOU and ENEMIES ON THE FIELD; cells of 8 px).
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parents[1] / "outputs"
LABELS = {"Opus": "opus-v1.2", "Sol": "sol-v1.2-105", "Sonnet": "sonnet-v1.2-125", "Haiku": "haiku-v1.2-125",
          "Luna": "luna-v1.2-125", "GLM": "glm5-v1.2", "Jev": "jev-v1.2"}
SPOT = re.compile(r"^\s+Enemy ([A-Z]\w*) \(.*?drive (up|down|left|right) ([0-9.]+) cells to (row|col) ([0-9.]+), then face (up|down|left|right)")
lines = []
say = lambda s="": lines.append(s)
pc = lambda k, n: f"{100 * k / n:.0f}%" if n else "-"


def enemies(text):
    if "ENEMIES ON THE FIELD:" not in text:
        return {}
    block = text.split("ENEMIES ON THE FIELD:", 1)[1].split("\n\n", 1)[0]
    return {m[1]: (float(m[2]), float(m[3])) for m in re.finditer(r"^\s+([A-Z]\w*): \w+, \d+ hp, row ([\d.]+), col ([\d.]+)", block, re.M)}


say("Going for an offered shooting spot that ends beside the enemy's lane: the distance driven (answers that drive the")
say("spot's way, then face its way). 'faced' = the text says the enemy faces that spot; 'free' = it does not.")
say("Player   spots offered beside the lane, answers that went for one, and their distance: offered / exact / other")
for p, lab in LABELS.items():
    man = json.loads(next((ROOT / "results").glob(f"*/sweeps/{lab}.json")).read_text())
    c = Counter()
    for g in man["games"]:
        stage, seed = int(g["stage"]), int(g["seed"])
        if not (1 <= stage <= 35 and 6 <= seed <= 8):
            continue
        for line in open(ROOT / "runs" / g["log"]):
            t = json.loads(line)
            if t.get("type") != "turn" or not t.get("prompt") or "WHERE TO SHOOT FROM" not in t["prompt"]:
                continue
            text, d = t["prompt"], t.get("decision") or {}
            you = re.search(r"^YOU \(P1\): row ([\d.]+), col ([\d.]+)", text, re.M)
            if not you:
                continue
            me = {"row": float(you[1]), "col": float(you[2])}
            ens = enemies(text)
            block = text.split("WHERE TO SHOOT FROM", 1)[1].split("\n\n", 1)[0]
            for l in block.splitlines():
                m = SPOT.match(l)
                if not m or m[1] not in ens:
                    continue
                kind = "faced" if "It faces that spot" in l else "free" if ", not that spot" in l else None
                if kind is None:
                    continue
                way, dist, axis, face = m[2], float(m[3]), m[4], m[6]
                er, ec = ens[m[1]]
                target = ec if axis == "col" else er
                sgn = 1 if way in ("down", "right") else -1
                start = me[axis]
                spot_end = start + sgn * dist
                if abs(spot_end - target) * 8 < 3:
                    continue  # the offered spot is already exact
                c[kind + "_n"] += 1
                if d.get("move") == way and d.get("then_face") == face and d.get("cells") is not None:
                    cells = float(d["cells"])
                    end = start + sgn * cells
                    how = "offered" if abs(cells - dist) <= 0.051 else "exact" if abs(end - target) * 8 < 3 else "other"
                    c[kind + "_go"] += 1
                    c[kind + "_how_" + how] += 1
    out = []
    for kind in ("faced", "free"):
        n, g = c[kind + "_n"], c[kind + "_go"]
        out.append(f"{n:5}, gone for {g:4} ({pc(g, n)}): " + " / ".join(pc(c[kind + "_how_" + h], g) for h in ("offered", "exact", "other")))
    say(f"{p:7}  faced " + out[0] + "    free " + out[1])
(OUT / "spot_override.txt").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
