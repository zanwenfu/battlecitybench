"""Reports on the shooting-ahead and duel replays (free; reads outputs/ahead_whatif_*.jsonl and outputs/duel_whatif_*.jsonl;
exploratory, 11 Nov 2026).

    python3 -I results/2026-11-10-moments/tools/ahead_report.py          # repo root

Writes outputs/ahead_whatif.txt and outputs/duel_whatif.txt. Intervals: 95%, bootstrap over games (2,000 draws, fixed
seed), since moments of one game are not independent. Every moment counted passed the replay check.
"""
import json
import random
from pathlib import Path

OUT = Path(__file__).resolve().parents[1] / "outputs"
PLAYERS = ["Opus", "Sol", "Sonnet", "Haiku", "Luna", "GLM", "Jev"]


def load(prefix, p):
    f = OUT / f"{prefix}_{p}.jsonl"
    return [json.loads(line) for line in open(f)] if f.exists() else []


def cluster_ci(rows, stat, b=2000, seed=7):
    games = {}
    for r in rows:
        games.setdefault((r["player"], r["map"], r["variation"]), []).append(r)
    keys = list(games)
    rnd = random.Random(seed)
    vals = []
    for _ in range(b):
        s = [x for _ in keys for x in games[keys[rnd.randrange(len(keys))]]]
        try:
            vals.append(stat(s))
        except ZeroDivisionError:
            pass
    vals.sort()
    return vals[int(0.025 * len(vals))], vals[int(0.975 * len(vals)) - 1]


def mean(xs):
    xs = list(xs)
    return sum(xs) / len(xs)


def pct(x):
    return f"{100 * x:.0f}%"


def ahead_report():
    L = []
    say = L.append
    say("Shooting ahead, replayed (ahead_whatif.py). Over 1 s (two answers): 'kill' = the moment's target destroyed by the")
    say("player's bullet; 'life' = the player's tank destroyed. Variants: logged = the logged answer then stay; ahead = turn in")
    say("place to the moment's direction and fire, then stay; hold = stay without firing, twice.")
    say("")
    say("1. Moments where the player fired ahead: did that shot make the kill? (logged answer, then stay, against holding fire)")
    say(f"{'player':8}{'n':>5}{'kill: logged':>14}{'kill: hold':>12}{'life: logged':>14}{'life: hold':>12}{'spawn / crossing':>18}")
    allrows = []
    for p in PLAYERS:
        rows = [r for r in load("ahead_whatif", p) if r["check"]]
        allrows += rows
        a = [r for r in rows if r["chose"] == "ahead"]
        if not a:
            continue
        say(f"{p:8}{len(a):>5}{pct(mean(r['logged']['target_killed'] for r in a)):>14}"
            f"{pct(mean(r['hold']['target_killed'] for r in a)):>12}{pct(mean(r['logged']['died'] for r in a)):>14}"
            f"{pct(mean(r['hold']['died'] for r in a)):>12}"
            f"{sum(r['kind'] == 'spawn' for r in a):>9} / {sum(r['kind'] == 'crossing' for r in a)}")
    say("")
    say("2. Moments where the player did not fire ahead (a random 250 per player): what firing ahead would have done")
    say(f"{'player':8}{'n':>5}{'kill: ahead':>13}{'kill: logged':>14}{'difference (95% CI)':>24}{'life: ahead':>13}{'life: logged':>14}"
        f"{'difference (95% CI)':>24}")
    for p in PLAYERS + ["all"]:
        rows = [r for r in allrows if r["chose"] != "ahead" and (p == "all" or r["player"] == p)]
        if not rows:
            continue
        dk = lambda s: mean(r["ahead"]["target_killed"] - r["logged"]["target_killed"] for r in s)
        dd = lambda s: mean(r["ahead"]["died"] - r["logged"]["died"] for r in s)
        k1, k2 = cluster_ci(rows, dk)
        d1, d2 = cluster_ci(rows, dd)
        say(f"{p:8}{len(rows):>5}{pct(mean(r['ahead']['target_killed'] for r in rows)):>13}"
            f"{pct(mean(r['logged']['target_killed'] for r in rows)):>14}"
            f"{100 * dk(rows):>+9.1f} ({100 * k1:+.1f} to {100 * k2:+.1f})"
            f"{pct(mean(r['ahead']['died'] for r in rows)):>13}{pct(mean(r['logged']['died'] for r in rows)):>14}"
            f"{100 * dd(rows):>+9.1f} ({100 * d1:+.1f} to {100 * d2:+.1f})")
    say("")
    say("3. By kind of moment, all players' non-ahead moments pooled: kill and life, ahead / logged / hold")
    for kind in ("spawn", "crossing"):
        rows = [r for r in allrows if r["chose"] != "ahead" and r["kind"] == kind]
        if rows:
            say(f"  {kind:9} n={len(rows):4}  kill {pct(mean(r['ahead']['target_killed'] for r in rows))} / "
                f"{pct(mean(r['logged']['target_killed'] for r in rows))} / {pct(mean(r['hold']['target_killed'] for r in rows))}"
                f"   life {pct(mean(r['ahead']['died'] for r in rows))} / {pct(mean(r['logged']['died'] for r in rows))} / "
                f"{pct(mean(r['hold']['died'] for r in rows))}")
    for gap in ((0, 2), (2, 4), (4, 6.01)):
        rows = [r for r in allrows if r["chose"] != "ahead" and r["kind"] == "crossing" and gap[0] <= r["gap"] < gap[1]]
        if rows:
            say(f"  crossing, {gap[0]}-{gap[1]:.0f} cells from the line: n={len(rows):4}  kill ahead "
                f"{pct(mean(r['ahead']['target_killed'] for r in rows))}, logged {pct(mean(r['logged']['target_killed'] for r in rows))}")
    (OUT / "ahead_whatif.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


def duel_report():
    L = []
    say = L.append
    say("Duels replayed (duel_whatif.py): an enemy faces the player exactly lined up, gun ready, no bullet on the way. Over")
    say("1.5 s (three answers): 'life' = the player's tank destroyed; 'hits' = the enemy's hits from the player's bullets;")
    say("'killed' = destroyed by one. shoot = stay facing it and fire, three times; step = DANGER's first way out, then stay.")
    say("")
    allrows = []
    for p in PLAYERS:
        allrows += [dict(r) for r in load("duel_whatif", p) if r["check"] and "step" in r]
    for label, sel in (("armor, 4 hp", lambda r: r["type"] == "armor" and r["hp"] == 4),
                       ("armor, 2-3 hp", lambda r: r["type"] == "armor" and 2 <= r["hp"] <= 3),
                       ("1 hp", lambda r: r["hp"] == 1)):
        rows = [r for r in allrows if sel(r)]
        if not rows:
            continue
        dd = lambda s: mean(r["shoot"]["died"] - r["step"]["died"] for r in s)
        d1, d2 = cluster_ci(rows, dd)
        say(f"{label} (all players' moments, n={len(rows)}): life shoot {pct(mean(r['shoot']['died'] for r in rows))}, step "
            f"{pct(mean(r['step']['died'] for r in rows))}, difference {100 * dd(rows):+.1f} points ({100 * d1:+.1f} to "
            f"{100 * d2:+.1f}); hits shoot {mean(r['shoot']['target_hits'] for r in rows):.2f}, step "
            f"{mean(r['step']['target_hits'] for r in rows):.2f}; killed shoot {pct(mean(r['shoot']['target_killed'] for r in rows))}, "
            f"step {pct(mean(r['step']['target_killed'] for r in rows))}")
    say("")
    say("As played (the 'real' replay), armor 2+ hp, by what the player chose: life / hits / killed")
    for p in PLAYERS:
        rows = [r for r in allrows if r["player"] == p and r["type"] == "armor" and r["hp"] >= 2]
        parts = []
        for c in ("shoot", "step", "other"):
            s = [r for r in rows if r["chose"] == c]
            if s:
                parts.append(f"{c} n={len(s)}: {pct(mean(r['real']['died'] for r in s))} / {mean(r['real']['target_hits'] for r in s):.2f}"
                             f" / {pct(mean(r['real']['target_killed'] for r in s))}")
        say(f"  {p:7}" + ";  ".join(parts))
    (OUT / "duel_whatif.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    ahead_report()
    print()
    duel_report()
