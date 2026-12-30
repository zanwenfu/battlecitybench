"""(c) Talk: lost bases beside standing still, and whether hold requests come before lost bases. Rule: ../reanalyses.md,
part (c), written before this ran. Free: saved game records only; no game is played and no model is called.

    nice -n 10 python3 -I results/2026-12-07-claims-table/tools/talk_holds.py SCRATCH_DIR      # repo root

SCRATCH_DIR must be empty or absent; the archives are extracted there (about 300 MB). Delete it afterwards.

c1 reproduces part 2 of results/2026-11-18-review4-checks/tools/review4_checks.py (same loaders, same seed) and splits the
base-lost counts and standing still by seed. c2: the hold share (reader-turns whose message read is a hold request, the
listening check's classifier) in the last W turns of each talk game that lost its base, minus the pooled share at the same
turn numbers in the talk games that did not lose their base and were still being played; maps resampled.
"""
import collections
import importlib.util
import json
import operator
import random
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
R = ROOT / "results"
OUT = Path(__file__).resolve().parents[1] / "outputs"


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


RR = module("replication_report", R / "2026-11-17-talk-replication/tools/replication_report.py")
LC = module("listening", R / "2026-11-15-listening-check/tools/listening.py")
BOOT = 10_000


def boot(maps, fn, n=BOOT, seed=1):
    """As review4_checks.py: maps resampled, 95% percentile interval."""
    rnd = random.Random(seed)
    xs = sorted(fn([maps[rnd.randrange(len(maps))] for _ in maps]) for _ in range(n))
    return xs[int(0.025 * n)], xs[int(0.975 * n) - 1]


def load_pairs(scratch):
    """The 105 paired games, loaded exactly as review4_checks.py part 2 loads them."""
    talk = RR.load([RR.OUT_DIR / "rep_runs.tar.xz"], lambda n: "_seed7." in n or "_seed8." in n, scratch / "talk78")
    notalk = RR.load([R / "2026-11-15-haiku-team-power/outputs/haiku78_runs.tar.xz"], lambda n: "_seed7." in n or "_seed8." in n, scratch / "notalk78")
    talk.update(RR.load(RR.TALK6, lambda n: "-talk_" in n and "_seed6." in n, scratch / "talk6"))
    notalk.update(RR.load(RR.TALK6, lambda n: "-notalk_" in n and "_seed6." in n, scratch / "notalk6"))
    keys = sorted(talk)
    assert keys == sorted(notalk) and len(keys) == 105
    assert all(talk[k]["talk"] for k in keys) and not any(notalk[k]["talk"] for k in keys)
    return talk, notalk, keys


def c1(talk, notalk, keys):
    maps = sorted({m for m, _ in keys})
    by_map = {m: [k for k in keys if k[0] == m] for m in maps}
    L = ["## c1. Lost bases beside standing still (105 paired games; talk minus no talk; maps resampled, seed 1)", "",
         "Reproduces part 2 of results/2026-11-18-review4-checks (outputs/review4_checks.txt).", ""]
    for field, label in (("won", "wins"), ("eagle", "base lost"), ("dead", "both tanks out")):
        d = {m: sum(int(talk[k][field]) - int(notalk[k][field]) for k in by_map[m]) for m in maps}
        lo, hi = boot(maps, lambda ms: 100 * sum(d[m] for m in ms) / (3 * len(ms)))
        L.append(f"- {label}: talk {sum(int(talk[k][field]) for k in keys)}, no talk {sum(int(notalk[k][field]) for k in keys)} of 105; "
                 f"{100 * sum(d.values()) / 105:+.1f} points ({lo:+.1f} to {hi:+.1f})")
    games = [(m, "talk", talk[k]) for m in maps for k in by_map[m]] + [(m, "notalk", notalk[k]) for m in maps for k in by_map[m]]
    share = lambda g: 100 * g["still"] / g["field"]  # noqa: E731
    L.append(f"- standing still: talk {statistics.mean(share(g) for _, a, g in games if a == 'talk'):.1f}% of answers, "
             f"no talk {statistics.mean(share(g) for _, a, g in games if a == 'notalk'):.1f}% (mean of games)")
    groups = {}
    for m, a, g in games:
        groups.setdefault((m, a), []).append(g)

    def slope(ms, field):
        xs, ys = [], []
        for m in ms:
            for a in ("talk", "notalk"):
                gs = groups[(m, a)]
                mx = statistics.mean(share(g) for g in gs)
                my = statistics.mean(int(g[field]) for g in gs)
                xs += [share(g) - mx for g in gs]
                ys += [100 * (int(g[field]) - my) for g in gs]
        sxx = sum(x * x for x in xs)
        return 10 * sum(x * y for x, y in zip(xs, ys)) / sxx if sxx else 0.0

    L.append("- within map and arm, points of each outcome per 10 points of standing still (210 games):")
    for field, label in (("won", "won"), ("eagle", "base lost"), ("dead", "both tanks out")):
        lo, hi = boot(maps, lambda ms, f=field: slope(ms, f))
        L.append(f"  - {label}: {slope(maps, field):+.1f} ({lo:+.1f} to {hi:+.1f})")
    L += ["", "By seed (descriptive, no test):", "", "| Games | Base lost, talk | Base lost, no talk | Standing still, talk | Standing still, no talk |", "|---|---|---|---|---|"]
    for label, vs in (("Variation 6 (the first 35 pairs)", {6}), ("Variations 7-8 (the 70 new pairs)", {7, 8}), ("All 105", {6, 7, 8})):
        ks = [k for k in keys if k[1] in vs]
        L.append(f"| {label} | {sum(int(talk[k]['eagle']) for k in ks)} of {len(ks)} | {sum(int(notalk[k]['eagle']) for k in ks)} of {len(ks)} | "
                 f"{statistics.mean(share(talk[k]) for k in ks):.1f}% | {statistics.mean(share(notalk[k]) for k in ks):.1f}% |")
    return L


def reader_turns(path):
    """Per turn number: (hold, both, reader-turns) over the two tanks, as the listening check's rows: a tank on the field at
    turn t that has read its teammate's message from turn t-1, t from the game's second turn on."""
    recs = [json.loads(x) for x in path.read_text().splitlines() if x.strip()]
    turns = [r for r in recs if r["type"] == "turn"]
    summary = recs[-1]
    assert summary["type"] == "summary"
    assert [t["turn"] for t in turns] == list(range(1, len(turns) + 1)), path
    offsets = {t["tick"] - 30 * t["turn"] for t in turns}
    counts = {}
    for i in range(1, len(turns)):
        hold = both = n = 0
        for r in (0, 1):
            me = turns[i] if r == 0 else turns[i]["p2"]
            if not LC.on_field(me.get("prompt")):
                continue
            mate = (turns[i - 1]["p2"] if r == 0 else turns[i - 1]).get("message")
            c = LC.cue(mate, r)
            n += 1
            hold += c == "hold"
            both += c == "both"
        counts[turns[i]["turn"]] = (hold, both, n)
    return {"result": summary["result"], "last": len(turns), "counts": counts, "offsets": offsets}


def c2(scratch, talk, keys):
    games = {}
    for (m, v) in keys:
        path = next((scratch / ("talk6" if v == 6 else "talk78")).glob(f"{m}_{v}_*.jsonl"))
        games[(m, v)] = reader_turns(path)
        assert (games[(m, v)]["result"] == "eagle") == bool(talk[(m, v)]["eagle"]), (m, v)
    offsets = set().union(*(g["offsets"] for g in games.values()))
    lost = [k for k in keys if games[k]["result"] == "eagle"]
    ctrl = [k for k in keys if games[k]["result"] != "eagle"]
    maps = sorted({m for m, _ in keys})
    L = ["", "## c2. Do hold requests come before lost bases? (the 105 talk games)", "",
         f"Talk games that lost the base: {len(lost)}; other talk games (controls): {len(ctrl)}. "
         f"Tick minus 30 x turn takes the values {sorted(offsets)} across all turns, so a turn number is the same game time in every game.",
         f"Reader-turns in all 105 talk games: {sum(c[2] for g in games.values() for c in g['counts'].values())}; hold requests read: "
         f"{sum(c[0] for g in games.values() for c in g['counts'].values())} "
         f"({100 * sum(c[0] for g in games.values() for c in g['counts'].values()) / sum(c[2] for g in games.values() for c in g['counts'].values()):.1f}%); "
         f"'both' (hold and move in one message): {sum(c[1] for g in games.values() for c in g['counts'].values())}.", ""]
    rows = []
    for W in (20, 10, 40):
        for count_both in (False, True):
            if W != 20 and count_both:
                continue
            hv = (lambda c: c[0] + c[1]) if count_both else (lambda c: c[0])
            items = []  # per lost game: map, h (hold, n), control per map {m: (hold, n)}, own before-window (hold, n)
            no_ctrl = 0
            for k in lost:
                g = games[k]
                T = g["last"]
                window = [t for t in range(T - W + 1, T + 1) if t in g["counts"]]
                hk = (sum(hv(g["counts"][t]) for t in window), sum(g["counts"][t][2] for t in window))
                before = [t for t in g["counts"] if t < T - W + 1]
                own = (sum(hv(g["counts"][t]) for t in before), sum(g["counts"][t][2] for t in before))
                per_map = collections.defaultdict(lambda: [0, 0])
                for c in ctrl:
                    gc = games[c]
                    if gc["last"] < T:
                        continue
                    for t in window:
                        if t in gc["counts"]:
                            per_map[c[0]][0] += hv(gc["counts"][t])
                            per_map[c[0]][1] += gc["counts"][t][2]
                if hk[1] == 0 or sum(v[1] for v in per_map.values()) == 0:
                    no_ctrl += 1
                    continue
                items.append({"key": k, "h": hk, "ctrl": dict(per_map), "own": own,
                              "n_ctrl_games": sum(1 for c in ctrl if games[c]["last"] >= T)})

            idx = {m: i for i, m in enumerate(maps)}
            for it in items:  # control counts as lists over the maps, for fast weighted sums
                it["ch"] = [it["ctrl"].get(m, (0, 0))[0] for m in maps]
                it["cn"] = [it["ctrl"].get(m, (0, 0))[1] for m in maps]

            def stat(weights):
                """Mean over lost games (weighted by their map's count) of h_k - c_k, with controls from the drawn maps."""
                wl = [weights.get(m, 0) for m in maps]
                num = den = 0.0
                skipped = 0
                for it in items:
                    w = wl[idx[it["key"][0]]]
                    if not w:
                        continue
                    ch = sum(map(operator.mul, wl, it["ch"]))
                    cn = sum(map(operator.mul, wl, it["cn"]))
                    if cn == 0:
                        skipped += 1
                        continue
                    num += w * (it["h"][0] / it["h"][1] - ch / cn)
                    den += w
                return (100 * num / den if den else None), skipped

            def own_stat(weights):
                num = den = 0.0
                for it in items:
                    w = weights.get(it["key"][0], 0)
                    if w and it["own"][1]:
                        num += w * (it["h"][0] / it["h"][1] - it["own"][0] / it["own"][1])
                        den += w
                return 100 * num / den if den else None

            full = {m: 1 for m in maps}
            D, _ = stat(full)
            Down = own_stat(full)
            rnd = random.Random(1)
            draws, draws_own, empty, skipped_k = [], [], 0, 0
            for _ in range(BOOT):
                w = collections.Counter(maps[rnd.randrange(len(maps))] for _ in maps)
                x, sk = stat(w)
                skipped_k += sk
                if x is None:
                    empty += 1
                    continue
                draws.append(x)
                y = own_stat(w)
                if y is not None:
                    draws_own.append(y)
            draws.sort()
            draws_own.sort()
            ci = (draws[int(0.025 * len(draws))], draws[int(0.975 * len(draws)) - 1])
            ci_own = (draws_own[int(0.025 * len(draws_own))], draws_own[int(0.975 * len(draws_own)) - 1])
            h_mean = 100 * statistics.mean(it["h"][0] / it["h"][1] for it in items)
            c_mean = 100 * statistics.mean(sum(v[0] for v in it["ctrl"].values()) / sum(v[1] for v in it["ctrl"].values()) for it in items)
            own_mean = 100 * statistics.mean(it["own"][0] / it["own"][1] for it in items if it["own"][1])
            holds_in = sum(it["h"][0] for it in items)
            with_one = sum(1 for it in items if it["h"][0] > 0)
            rows.append({"W": W, "both_as_hold": count_both, "lost_games_used": len(items), "lost_games_dropped": no_ctrl,
                         "control_games_per_window_median": statistics.median(it["n_ctrl_games"] for it in items),
                         "hold_share_before_loss": h_mean, "hold_share_controls": c_mean, "D": D, "D_lo": ci[0], "D_hi": ci[1],
                         "hold_share_own_earlier": own_mean, "D_own": Down, "D_own_lo": ci_own[0], "D_own_hi": ci_own[1],
                         "holds_in_windows": holds_in, "reader_turns_in_windows": sum(it["h"][1] for it in items), "windows_with_a_hold": with_one,
                         "draws_without_lost_game": empty, "lost_games_skipped_in_draws": skipped_k})
    for r in rows:
        main = r["W"] == 20 and not r["both_as_hold"]
        verdict = ("more often before lost bases" if r["D_lo"] > 0 else "less often before lost bases" if r["D_hi"] < 0 else "no detectable difference")
        L += [f"### {'Main: ' if main else 'Beside it: '}W = {r['W']} turns ({r['W'] / 2:g} s){', both counted as hold' if r['both_as_hold'] else ''}", "",
              f"- Lost games used: {r['lost_games_used']} (dropped for no control: {r['lost_games_dropped']}); control games a window, median {r['control_games_per_window_median']:g}.",
              f"- Hold share in the last {r['W']} turns before a lost base: {r['hold_share_before_loss']:.1f}% (mean of games); at the same turns in the controls: {r['hold_share_controls']:.1f}%.",
              f"- D = {r['D']:+.1f} points ({r['D_lo']:+.1f} to {r['D_hi']:+.1f}). " + (f"Verdict (the rule's main statistic): {verdict}." if main else f"Reading: {verdict}."),
              f"- Within-game baseline: the same games' earlier turns {r['hold_share_own_earlier']:.1f}%; window minus earlier {r['D_own']:+.1f} points ({r['D_own_lo']:+.1f} to {r['D_own_hi']:+.1f}).",
              f"- Hold requests read in the windows: {r['holds_in_windows']} of {r['reader_turns_in_windows']} reader-turns; windows with at least one: {r['windows_with_a_hold']} of {r['lost_games_used']}.",
              f"- Bootstrap: draws with no lost game {r['draws_without_lost_game']}; lost games skipped in a draw for no control {r['lost_games_skipped_in_draws']}.", ""]
    return L, rows


def main(scratch):
    scratch = Path(scratch)
    assert not scratch.exists() or not any(scratch.iterdir()), "SCRATCH_DIR must be empty"
    talk, notalk, keys = load_pairs(scratch)
    L = ["# (c) Talk: lost bases beside standing still, and hold requests before lost bases (generated by tools/talk_holds.py)", "",
         "Rule: ../reanalyses.md, part (c). Exploratory, except standing still (held out and replicated).", ""]
    L += c1(talk, notalk, keys)
    L2, rows = c2(scratch, talk, keys)
    L += L2
    (OUT / "talk_holds.md").write_text("\n".join(L) + "\n")
    (OUT / "talk_holds.json").write_text(json.dumps(rows, indent=1) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main(*sys.argv[1:2])
