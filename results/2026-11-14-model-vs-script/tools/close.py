"""Part A of research_notes/model_vs_script_plan_2026-11-14.md: how close is each model to the help-only script?
(free; no model; no replay).

    python3 -I results/2026-11-14-model-vs-script/tools/close.py TABLEDIR        # repo root; TABLEDIR = the turn tables

Per map (its three games together), model minus script: kills a game, lives lost a game, share of games won. Two
one-sided tests at 5%: "within m of the script" when the 90% interval (maps resampled) lies inside (-m, +m); m = 1 kill
a game, fixed in the plan. The smallest margin each passes = the larger end, in size, of its 90% interval.
Writes outputs/close.txt.
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import boot, fmt, load_numbers  # noqa: E402

N = load_numbers()

OUT = Path(__file__).resolve().parents[1] / "outputs"
MARGIN = 1.0


def main(tabledir):
    G = N.base_games(tabledir)
    maps = sorted({k[0] for k in G["Opus"]})

    def mean(p, f, ms):
        tot = n = 0
        for m in ms:
            for k, g in G[p].items():
                if k[0] == m:
                    tot += float(g[f])
                    n += 1
        return tot / n

    L = []
    say = L.append
    say("Part A. Model minus the help-only script, per game, 105 games each; maps resampled (10,000 draws, seed 1).")
    say(f"Test: within m of the script when the 90% interval lies inside (-m, +m); m = {MARGIN:g} kill a game (fixed in the plan).")
    say("")
    say(f"{'player':8}{'measure':12}{'difference':>10}{'95% interval':>20}{'90% interval':>20}{'smallest margin passed':>25}{'within 1 kill':>15}")
    for p in N.MODELS:
        for f, label, scale in (("kills", "kills", 1), ("lives", "lives lost", 1), ("won", "won (pts)", 100)):
            d = lambda ms, p=p, f=f, s=scale: s * (mean(p, f, ms) - mean("script", f, ms))  # noqa: E731
            ci = boot(maps, d, (0.95, 0.90))
            bound = max(abs(ci[0.90][0]), abs(ci[0.90][1]))
            within = ("yes" if bound < MARGIN else "no") if f == "kills" else ""
            say(f"{p:8}{label:12}{d(maps):>+10.2f}{'%+.2f to %+.2f' % ci[0.95]:>20}{'%+.2f to %+.2f' % ci[0.90]:>20}"
                f"{bound:>25.2f}{within:>15}")
        say("")
    say("Script, per game: kills %.2f, lives lost %.2f, won %.0f%%." % (mean("script", "kills", maps), mean("script", "lives", maps),
                                                                     100 * mean("script", "won", maps)))
    lead = lambda ms: sum(mean(p, "kills", ms) for p in ("Opus", "Sol")) / 2 - mean("script", "kills", ms)  # noqa: E731
    say("Top two (mean of Opus and Sol) minus the script, kills a game: " + fmt(lead(maps), boot(maps, lead)[0.95]))
    OUT.mkdir(exist_ok=True)
    (OUT / "close.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main(sys.argv[1])
