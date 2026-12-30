"""The players that stand still next to the models: kills and lost lives sorted as in sections 13 and 15 (free; reads
outputs/kill_frames_*, outputs/death_whatif_* and the turn tables; exploratory, 11 Nov 2026).

    python3 -I results/2026-11-10-moments/tools/standins_report.py TABLEDIR          # repo root

Stand-ins (results/2026-11-04-baselines, results/2026-11-02-baselines; prepared by prepare_players.py): turret (never
moves, faces up, fires every answer), idle (never moves or fires), the hint followers (careful, literal, stays home).
Every player answers every half second (turn mode), so per 1,000 answers is per 500 s of game time with the tank on the
field (x 0.12 = per minute). Intervals: 95%, games resampled (2,000 draws).
Writes outputs/standins_report.txt.
"""
import json
import random
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import death_report as DR  # noqa: E402
import kill_report as KR  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "outputs"
PLAYERS = ["Opus", "Sol", "Sonnet", "Haiku", "Luna", "GLM", "Jev", "search-fair", "turret", "idle", "hint-careful",
           "hint-literal", "hint-home"]


def units_for(tabledir, label):
    rows, per_game = KR.table(tabledir, label)
    u = {k: Counter(answers=n) for k, n in per_game.items()}
    kf = OUT / f"kill_frames_{label}.jsonl"
    for k in (map(json.loads, open(kf)) if kf.exists() else []):
        kind, _ = KR.classify(k, rows.get((k["map"], k["variation"], k.get("fired_turn"))))
        u[(k["map"], k["variation"])][kind] += 1
        u[(k["map"], k["variation"])]["kills"] += 1
    for d in map(json.loads, open(OUT / f"death_whatif_{label}.jsonl")):
        if not d["check"]:
            u[(d["map"], d["variation"])]["bad"] += 1
            continue
        kind, why, _ = DR.classify(d, rows.get((d["map"], d["variation"], d["turn"])),
                                   rows.get((d["map"], d["variation"], d["turn"] - 1)))
        g = u[(d["map"], d["variation"])]
        g[why] += 1
        g[kind] += 1
        g["lives"] += 1
    return list(u.values())


def rate(us, keys):
    return 1000 * sum(u[k] for u in us for k in keys) / sum(u["answers"] for u in us)


def ci(us, keys, b=2000, seed=3):
    rnd = random.Random(seed)
    v = sorted(rate([us[rnd.randrange(len(us))] for _ in us], keys) for _ in range(b))
    return v[int(0.025 * b)], v[int(0.975 * b) - 1]


def main(tabledir):
    L = []
    say = L.append
    say("The players that stand still next to the models (standins_report.py). Per 1,000 answers (x 0.12 = per minute).")
    say("")
    say(f"{'player':13}{'games':>6}{'kills':>8}{'from text':>11}{'own':>7}{'lives':>16}{'moved in':>10}{'put there':>11}"
        f"{'stood':>7}{'warned':>8}{'foreseeable':>13}{'not foreseeable':>17}{'failed':>8}")
    for p in PLAYERS:
        if not (OUT / f"death_whatif_{p}.jsonl").exists():
            continue
        us = units_for(tabledir, p)
        lo, hi = ci(us, ["lives"])
        say(f"{p:13}{len(us):>6}{rate(us, ['kills']):>8.1f}{rate(us, ['shown', 'offered']):>11.1f}"
            f"{rate(us, ['own line', 'led', 'at a spawn']):>7.1f}{rate(us, ['lives']):>7.1f} ({lo:4.1f}-{hi:4.1f})"
            f"{rate(us, ['moved in']):>10.1f}{rate(us, ['put there']):>11.1f}{rate(us, ['stood']):>7.1f}"
            f"{rate(us, DR.GROUPS[0][1]):>8.1f}{rate(us, DR.GROUPS[1][1]):>13.1f}{rate(us, DR.GROUPS[2][1]):>17.1f}"
            f"{sum(u['bad'] for u in us):>8}")
    (OUT / "standins_report.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main(sys.argv[1])
