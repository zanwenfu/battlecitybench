"""Where lives go: every lost life (death_whatif.py) set against what the turn text showed (free; reads
outputs/death_whatif_*.jsonl and the turn tables; exploratory, 11 Nov 2026).

    python3 -I results/2026-11-10-moments/tools/death_report.py TABLEDIR          # repo root; TABLEDIR holds turns_*.jsonl.gz

How the life was lost, by the replays:
  moved in      standing still in the fatal answer would have kept the tank alive through it: the answer's own drive or
                turn took it into the shot;
  put there     standing still in the fatal answer loses it too, but standing still in the answer before as well would
                not: the previous answer put it there;
  stood         standing still for the whole last second loses it too.
What the text had shown, first match wins:
  drove into a named line   the drive that took the tank there (the fatal answer's for 'moved in', the previous one's for
                            'put there') entered a line DRIVING named;
  named as facing you       DANGER named the killing enemy at the start of the fatal answer or the one before, or RIGHT
                            NOW said a bullet hits you;
  foreseeable, not named    the killing bullet was already flying when the fatal answer began (it was in BULLETS), or its
                            tank already faced, then, the place where the tank was destroyed;
  turned / appeared         its tank was elsewhere-facing at the start of the fatal answer and turned during it, or was
                            not yet on the field; 'killer not found' when no bullet could be tied to the loss.
Groups: warned = the first two; foreseeable = the third; not foreseeable from the text = the rest.
'Attack' = a drive into a named line whose plan names the enemy DRIVING named (the head-on attacks of section 2).
Writes outputs/death_report.txt.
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
PLANS = {"Opus", "Sol", "Sonnet", "Haiku", "Luna", "GLM"}  # players that write plans (Jev's are empty; search players have none)
DIRS = ("up", "down", "left", "right")
WHY = ["drove into a named line", "named as facing you", "foreseeable, not named", "turned", "appeared", "killer not found"]
GROUPS = (("warned", WHY[:2]), ("foreseeable", WHY[2:3]), ("not foreseeable", WHY[3:]))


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


def drive_named(row):
    """The enemy whose line, as DRIVING named it, this answer's drive enters; None if none."""
    if not row:
        return None
    mv, cells = row["a"][0], row["a"][1]
    if mv not in DIRS or not cells:
        return None
    d = row["drv"].get(mv)
    return (d[2] or "?") if d and d[1] is not None and d[1] < cells else None


def lined(owner, me):
    d = owner["direction"]
    if d in ("up", "down"):
        if not (me["x"] - 1.5 < owner["x"] + 8 < me["x"] + 16 + 1.5):
            return False
        return me["y"] < owner["y"] if d == "up" else me["y"] > owner["y"]
    if not (me["y"] - 1.5 < owner["y"] + 8 < me["y"] + 16 + 1.5):
        return False
    return me["x"] < owner["x"] if d == "left" else me["x"] > owner["x"]


def classify(d, row, prev):
    real, stay, sp = d["real"], d["stay"], d.get("stay_prev")
    if not stay["died_now"]:
        kind, drove = "moved in", row
    elif sp and sp["on_field"] and not sp["died"]:
        kind, drove = "put there", prev
    else:
        kind, drove = "stood", None
    letter = letter_at(row, real.get("owner_at_start"))
    named = letter is not None and any(x[0] == letter for r in (row, prev) if r for x in r.get("dng", []))
    rn_bullet = bool(row) and any("hits you in" in x and "stay put" in x for x in row.get("rn", []))
    target = drive_named(drove)
    attack = False
    if target:
        why = "drove into a named line"
        attack = target != "?" and re.search(rf"\b{target}\b", drove.get("plan") or "") is not None
    elif named or rn_bullet:
        why = "named as facing you"
    elif real.get("in_flight") or (real.get("owner_at_start") and real.get("me_last")
                                   and lined(real["owner_at_start"], real["me_last"])):
        why = "foreseeable, not named"
    elif real.get("owner") is None:
        why = "killer not found"
    elif not real.get("owner_at_start"):
        why = "appeared"
    else:
        why = "turned"
    return kind, why, attack


def responses(ds, rows):
    """For lives lost after DANGER named the killer: what the answer did when DANGER first named it."""
    r = Counter()
    for d in ds:
        if not d["check"]:
            continue
        row = rows.get((d["map"], d["variation"], d["turn"]))
        prev = rows.get((d["map"], d["variation"], d["turn"] - 1))
        if classify(d, row, prev)[1] != "named as facing you":
            continue
        letter = letter_at(row, d["real"].get("owner_at_start"))
        first = next((x for x in (prev, row) if x and letter and any(e[0] == letter for e in x.get("dng", []))), None)
        if first is None:
            continue
        e = next(e for e in first["dng"] if e[0] == letter)
        mv, fire = first["a"][0], first["a"][3]
        took = ("stepped out a listed way" if mv in (e[5] or []) else "fired" if fire else
                "drove another way" if mv in DIRS else "stayed, no fire")
        r[took] += 1
        r["n"] += 1
        r["lined"] += e[4] is True
        r["onway"] += bool(e[7])
    return r


def rate(units, keys):
    return 1000 * sum(u[k] for u in units for k in keys) / sum(u["answers"] for u in units)


def ci(units, keys, b=2000, seed=7):
    rnd = random.Random(seed)
    vals = sorted(rate([units[rnd.randrange(len(units))] for _ in units], keys) for _ in range(b))
    return vals[int(0.025 * b)], vals[int(0.975 * b) - 1]


def main(tabledir):
    L = []
    say = L.append
    say("Where lives go: every lost life replayed (death_whatif.py) and set against the turn text (death_report.py).")
    say("Rates per 1,000 answers. Intervals: 95%, games resampled (2,000 draws). See the file's header for the classes.")
    say("")
    per, resp = {}, {}
    for p in PLAYERS:
        f = OUT / f"death_whatif_{p}.jsonl"
        if not f.exists():
            continue
        rows, per_game = table(tabledir, p)
        ds = [json.loads(x) for x in open(f)]
        by_game = {k: Counter(answers=n) for k, n in per_game.items()}
        c = Counter(bad=sum(not d["check"] for d in ds), lives=len(ds))
        for d in ds:
            if not d["check"]:
                continue
            kind, why, attack = classify(d, rows.get((d["map"], d["variation"], d["turn"])),
                                         rows.get((d["map"], d["variation"], d["turn"] - 1)))
            u = by_game[(d["map"], d["variation"])]
            for k in (kind, why, (kind, why)):
                u[k] += 1
                c[k] += 1
            u["attack"] += attack
            c["attack"] += attack
        per[p] = (c, list(by_game.values()))
        resp[p] = responses(ds, rows)
    say(f"{'player':13}{'lives':>6}{'a game':>8}{'per 1000':>10}{'moved in':>10}{'put there':>11}{'stood':>7}  (failed the check)")
    for p, (c, units) in per.items():
        n = sum(u["answers"] for u in units)
        say(f"{p:13}{c['lives']:>6}{c['lives'] / len(units):>8.2f}{1000 * c['lives'] / n:>10.1f}{1000 * c['moved in'] / n:>10.1f}"
            f"{1000 * c['put there'] / n:>11.1f}{1000 * c['stood'] / n:>7.1f}  ({c['bad']})")
    say("")
    say("By what the text had shown (per 1,000 answers):")
    say(f"{'player':13}" + "".join(f"{w:>25}" for w in WHY) + f"{'of which attacks':>18}")
    for p, (c, units) in per.items():
        n = sum(u["answers"] for u in units)
        say(f"{p:13}" + "".join(f"{1000 * c[w] / n:>25.2f}" for w in WHY)
            + (f"{1000 * c['attack'] / n:>18.2f}" if p in PLANS else f"{'-':>18}"))
    say("")
    say("Grouped, with intervals:")
    for p, (c, units) in per.items():
        parts = []
        for name, keys in GROUPS:
            lo, hi = ci(units, keys)
            parts.append(f"{name} {rate(units, keys):5.2f} ({lo:4.1f}-{hi:4.1f})")
        say(f"  {p:13}" + "   ".join(parts))
    say("")
    say("The gap to Opus, per 1,000 answers, by group (difference of rates; interval: each player's games resampled):")
    if "Opus" in per:
        bu = per["Opus"][1]
        for p, (c, units) in per.items():
            if p == "Opus":
                continue
            parts = []
            for name, keys in GROUPS + ((("attacks", ["attack"]),) if p in PLANS else ()):
                rnd = random.Random(11)
                diffs = sorted(rate([units[rnd.randrange(len(units))] for _ in units], keys)
                               - rate([bu[rnd.randrange(len(bu))] for _ in bu], keys) for _ in range(2000))
                parts.append(f"{name} {rate(units, keys) - rate(bu, keys):+5.2f} ({diffs[50]:+4.1f} to {diffs[1949]:+4.1f})")
            say(f"  {p:13}" + "   ".join(parts))
    say("")
    say("Lives lost after DANGER named the killer: the answer when it was first named (fatal answer or the one before),")
    say("and how the enemy stood then (exactly lined = DANGER says shooting first works; bullet on the way = its shot")
    say("already flying):")
    for p, (c, units) in per.items():
        r = resp[p]
        n = r["n"]
        if not n:
            continue
        say(f"  {p:13}n {n:3}: " + ", ".join(f"{k} {100 * r[k] / n:.0f}%" for k in
                                             ("stepped out a listed way", "fired", "drove another way", "stayed, no fire"))
            + f" | exactly lined {100 * r['lined'] / n:.0f}%, bullet on the way {100 * r['onway'] / n:.0f}%")
    (OUT / "death_report.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main(sys.argv[1])
