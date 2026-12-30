"""High against medium effort, per model, on the traced games (free; reads effort_trace.py's output; the measures and
the reading rule were fixed before the high-effort games were traced: README, part 1).

    python3 -I results/2026-11-12-effort/tools/effort_report.py TRACE.jsonl OUTFILE

Per game unless said. High minus medium is paired by game (the same map and variation), 95% intervals from 10,000
resamples of the 32 games, seed 1 (four maps only, so the game is the unit, not the map).
"""
import json
import random
import sys
from collections import defaultdict

DRAWS = 10_000
FIELDS = [("kills", "kills"), ("hinted", "hinted kills"), ("other", "other kills"), ("k:own line", "  own line"),
          ("k:led", "  led"), ("k:at a spawn", "  at a spawn"), ("lives", "lives lost"), ("warned", "  warned"),
          ("foreseeable", "  foreseeable, not named"), ("not foreseeable", "  not foreseeable"),
          ("answers", "answers"), ("fires", "answers that fire"), ("empty", "shots at an empty line"),
          ("ahead moments", "shooting-ahead moments"), ("fired ahead", "  fired ahead")]


def val(g, f):
    return g["kills"] if f == "kills" else g["lives_lost"] if f == "lives" else g["c"].get(f, 0)


def boot(keys, fn):
    rnd = random.Random(1)
    xs = sorted(fn([keys[rnd.randrange(len(keys))] for _ in keys]) for _ in range(DRAWS))
    return xs[int(0.025 * DRAWS)], xs[int(0.975 * DRAWS) - 1]


def main(tracefile, outfile):
    G = defaultdict(dict)
    for line in open(tracefile):
        g = json.loads(line)
        G[g["setting"]][(g["map"], g["variation"])] = g
    L = []
    say = L.append
    say("High against medium effort (effort_report.py). Maps 1-4 x variations 6-13, 32 games a setting; per game.")
    for s, gs in G.items():
        c = lambda f: sum(g["c"].get(f, 0) for g in gs.values())  # noqa: E731
        say(f"{s}: {len(gs)} games; won {sum(g['result'] == 'won' for g in gs.values())}; kills traced {c('kills traced')} of "
            f"{c('kills logged')} logged; lives traced {c('lives traced')} ({c('lives failed check')} failed the replay check) of "
            f"{sum(g['lives_lost'] for g in gs.values())} lost; answers that returned reasoning text {sum(g['thinking'] for g in gs.values())}")
    for model in ("Sonnet", "Haiku"):
        med, high = G.get(f"{model}-medium"), G.get(f"{model}-high")
        if not med or not high:
            continue
        keys = sorted(set(med) & set(high))
        say("")
        say(f"{model}, {len(keys)} games paired:")
        say(f"  {'':26}{'medium':>9}{'high':>9}{'high minus medium (95%)':>30}")
        for f, label in FIELDS:
            m = lambda ks, f=f: sum(val(med[k], f) for k in ks) / len(ks)  # noqa: E731
            h = lambda ks, f=f: sum(val(high[k], f) for k in ks) / len(ks)  # noqa: E731
            d = lambda ks: h(ks) - m(ks)  # noqa: E731
            lo, hi = boot(keys, d)
            say(f"  {label:26}{m(keys):>9.2f}{h(keys):>9.2f}{d(keys):>+12.2f} ({lo:+.2f} to {hi:+.2f})")
        for num, den, label in (("fired ahead", "ahead moments", "moments fired ahead, %"), ("empty hit", "empty", "empty-line shots that hit, %"),
                                ("shown kill", "shown", "shown targets converted, %"), ("other", "kills traced", "other kills, % of kills")):
            sh = lambda gs_, ks: 100 * sum(gs_[k]["c"].get(num, 0) for k in ks) / max(1, sum(gs_[k]["c"].get(den, 0) for k in ks))  # noqa: E731
            d = lambda ks: sh(high, ks) - sh(med, ks)  # noqa: E731
            lo, hi = boot(keys, d)
            say(f"  {label:26}{sh(med, keys):>9.1f}{sh(high, keys):>9.1f}{d(keys):>+12.1f} ({lo:+.1f} to {hi:+.1f})")
    open(outfile, "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
