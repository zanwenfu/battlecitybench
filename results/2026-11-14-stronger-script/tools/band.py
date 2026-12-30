"""Stage 2 of research_notes/stronger_script_plan_2026-11-14.md: every model against every script, Table 1 games
(free; no model; reads saved per-game results).

    python3 -I results/2026-11-14-stronger-script/tools/band.py OUTDIR        # repo root; OUTDIR = outputs/6-8

Models, the turret and the earlier hint followers from results/paper/per_game.csv (table common105); the new scripts
from OUTDIR/games_<tag>.jsonl (this folder's play_hunt.py; 'careful' replayed through it must equal the paper's).
Per game, model minus script, paired by map (a map's three games together), maps resampled (10,000 draws, seed 1):
kills, lives lost, games won; 95% and 90% intervals; the smallest equivalence margin (the larger end, in size, of the
90% interval). Writes OUTDIR/band.txt.
"""
import csv
import json
import random
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CSV = {"Claude Opus 5.5": "Opus", "gpt-6.1-sol": "Sol", "Claude Sonnet 5.5": "Sonnet", "Claude Haiku 5.5": "Haiku",
       "gpt-6-luna": "Luna", "GLM 5 (open weights)": "GLM", "Turret (baseline)": "turret",
       "Hint follower, literal (baseline)": "literal", "Hint follower, careful (baseline)": "careful (paper)"}
MODELS = ["Opus", "Sol", "Sonnet", "Haiku", "Luna", "GLM"]
TAGS = ["careful", "close-fire", "line-fire", "line-nofire", "line-fire-near12"]
CHOSEN = "close-fire"
DRAWS = 10_000


def boot(maps, fn, levels=(0.95, 0.90)):
    rnd = random.Random(1)
    xs = sorted(fn([maps[rnd.randrange(len(maps))] for _ in maps]) for _ in range(DRAWS))
    return {lv: (xs[int((1 - lv) / 2 * DRAWS)], xs[int((1 + lv) / 2 * DRAWS) - 1]) for lv in levels}


def main(outdir):
    outdir = Path(outdir)
    G = defaultdict(dict)  # player -> (map, variation) -> (kills, lives, won)
    for r in csv.DictReader(open(ROOT / "results/paper/per_game.csv")):
        if r["table"] == "common105" and r["player"] in CSV:
            G[CSV[r["player"]]][(int(r["map"]), int(r["variation"]))] = (float(r["kills"]), float(r["lives_lost"]), r["result"] == "won")
    for t in TAGS:
        f = outdir / f"games_{t}.jsonl"
        if f.exists():
            for r in map(json.loads, open(f)):
                G[t][(int(r["stage"]), int(r["seed"]))] = (float(r["kills"]), float(r["lives_lost"]), r["result"] == "won")
    keys = sorted(G["Opus"])
    for p, g in G.items():
        assert sorted(g) == keys, f"{p}: not the 105 Table 1 games"
    maps = sorted({k[0] for k in keys})
    per_map = {p: {m: [g[k] for k in keys if k[0] == m] for m in maps} for p, g in G.items()}

    def mean(p, i, ms):
        xs = [x[i] for m in ms for x in per_map[p][m]]
        return sum(xs) / len(xs)

    L = []
    say = L.append
    same = all(G["careful"][k] == G["careful (paper)"][k] for k in keys) if "careful" in G else None
    say(f"Check: 'careful' replayed through play_hunt.py equals the paper's careful script on all 105 games: {same}")
    say("")
    say("The band, Table 1 games (105 a player): kills a game, games won, lives lost a game")
    for p in ["turret", "literal", "careful (paper)"] + [t for t in TAGS if t in G and t != "careful"] + MODELS:
        say(f"  {p:18}{mean(p, 0, maps):7.2f}{100 * mean(p, 2, maps):6.0f}%{mean(p, 1, maps):7.2f}")
    say("")
    extra = ["literal", "turret"]  # added after the Table 1 results were seen (not in the plan); reported as such
    for s in [CHOSEN] + [t for t in TAGS if t in G and t not in (CHOSEN, "careful")] + extra:
        note = " (the choice locked on practice games)" if s == CHOSEN else " (added after the results; not in the plan)" if s in extra else ""
        say(f"Model minus '{s}'{note}:")
        say(f"  {'model':8}{'kills':>8}{'95% interval':>18}{'90% interval':>18}{'margin passed':>15}{'lives lost':>12}{'95% interval':>18}{'won, pts':>10}")
        for p in MODELS:
            dk = lambda ms, p=p: mean(p, 0, ms) - mean(s, 0, ms)  # noqa: E731
            dl = lambda ms, p=p: mean(p, 1, ms) - mean(s, 1, ms)  # noqa: E731
            dw = lambda ms, p=p: 100 * (mean(p, 2, ms) - mean(s, 2, ms))  # noqa: E731
            ck, cl = boot(maps, dk), boot(maps, dl, (0.95,))
            say(f"  {p:8}{dk(maps):>+8.2f}{'%+.2f to %+.2f' % ck[0.95]:>18}{'%+.2f to %+.2f' % ck[0.90]:>18}"
                f"{max(abs(ck[0.90][0]), abs(ck[0.90][1])):>15.2f}{dl(maps):>+12.2f}{'%+.2f to %+.2f' % cl[0.95]:>18}{dw(maps):>+10.1f}")
        if s == CHOSEN:
            for base in ("careful (paper)", "turret"):
                d = lambda ms, base=base: mean(s, 0, ms) - mean(base, 0, ms)  # noqa: E731
                c = boot(maps, d, (0.95,))[0.95]
                say(f"  the script minus {base}: {d(maps):+.2f} ({c[0]:+.2f} to {c[1]:+.2f})")
        say("")
    (outdir / "band.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main(sys.argv[1])
