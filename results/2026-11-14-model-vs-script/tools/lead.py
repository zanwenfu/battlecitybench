"""Part C of research_notes/model_vs_script_plan_2026-11-14.md: what the top two's lead over the four is made of
(free; no model; no replay; the study's sorting of every kill and lost life, unchanged).

    python3 -I results/2026-11-14-model-vs-script/tools/lead.py TABLEDIR        # repo root; TABLEDIR = the turn tables

Groups as in results/2026-11-12-numbers: the top two = the mean of Opus and Sol, the four = the mean of Sonnet, Haiku,
Luna and GLM; per game; maps resampled (10,000 draws, seed 1).
  C(a) other kills by kind: own line, led, at a spawn.
  C(b) hinted kills = answers a game x hinted kills per answer; the difference split exactly into
       time = (A_top - A_four) x (R_top + R_four) / 2 and rate = (R_top - R_four) x (A_top + A_four) / 2.
  C(c) lives lost per 1,000 answers by kind (warned; foreseeable but not named; not foreseeable), each group's lost
       lives over its answers; lost eagles a game.
Writes outputs/lead.txt.
"""
import json
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
MOMENTS = ROOT / "results/2026-11-10-moments"
sys.path.insert(0, str(MOMENTS / "tools"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import kill_report as KR  # noqa: E402
from common import boot, fmt, load_numbers  # noqa: E402

N = load_numbers()
OUT = Path(__file__).resolve().parents[1] / "outputs"
TOP, FOUR = ["Opus", "Sol"], ["Sonnet", "Haiku", "Luna", "GLM"]
KINDS = ["own line", "led", "at a spawn"]
DEATHS = ["warned", "foreseeable", "not foreseeable"]


def main(tabledir):
    G = N.base_games(tabledir)
    for p in TOP + FOUR:  # the kinds of kill, per game, by the study's own classify
        rows, _ = KR.table(tabledir, p)
        for k in map(json.loads, open(MOMENTS / "outputs" / f"kill_frames_{p}.jsonl")):
            kind, _ = KR.classify(k, rows.get((k["map"], k["variation"], k.get("fired_turn"))))
            key = (k["map"], k["variation"])
            if key in G[p] and kind in KINDS:
                G[p][key][kind] += 1
    maps = sorted({k[0] for k in G["Opus"]})

    def mean(p, f, ms):
        tot = n = 0
        for m in ms:
            for k, g in G[p].items():
                if k[0] == m:
                    tot += float(g[f])
                    n += 1
        return tot / n

    def grp(ps, f, ms):
        return sum(mean(p, f, ms) for p in ps) / len(ps)

    def diff(f):
        return lambda ms: grp(TOP, f, ms) - grp(FOUR, f, ms)

    L = []
    say = L.append
    say("Part C. The top two (mean of Opus and Sol) against the four (mean of Sonnet, Haiku, Luna, GLM), base games, per game.")
    say("95% intervals: the 35 maps resampled, 10,000 draws, seed 1.")
    say("")
    say("C(a) Other kills by kind (the hints neither showed nor offered the shot):")
    say(f"  {'kind':14}{'top two':>9}{'four':>8}{'difference':>32}")
    for f in ["other"] + KINDS + ["kills", "hinted"]:
        d = diff(f)
        say(f"  {f:14}{grp(TOP, f, maps):>9.2f}{grp(FOUR, f, maps):>8.2f}{fmt(d(maps), boot(maps, d)[0.95]):>32}")
    chk = sum(grp(TOP, f, maps) for f in KINDS) - grp(TOP, "other", maps)
    say(f"  (check: the three kinds add up to 'other' within {abs(chk):.3f} a game for the top two)")
    say("")
    say("C(b) Hinted kills = answers a game x hinted kills per answer:")
    A = lambda ps, ms: grp(ps, "answers", ms)  # noqa: E731
    R = lambda ps, ms: grp(ps, "hinted", ms) / grp(ps, "answers", ms)  # noqa: E731
    time = lambda ms: (A(TOP, ms) - A(FOUR, ms)) * (R(TOP, ms) + R(FOUR, ms)) / 2  # noqa: E731
    rate = lambda ms: (R(TOP, ms) - R(FOUR, ms)) * (A(TOP, ms) + A(FOUR, ms)) / 2  # noqa: E731
    share = lambda ms: 100 * time(ms) / (time(ms) + rate(ms))  # noqa: E731
    say(f"  answers a game: top two {A(TOP, maps):.1f}, four {A(FOUR, maps):.1f}; hinted kills per 1,000 answers: "
        f"top two {1000 * R(TOP, maps):.1f}, four {1000 * R(FOUR, maps):.1f}")
    say(f"  difference in hinted kills a game {time(maps) + rate(maps):+.2f} = time {fmt(time(maps), boot(maps, time)[0.95])}"
        f" + rate {fmt(rate(maps), boot(maps, rate)[0.95])}")
    say(f"  time's share of it: {fmt(share(maps), boot(maps, share)[0.95], '.0f')} %")
    say("")
    say("C(c) Lives lost per 1,000 answers, by kind, and lost eagles a game:")
    per = lambda ps, f, ms: 1000 * grp(ps, f, ms) / grp(ps, "answers", ms)  # noqa: E731
    say(f"  {'kind':18}{'top two':>9}{'four':>8}{'difference':>32}")
    for f in ["lives"] + DEATHS:
        d = lambda ms, f=f: per(TOP, f, ms) - per(FOUR, f, ms)  # noqa: E731
        say(f"  {f:18}{per(TOP, f, maps):>9.1f}{per(FOUR, f, maps):>8.1f}{fmt(d(maps), boot(maps, d)[0.95]):>32}")
    w = lambda ms: (per(TOP, "warned", ms) - per(FOUR, "warned", ms)) / (per(TOP, "lives", ms) - per(FOUR, "lives", ms))  # noqa: E731
    say(f"  warned losses' share of the gap in lives lost per answer: {fmt(100 * w(maps), [100 * x for x in boot(maps, w)[0.95]], '.0f')} %")
    d = diff("eagle")
    say(f"  lost eagles a game: top two {grp(TOP, 'eagle', maps):.3f}, four {grp(FOUR, 'eagle', maps):.3f}, difference {fmt(d(maps), boot(maps, d)[0.95], '+.3f')}")
    d = diff("won")
    say(f"  games won (share): top two {grp(TOP, 'won', maps):.3f}, four {grp(FOUR, 'won', maps):.3f}, difference {fmt(d(maps), boot(maps, d)[0.95], '+.3f')}")
    OUT.mkdir(exist_ok=True)
    (OUT / "lead.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main(sys.argv[1])
