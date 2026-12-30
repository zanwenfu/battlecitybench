"""Part B of research_notes/model_vs_script_plan_2026-11-14.md: the measures over branch_run.py's outputs (free).

    python3 -I results/2026-11-14-model-vs-script/tools/branch_report.py OUTDIR [PLAYER ...]     # repo root

Checks first (games dropped with their reason, re-rendered text mismatches, determinism), then per player: agreement
with the script, overall and by what the script was doing; then, per game, over the departures, model branch minus
script branch at the end of the window (3 s main: the departed answer and 5 script answers; 6 s also shown; a game that
ends inside the window counts at its end): kills gained / lost / net, lives saved / cost / net, lost eagles net; the
net also by what the script was doing. Intervals: maps resampled (10,000 draws, seed 1), a map's three games together.
Writes OUTDIR/branch_report.txt.
"""
import json
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import boot, fmt  # noqa: E402

PLAYERS = ["Opus", "Sol", "Sonnet", "Haiku", "Luna", "GLM"]
KINDS = ["dodge", "right now", "clear shot", "firing spot", "power-up", "nothing to follow", "other"]
WINDOWS = {"3 s": 6, "6 s": 12}


def at(branch, w):
    """Kills, lives lost and whether the eagle was lost, w answers into the branch (or at the game's end)."""
    e = branch[min(w, len(branch)) - 1]
    eagle = any(x[2] == "eagle" for x in branch[:w])
    return e[0], e[1], eagle


def main(outdir, players):
    outdir = Path(outdir)
    L = []
    say = L.append
    say("Part B. Every answer that differs from the help-only script, replayed both ways; both branches then go on with the script.")
    say("")
    games, rows = {}, {}
    for p in players:
        games[p] = [json.loads(x) for f in sorted(outdir.glob(f"games_{p}*.jsonl")) for x in open(f)]
        rows[p] = [json.loads(x) for f in sorted(outdir.glob(f"branch_{p}*.jsonl")) for x in open(f)]
        keys = [(g["map"], g["variation"]) for g in games[p]]
        assert len(keys) == len(set(keys)), f"{p}: a game appears in two chunks"
    say("Checks:")
    for p in players:
        bad = [g for g in games[p] if g["error"]]
        n = len(rows[p])
        rm = sum(not r["render_same"] for r in rows[p])
        say(f"  {p:7} games {len(games[p])}, dropped {len(bad)}{' ' + str([(g['map'], g['variation'], g['error']) for g in bad]) if bad else ''}; "
            f"departures replayed {n}; re-rendered text gives another script answer at {rm} ({100 * rm / max(n, 1):.1f}%); "
            f"determinism checks {sum(g['null_checks'] for g in games[p])}, failed {sum(g['null_fail'] for g in games[p])}")
    say("")
    say("B1. Agreement with the script (same drive direction or final facing, same fire), share of answers:")
    say(f"  {'player':8}{'answers':>9}{'agree':>7}" + "".join(f"{k:>19}" for k in KINDS))
    for p in players:
        ok = [g for g in games[p] if not g["error"]]
        tot = sum(g["answers"] for g in ok)
        same = sum(g["same"] for g in ok)
        cells = []
        for k in KINDS:
            n = sum(g["by_kind"].get(k, [0, 0])[0] for g in ok)
            s = sum(g["by_kind"].get(k, [0, 0])[1] for g in ok)
            cells.append(f"{100 * s / n:.0f}% of {n / len(ok):.1f}/g" if n else "-")
        say(f"  {p:8}{tot / len(ok):>9.1f}{100 * same / tot:>6.0f}%" + "".join(f"{c:>19}" for c in cells))
    say("  (x% of y/g: the model agrees on x% of the y answers a game where the script was doing that)")
    for wname, w in WINDOWS.items():
        say("")
        say(f"B2-B4. Model branch minus script branch over {wname}, summed over a game's departures, per game:")
        say(f"  {'player':8}{'departures':>11}{'kills gained':>13}{'kills lost':>11}{'net kills':>28}{'lives saved':>12}{'lives cost':>11}{'net lives':>28}{'net eagles':>12}")
        per_kind = {}
        for p in players:
            ok = {(g["map"], g["variation"]) for g in games[p] if not g["error"]}
            G = {k: defaultdict(float) for k in ok}
            for r in rows[p]:
                key = (r["map"], r["variation"])
                if key not in G:
                    continue
                mk, ml, me = at(r["M"], w)
                sk, sl, se = at(r["S"], w)
                dk, dl, de = mk - sk, ml - sl, int(me) - int(se)
                g = G[key]
                g["departures"] += 1
                g["gained"] += max(dk, 0)
                g["lost"] += max(-dk, 0)
                g["net kills"] += dk
                g["saved"] += max(-dl, 0)
                g["cost"] += max(dl, 0)
                g["net lives"] += dl
                g["net eagles"] += de
                g["k " + r["kind"]] += dk
                g["l " + r["kind"]] += dl
            maps = sorted({k[0] for k in G})
            per_map = defaultdict(lambda: defaultdict(float))  # map -> field -> sum over its games; "_n" = games
            for k, g in G.items():
                per_map[k[0]]["_n"] += 1
                for f, v in g.items():
                    per_map[k[0]][f] += v

            def mean(f, ms, per_map=per_map):
                """The mean over the games of the maps drawn (a map drawn twice counts its games twice)."""
                return sum(per_map[m][f] for m in ms) / sum(per_map[m]["_n"] for m in ms)

            m = lambda f: mean(f, maps)  # noqa: E731
            nk = lambda ms: mean("net kills", ms)  # noqa: E731
            nl = lambda ms: mean("net lives", ms)  # noqa: E731
            say(f"  {p:8}{m('departures'):>11.1f}{m('gained'):>13.2f}{m('lost'):>11.2f}{fmt(nk(maps), boot(maps, nk)[0.95]):>28}"
                f"{m('saved'):>12.2f}{m('cost'):>11.2f}{fmt(nl(maps), boot(maps, nl)[0.95]):>28}{m('net eagles'):>+12.3f}")
            per_kind[p] = {k: (m("k " + k), m("l " + k)) for k in KINDS}
        say("")
        say(f"  Net kills / net lives a game over {wname}, by what the script was doing at the departed answer:")
        say(f"  {'player':8}" + "".join(f"{k:>20}" for k in KINDS))
        for p in players:
            say(f"  {p:8}" + "".join(f"{per_kind[p][k][0]:>+10.2f} /{per_kind[p][k][1]:>+7.2f}  " for k in KINDS))
    (outdir / "branch_report.txt").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:] or PLAYERS)
