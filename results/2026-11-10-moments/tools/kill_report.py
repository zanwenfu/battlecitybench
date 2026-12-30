"""Where kills come from: every enemy destroyed (kill_frames.py) set against what the turn text showed when the killing
shot's answer began (free; reads outputs/kill_frames_*.jsonl and the turn tables; exploratory, 11 Nov 2026).

    python3 -I results/2026-11-10-moments/tools/kill_report.py TABLEDIR          # repo root; TABLEDIR holds turns_*.jsonl.gz

The killing bullet's answer, first match wins:
  shown         the enemy was in the bullet's path when it was fired, and LINES OF FIRE had named it as the first hit
                that way at the start of the answer: the text showed the shot;
  offered       the enemy was in the path when fired, and the answer drove to the spot WHERE TO SHOOT FROM listed for it
                (same way, within half a cell, then faced the way it fired): the text offered the shot;
  own line      the enemy was in the path when fired, but the text had neither shown nor offered that shot (the model
                lined up on its own: another distance, another spot, or the enemy moved into a line the text didn't name);
  led           the enemy was on the field but not in the path when the bullet was fired, and drove into it: the shot was
                aimed where it would be;
  at a spawn    the enemy was not on the field when the bullet was fired (it appeared into the bullet's path);
  no shot       no bullet of the player's near it (a grenade), or the bullet was fired more than three answers earlier.
Groups: from the text = shown + offered; beyond the text = own line + led + at a spawn.
Writes outputs/kill_report.txt.
"""
import gzip
import json
import random
import re
import sys
from collections import Counter
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "outputs"
PLAYERS = ["Opus", "Sol", "Sonnet", "Haiku", "Luna", "GLM", "Jev", "search-fair", "search-plans", "search-rules", "search-ahead"]
DIRS = ("up", "down", "left", "right")
KINDS = ["shown", "offered", "own line", "led", "at a spawn", "no shot"]
PLANS = {"Opus", "Sol", "Sonnet", "Haiku", "Luna", "GLM"}  # players that write plans
SPAWN = re.compile(r"\b(spawn|spawns|spawning|appearing|appears|new enemy|new tank)\b", re.I)
GROUPS = (("from the text", ["shown", "offered"]), ("beyond the text", ["own line", "led", "at a spawn"]))


def table(tabledir, p):
    rows, per_game, head = {}, {}, None
    for line in gzip.open(Path(tabledir) / f"turns_{p}.jsonl.gz", "rt"):
        r = json.loads(line)
        if r["type"] == "game":
            head = r
            per_game[(r["map"], r["variation"])] = 0
            continue
        rows[(head["map"], head["variation"], r["t"])] = r
        if r.get("me"):
            per_game[(head["map"], head["variation"])] += 1
    return rows, per_game


def letter_at(row, pos):
    if not row or not pos:
        return None
    r, c = pos["y"] / 8, pos["x"] / 8
    best = min(row["en"].items(), key=lambda kv: abs(kv[1][2] - r) + abs(kv[1][3] - c), default=None)
    if best and abs(best[1][2] - r) + abs(best[1][3] - c) <= 0.3:
        return best[0]
    return None


def classify(k, row):
    if k["bullet"] is None or k.get("fired") != "found":
        return "no shot", None
    if not k["on_field_at_fire"]:
        return "at a spawn", None
    if not k["in_path_at_fire"]:
        return "led", None
    letter = letter_at(row, k.get("target_at_start"))
    if row and letter:
        lof = row["lof"].get(k["dir"])
        if lof and lof[0] == "enemy" and lof[2] == letter:
            return "shown", letter
        mv, cells, tf, fire = row["a"]
        for s in row.get("spots", []):
            if s[0] != letter or s[6] != k["dir"]:
                continue
            if s[2] is None and (mv == "stop" or (mv or "").startswith("face_")):
                return "offered", letter
            if s[2] == mv and cells is not None and s[3] is not None and abs(cells - s[3]) <= 0.5:
                return "offered", letter
    return "own line", letter


def rate(units, keys):
    return 1000 * sum(u[k] for u in units for k in keys) / sum(u["answers"] for u in units)


def main(tabledir):
    L = []
    say = L.append
    say("Where kills come from: every enemy destroyed, traced to the killing shot (kill_frames.py), set against the turn")
    say("text at the start of that shot's answer (kill_report.py). Rates per 1,000 answers; intervals 95%, games resampled.")
    say("")
    per = {}
    for p in PLAYERS:
        f = OUT / f"kill_frames_{p}.jsonl"
        if not f.exists():
            continue
        rows, per_game = table(tabledir, p)
        units = {k: Counter(answers=n) for k, n in per_game.items()}
        c = Counter()
        for k in map(json.loads, open(f)):
            kind, letter = classify(k, rows.get((k["map"], k["variation"], k.get("fired_turn"))))
            u = units[(k["map"], k["variation"])]
            u[kind] += 1
            c[kind] += 1
            c["kills"] += 1
            c["no letter"] += kind == "own line" and letter is None
            c["armor"] += k.get("level") == "armor"
        per[p] = (c, list(units.values()))
    say(f"{'player':13}{'kills':>6}{'per 1000':>9}" + "".join(f"{k:>12}" for k in KINDS) + f"{'own line, letter not found':>28}")
    for p, (c, units) in per.items():
        n = sum(u["answers"] for u in units)
        say(f"{p:13}{c['kills']:>6}{1000 * c['kills'] / n:>9.1f}" + "".join(f"{1000 * c[k] / n:>12.2f}" for k in KINDS)
            + f"{c['no letter']:>28}")
    say("")
    say("Shares of each player's kills:")
    for p, (c, units) in per.items():
        say(f"  {p:13}" + "  ".join(f"{k} {100 * c[k] / c['kills']:.0f}%" for k in KINDS))
    say("")
    say("Grouped, per 1,000 answers, and the gap to Opus (each player's games resampled):")
    bu = per["Opus"][1] if "Opus" in per else None
    for p, (c, units) in per.items():
        parts = []
        for name, keys in GROUPS:
            s = f"{name} {rate(units, keys):5.2f}"
            if bu and p != "Opus":
                rnd = random.Random(11)
                d = sorted(rate([units[rnd.randrange(len(units))] for _ in units], keys)
                           - rate([bu[rnd.randrange(len(bu))] for _ in bu], keys) for _ in range(2000))
                s += f" (gap {rate(units, keys) - rate(bu, keys):+5.2f}, {d[50]:+4.1f} to {d[1949]:+4.1f})"
            parts.append(s)
        say(f"  {p:13}" + "   ".join(parts))
    say("")
    say("Were the kills beyond the text meant? The plan of the shot's answer names the enemy killed (for 'at a spawn': talks")
    say("about an appearing enemy); for 'led', what the fired line held at the start of the answer:")
    for p in PLAYERS:
        if p not in PLANS or p not in per:
            continue
        rows, _ = table(tabledir, p)
        c = Counter()
        for k in map(json.loads, open(OUT / f"kill_frames_{p}.jsonl")):
            row = rows.get((k["map"], k["variation"], k.get("fired_turn")))
            kind, letter = classify(k, row)
            if kind not in ("own line", "led", "at a spawn") or not row:
                continue
            plan = row.get("plan") or ""
            letter = letter or letter_at(row, k.get("target_at_start"))
            c[kind] += 1
            c[kind + " meant"] += (bool(SPAWN.search(plan)) if kind == "at a spawn"
                                   else bool(letter and re.search(rf"\b{letter}\b", plan)))
            if kind == "led":
                lof = row["lof"].get(k["dir"])
                c["led other enemy"] += bool(lof and lof[0] == "enemy")
        say(f"  {p:8}" + "   ".join(f"{k} {100 * c[k + ' meant'] / c[k]:.0f}% of {c[k]}" if c[k] else f"{k} -"
                                    for k in ("own line", "led", "at a spawn"))
            + f"   (led, the line held another enemy: {100 * c['led other enemy'] / max(1, c['led']):.0f}%)")
    (OUT / "kill_report.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main(sys.argv[1])
