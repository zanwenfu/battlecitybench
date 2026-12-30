"""Three more habits from the turn tables (free; logs only; exploratory, 11 Nov 2026):
  1. the line below an appearing enemy (enemies appear facing down; the text doesn't say so, and no hint counts them);
  2. back-and-forth driving: a drive reversed by the next answer in a calm moment, and how straight the tank's path is;
  3. plans that talk about what will happen next (crude word patterns; plans are the models' one- or two-sentence
     summaries).

    python3 -I results/2026-11-10-moments/tools/more_habits.py TABLEDIR        # repo root; TABLEDIR holds turns_*.jsonl.gz

Writes outputs/more_habits.txt. Intervals: 95%, games resampled (2,000 draws).
"""
import gzip
import json
import random
import re
import sys
from collections import Counter
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "outputs"
MODELS = ["Opus", "Sol", "Sonnet", "Haiku", "Luna", "GLM", "Jev"]
ALL = MODELS + ["search-fair", "search-plans", "search-ahead", "search-rules"]
OPP = {"up": "down", "down": "up", "left": "right", "right": "left"}
LINE = 1.19   # cells: a down-facing tank's 3-px bullet path crosses the player's 2 x 2 cells when the columns differ by less
RANGE = 12    # cells in front of an enemy where it fires often (the prompt's ENEMY_FIRE_RANGE_PX / 8)
FUT = re.compile(r"\b(will (be|come|cross|reach|appear|enter|arrive|drive|turn|move|line)|about to|is coming|are coming|"
                 r"coming (down|up|left|right|toward|towards)|heading (down|up|left|right|toward|towards|for|to)|approaching|"
                 r"when (it|he|they|enemy|[A-Z]) (comes|arrives|crosses|appears|enters|reaches|turns|lines)|"
                 r"as (it|they|[A-Z]) (comes|arrives|crosses|appears|enters|passes)|intercept|lead (the|it|him)|"
                 r"where (it|[A-Z]) will|on its way|its path|path of|spawns?|appearing|spawning|"
                 r"before (it|[A-Z]) (fires|turns|reaches|can))\b", re.I)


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


def face_after(r):
    mv, cells, tf, fire = r["a"]
    if mv is None:
        return None
    if tf:
        return tf
    if mv.startswith("face_"):
        return mv[5:]
    if mv in OPP:
        return mv
    return r["me"][2] if mv == "stop" and r.get("me") else None


def boot(units, f, b=2000, seed=1):
    rnd = random.Random(seed)
    vals = []
    for _ in range(b):
        try:
            vals.append(f([units[rnd.randrange(len(units))] for _ in units]))
        except ZeroDivisionError:
            pass
    vals.sort()
    return vals[int(0.025 * len(vals))], vals[int(0.975 * len(vals)) - 1]


def in_spawn_line(me, s, lof_up):
    r, c = me[0], me[1]
    if abs(c - s[1]) >= LINE or r < s[0] + 2 - 0.01 or r - (s[0] + 2) > RANGE or not lof_up:
        return False
    return lof_up[0] == "map edge" or (lof_up[1] is not None and lof_up[1] >= r - (s[0] + 2) - 0.1)


def pct(k, n):
    return f"{100 * k / n:.0f}%" if n else "-"


def main(tabledir):
    L = []
    say = L.append
    say("1. In the line below an appearing enemy (within 12 cells, line clear, no shield): what the answer did, and lives")
    say("lost within 1.5 s; the same place below a spawn point with nothing appearing as the control.")
    say(f"{'player':13}{'moments':>8}{'shoot up':>10}{'leave':>7}{'stay':>6}{'lost: moment':>14}{'control':>9}")
    for p in ALL:
        c = Counter()
        for g in games(tabledir, p):
            T = g["turns"]
            for i, r in enumerate(T):
                me = r.get("me")
                if not me or (me[5] and me[5] > 0):
                    continue
                lost = any(x["died"] for x in T[i:i + 3])
                apps = r.get("app") or []
                hit = [s for s in apps if in_spawn_line(me, s, r["lof"].get("up"))]
                if hit:
                    c["n"] += 1
                    c["lost"] += lost
                    a = r.get("after")
                    if r["a"][3] and face_after(r) == "up":
                        c["shoot"] += 1
                    elif a and all(abs(a[0] / 8 - s[1]) >= LINE for s in hit):
                        c["leave"] += 1
                    else:
                        c["stay"] += 1
                elif not apps and any(in_spawn_line(me, (0.0, cs), r["lof"].get("up")) for cs in (0.0, 12.0, 24.0)):
                    c["ctl"] += 1
                    c["ctl_lost"] += lost
        n = c["n"]
        say(f"{p:13}{n:>8}{pct(c['shoot'], n):>10}{pct(c['leave'], n):>7}{pct(c['stay'], n):>6}{pct(c['lost'], n):>14}"
            f"{pct(c['ctl_lost'], c['ctl']):>9}")
    say("")
    say("2. Back-and-forth driving. Calm reversal: a drive followed in the next answer by a drive the opposite way, with")
    say("no DANGER entry in either turn, no kill and no bullet on the field. Straightness: over 3 s (6 answers) without a")
    say("lost life, the distance between start and end over the distance driven (1 = a straight line).")
    say(f"{'player':13}{'calm reversals per 1000 answers':>36}{'straightness':>20}")
    for p in ALL:
        units = []
        for g in games(tabledir, p):
            T = g["turns"]
            n = rev = 0
            for i in range(1, len(T)):
                a, b = T[i - 1], T[i]
                if not a.get("me") or not b.get("me") or b["t"] != a["t"] + 1:
                    continue
                n += 1
                m1, m2 = a["a"][0], b["a"][0]
                if (m1 in OPP and m2 == OPP[m1] and not a.get("dng") and not b.get("dng") and not a["kills"]
                        and not b.get("bl")):
                    rev += 1
            pos = [(r["after"][1] / 8, r["after"][0] / 8) if r.get("after") else None for r in T]
            net = path = 0.0
            for i in range(0, len(T) - 6, 6):
                w = pos[i:i + 7]
                if any(x is None for x in w) or any(T[j]["died"] for j in range(i, i + 7)):
                    continue
                pl = sum(abs(w[k + 1][0] - w[k][0]) + abs(w[k + 1][1] - w[k][1]) for k in range(6))
                if pl > 1:
                    path += pl
                    net += abs(w[6][0] - w[0][0]) + abs(w[6][1] - w[0][1])
            units.append((n, rev, net, path))
        rate = lambda s: 1000 * sum(u[1] for u in s) / sum(u[0] for u in s)
        eff = lambda s: sum(u[2] for u in s) / sum(u[3] for u in s)
        lo, hi = boot(units, rate)
        elo, ehi = boot(units, eff)
        say(f"{p:13}{rate(units):>20.1f} ({lo:5.1f}-{hi:5.1f}){eff(units):>15.2f} ({elo:.2f}-{ehi:.2f})")
    say("")
    say("3. Plans that talk about what will happen next (word patterns in the tool's FUT), and in-place shots with the gun")
    say("ready: at a line holding no enemy now, against at an enemy, the share whose plan talks about what will happen.")
    say(f"{'player':8}{'words a plan':>13}{'future talk':>13}{'shots at an empty line':>24}{'shots at an enemy':>19}")
    for p in MODELS:
        c = Counter()
        words = 0
        for g in games(tabledir, p):
            for r in g["turns"]:
                if not r.get("me"):
                    continue
                pl = r.get("plan") or ""
                f = bool(FUT.search(pl))
                c["n"] += 1
                c["fut"] += f
                words += len(pl.split())
                mv, fire = r["a"][0], r["a"][3]
                fa = face_after(r)
                line = r["lof"].get(fa) if fa else None
                if fire and line and r["me"][4] == "ready" and (mv == "stop" or (mv or "").startswith("face_")):
                    k = "enemy" if line[0] == "enemy" else "empty"
                    c[k] += 1
                    c[k + "_fut"] += f
        say(f"{p:8}{words / c['n']:>13.1f}{pct(c['fut'], c['n']):>13}{pct(c['empty_fut'], c['empty']):>16} of {c['empty']:4}"
            f"{pct(c['enemy_fut'], c['enemy']):>11} of {c['enemy']:4}")
    (OUT / "more_habits.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main(sys.argv[1])
