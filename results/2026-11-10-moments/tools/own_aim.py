"""Are the top two's kills beyond the text aim, or just more shooting? (free; reads outputs/kill_frames_* and the turn
tables; exploratory, 11 Nov 2026).

    python3 -I results/2026-11-10-moments/tools/own_aim.py TABLEDIR          # repo root

Per player, base games:
  shots          answers that fire, per 1,000 answers;
  open-line shots  answers that fire in place (stand or turn on the spot) along a line LINES OF FIRE shows as open to
                 the map edge or to steel, with no enemy in it: shots at an empty line, per 1,000 answers;
  hit            the share of those whose bullet destroyed an enemy (kill_frames: the killing bullet fired in that
                 answer), i.e. shots at an empty line that paid off (95% interval, games resampled);
  brick shots    the same into a line LINES OF FIRE shows ending at brick with no enemy named, and their hit share;
  own per 100 shots  kills beyond the text (own line, led, at a spawn) per 100 answers that fire;
  maps ahead     on how many of the 35 maps the player's kills beyond the text (per 1,000 answers) beat the average of
                 Sonnet, Haiku, Luna and GLM on the same map.
Writes outputs/own_aim.txt.
"""
import gzip
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kill_report as KR  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "outputs"
PLAYERS = ["Opus", "Sol", "Sonnet", "Haiku", "Luna", "GLM", "Jev", "search-fair", "turret", "hint-careful",
           "hint-literal"]
MIDDLE = ["Sonnet", "Haiku", "Luna", "GLM"]
OWN = {"own line", "led", "at a spawn"}


def in_place_dir(row):
    mv = row["a"][0] or ""
    if mv == "stop":
        return row["me"][2]
    if mv.startswith("face_"):
        return mv[5:]
    return None


def study(tabledir, p):
    rows, per_game = KR.table(tabledir, p)
    kills_at = defaultdict(list)  # (map, variation, fired_turn) -> kinds
    by_map = Counter()
    for k in map(json.loads, open(OUT / f"kill_frames_{p}.jsonl")):
        kind, _ = KR.classify(k, rows.get((k["map"], k["variation"], k.get("fired_turn"))))
        kills_at[(k["map"], k["variation"], k.get("fired_turn"))].append(kind)
        if kind in OWN:
            by_map[k["map"]] += 1
    c = Counter()
    by_game = defaultdict(Counter)
    for key, r in rows.items():
        if not r.get("me") or not r.get("a"):
            continue
        c["answers"] += 1
        if not r["a"][3]:
            continue
        c["shots"] += 1
        kinds = kills_at.get(key, [])
        c["own kills"] += sum(1 for x in kinds if x in OWN)
        d = in_place_dir(r)
        if d is None:
            continue
        lof = r["lof"].get(d)
        kind = lof[0] if lof else None
        hit = any(x in OWN for x in kinds)
        if kind in ("map edge", "steel"):
            c["blind"] += 1
            c["blind hit"] += hit
            by_game[key[:2]]["n"] += 1
            by_game[key[:2]]["h"] += hit
        elif kind == "brick":
            c["brick"] += 1
            c["brick hit"] += hit
    answers_by_map = Counter()
    for (m, v), n in per_game.items():
        answers_by_map[m] += n
    own_by_map = {m: 1000 * by_map[m] / answers_by_map[m] for m in answers_by_map}
    g = list(by_game.values())
    rnd = random.Random(3)
    draws = []
    for _ in range(2000):
        pick = [g[rnd.randrange(len(g))] for _ in g]
        n = sum(x["n"] for x in pick)
        draws.append(100 * sum(x["h"] for x in pick) / n if n else 0)
    draws.sort()
    c["lo"], c["hi"] = draws[50], draws[1949]
    return c, own_by_map


def main(tabledir):
    res = {p: study(tabledir, p) for p in PLAYERS if (OUT / f"kill_frames_{p}.jsonl").exists()}
    mid = {m: sum(res[p][1][m] for p in MIDDLE) / len(MIDDLE) for m in res["Opus"][1]}
    L = []
    say = L.append
    say("Aim or volume: shots and kills beyond the text (own_aim.py). Per 1,000 answers unless said.")
    say(f"{'player':13}{'answers':>8}{'shots':>7}{'open-line shots':>17}{'hit':>22}{'brick shots':>13}{'hit':>7}"
        f"{'own per 100 shots':>19}{'maps ahead':>12}")
    for p, (c, own_map) in res.items():
        ahead = sum(1 for m in mid if own_map.get(m, 0) > mid[m])
        say(f"{p:13}{c['answers']:>8}{1000 * c['shots'] / c['answers']:>7.0f}{1000 * c['blind'] / c['answers']:>17.0f}"
            f"{100 * c['blind hit'] / max(c['blind'], 1):>8.1f}% ({c['lo']:4.1f}-{c['hi']:4.1f})"
            f"{1000 * c['brick'] / c['answers']:>13.0f}{100 * c['brick hit'] / max(c['brick'], 1):>6.1f}%"
            f"{100 * c['own kills'] / max(c['shots'], 1):>19.1f}"
            f"{(str(ahead) + ' of ' + str(len(mid))) if p not in MIDDLE else '':>12}")
    (OUT / "own_aim.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main(sys.argv[1])
