"""The planned measures on the traced free-for-all games, and the same tables for one against two (free; reads
arena_trace.py's output; the measures and the five predictions were fixed before any counted game was traced:
research_notes/heldout_plan_2026-11-12.md).

    python3 -I results/2026-11-12-heldout/tools/arena_report.py TRACE.jsonl OUTFILE

Per game: kills by kind (hinted = shown + offered; other = own line + led + appeared), lost lives by kind (flagged =
warned + named line). Top two = the mean of Opus and Sol; the four = the mean of Sonnet, Haiku, Luna and GLM. Intervals:
95%, the games resampled (one game a map in the free-for-all), 10,000 draws, seed 1.
"""
import json
import random
import sys
from collections import Counter

TOP, FOUR = ["opus", "sol"], ["sonnet", "haiku", "luna", "glm5"]
ORDER = ["opus", "sol", "sonnet", "haiku", "luna", "glm5", "jev"]
SHORT = {"opus": "Opus", "sol": "Sol", "sonnet": "Sonnet", "haiku": "Haiku", "luna": "Luna", "glm5": "GLM", "jev": "Jev"}
HINTED, OTHER, FLAGGED = ("shown", "offered"), ("own line", "led", "appeared"), ("warned", "named line")
DRAWS = 10_000


def per_game(g):
    """name -> Counter of everything counted for that player in this game."""
    out = {}
    for i, name in enumerate(g["names"]):
        c = Counter(g["answers"][i])
        c["kills"] = g["summary_kills"][i]
        c["lives"] = g["summary_deaths"][i]
        for k in g["kills"]:
            if k["killer"] == i:
                c["k:" + k["kind"]] += 1
        for d in g["deaths"]:
            if d["victim"] == i:
                c["d:" + d["kind"]] += 1
        c["hinted"] = sum(c["k:" + x] for x in HINTED)
        c["other"] = sum(c["k:" + x] for x in OTHER)
        c["flagged"] = sum(c["d:" + x] for x in FLAGGED)
        c["not flagged"] = c["d:not flagged"]
        out[name] = c
    return out


def boot(games, fn):
    rnd = random.Random(1)
    xs = sorted(fn([games[rnd.randrange(len(games))] for _ in games]) for _ in range(DRAWS))
    return xs[int(0.025 * DRAWS)], xs[int(0.975 * DRAWS) - 1]


def mean(games, names, field):
    return sum(g[n][field] for g in games for n in names if n in g) / max(1, sum(1 for g in games for n in names if n in g))


def share(games, names, num, den):
    return 100 * sum(g[n][num] for g in games for n in names if n in g) / max(1, sum(g[n][den] for g in games for n in names if n in g))


def table(say, games, names):
    say(f"{'player':8}{'games':>6}{'answers':>9}{'kills':>7}{'hinted':>8}{'other':>7}{'(own line':>11}{'led':>6}{'appeared)':>11}"
        f"{'no shot/text':>14}{'lives lost':>12}{'flagged':>9}{'not flagged':>13}{'shown /1000':>13}{'converted':>11}"
        f"{'empty-line shots':>18}{'hit':>6}")
    for n in names:
        gs = [g for g in games if n in g]
        if not gs:
            continue
        m = lambda f: mean(gs, [n], f)  # noqa: E731
        ans = sum(g[n]["answers"] for g in gs)
        emp = sum(g[n]["empty"] for g in gs)
        say(f"{SHORT[n]:8}{len(gs):>6}{ans / len(gs):>9.1f}{m('kills'):>7.2f}{m('hinted'):>8.2f}{m('other'):>7.2f}"
            f"{m('k:own line'):>11.2f}{m('k:led'):>6.2f}{m('k:appeared'):>11.2f}{m('k:no shot') + m('k:no text'):>14.2f}"
            f"{m('lives'):>12.2f}{m('flagged'):>9.2f}{m('not flagged'):>13.2f}"
            f"{1000 * sum(g[n]['shown'] for g in gs) / max(ans, 1):>13.0f}{share(gs, [n], 'shown_kill', 'shown'):>10.0f}%"
            f"{emp:>18}{share(gs, [n], 'empty_hit', 'empty'):>5.0f}%")


def main(tracefile, outfile):
    L = []
    say = L.append
    raw = [json.loads(line) for line in open(tracefile)]
    bad = [g["game"] for g in raw if not (g["check"]["kills"] and g["check"]["deaths"])]
    ffa = [per_game(g) for g in raw if g["rule"] == "free-for-all"]
    say(f"Held-out test: the free-for-all traced (arena_report.py). {len(ffa)} games, one a map. Per game.")
    say(f"Games whose traced kills or lost lives differ from their own summary: {len(bad)} {bad if bad else ''}")
    say("")
    table(say, ffa, ORDER)
    say("")
    if ffa and all(n in g for g in ffa for n in TOP + FOUR):
        gap = lambda f: (lambda gs: mean(gs, TOP, f) - mean(gs, FOUR, f))  # noqa: E731
        say("Top two (Opus, Sol) minus the four (Sonnet, Haiku, Luna, GLM), per game (95% interval, games resampled):")
        for f in ("kills", "hinted", "other", "lives", "flagged", "not flagged"):
            lo, hi = boot(ffa, gap(f))
            say(f"  {f:12}{gap(f)(ffa):>+7.2f} ({lo:+.2f} to {hi:+.2f})")
        sh = lambda gs: 100 * gap("other")(gs) / gap("kills")(gs) if gap("kills")(gs) else float("nan")  # noqa: E731
        lo, hi = boot(ffa, sh)
        say("")
        say(f"P1. Other kills a game, top two minus the four: {gap('other')(ffa):+.2f} ({boot(ffa, gap('other'))[0]:+.2f} to "
            f"{boot(ffa, gap('other'))[1]:+.2f}). Predicted: above zero, interval excluding zero.")
        say(f"P2. Share of the top two's lead in kills that is other kills: {sh(ffa):.0f}% ({lo:.0f} to {hi:.0f}). Predicted: at least 50%.")
        conv = lambda gs: share(gs, TOP, "shown_kill", "shown") - share(gs, FOUR, "shown_kill", "shown")  # noqa: E731
        lo, hi = boot(ffa, conv)
        say(f"P3. Shown targets turned into a shown kill: top two {share(ffa, TOP, 'shown_kill', 'shown'):.1f}%, the four "
            f"{share(ffa, FOUR, 'shown_kill', 'shown'):.1f}%; difference {conv(ffa):+.1f} points ({lo:+.1f} to {hi:+.1f}). "
            "Predicted: within 10 points.")
        nt, nf = (sum(g[n]["empty"] for g in ffa for n in names) for names in (TOP, FOUR))
        hit = lambda gs: share(gs, TOP, "empty_hit", "empty") - share(gs, FOUR, "empty_hit", "empty")  # noqa: E731
        lo, hi = boot(ffa, hit)
        say(f"P4. Shots at an empty line that destroyed a tank: top two {share(ffa, TOP, 'empty_hit', 'empty'):.1f}% of {nt}, "
            f"the four {share(ffa, FOUR, 'empty_hit', 'empty'):.1f}% of {nf}; difference {hit(ffa):+.1f} points ({lo:+.1f} to "
            f"{hi:+.1f}). Predicted: at least twice the four's share, interval excluding zero; not testable under 30 shots"
            f" for the top two ({'testable' if nt >= 30 else 'NOT testable'}).")
        lo, hi = boot(ffa, gap("not flagged"))
        lo2, hi2 = boot(ffa, gap("flagged"))
        say(f"P5. Lives lost a game, top two minus the four: not flagged {gap('not flagged')(ffa):+.2f} ({lo:+.2f} to {hi:+.2f}); "
            f"predicted: interval including zero. Flagged {gap('flagged')(ffa):+.2f} ({lo2:+.2f} to {hi2:+.2f}); predicted: "
            "below zero, interval excluding zero.")
    for pair, label in ((("glm5", "jev"), "GLM and Jev"), (("haiku", "luna"), "Haiku and Luna")):
        r1 = [per_game(g) for g in raw if g["rule"] == "one-against-two" and pair[0] in g["names"]]
        if r1:
            say("")
            say(f"One against two, Sol against {label}: {len(r1)} games (descriptive; no prediction). Per game.")
            table(say, r1, ["sol", *pair])
    open(outfile, "w").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
