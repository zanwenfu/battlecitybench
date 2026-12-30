"""The search players against everyone else on the same games. No model called: it reads the per-game files. Paired by map; 95% ranges resample maps; exact sign-flip tests on per-map sums.
Run from the repo root: python results/2026-11-06-search-players/tools/compare.py [OUT.md]"""
import collections, csv, importlib.util, json, random, statistics, sys, tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("cmp", ROOT / "results/2026-11-04-hints-off/tools/compare.py")
cmp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cmp)
spec = importlib.util.spec_from_file_location("stats", ROOT / "results/2026-11-04-statistics/tools/stats.py")
rank_stats = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rank_stats)
MAPS, VARS = range(1, 36), (6, 7, 8)
KEYS = [(m, v) for m in MAPS for v in VARS]


def load(path, keys=None):
    out = {}
    for line in Path(path).read_text().splitlines():
        r = json.loads(line)
        out[(r["stage"], r["seed"])] = {"result": r["result"], "kills": r["kills"], "lives": r["lives_lost"], "seconds": r["game_seconds"], "as_predicted": r["as_predicted"], "problems": r["problems"]}
    assert keys is None or sorted(out) == sorted(keys), path
    return out


table1 = collections.defaultdict(dict)
with open(ROOT / "results/paper/per_game.csv", newline="") as f:
    for r in csv.DictReader(f):
        if r["table"] == "common105" and "Search" not in r["player"]:
            table1[r["player"]][(int(r["map"]), int(r["variation"]))] = {"result": r["result"], "kills": int(r["kills"]), "lives": int(r["lives_lost"]), "seconds": float(r["game_seconds"])}
ALL = {"Search that sees the future": load(HERE / "per-game/search-ahead.jsonl", KEYS), "Search that knows the enemies' plans": load(HERE / "per-game/search-plans.jsonl", KEYS), "Search, no enemy plans": load(HERE / "per-game/search-fair.jsonl", KEYS), **table1}
won = lambda g: float(g["result"] == "won")
eagle = lambda g: float(g["result"] == "eagle")
P = lambda p: "under 0.0001" if p < 0.0001 else f"{p:.4f}"
kills = lambda g: g["kills"]


def by_map(a, b, value, keys=KEYS):
    out = collections.defaultdict(list)
    for k in keys:
        out[k[0]].append(value(a[k]) - (value(b[k]) if b else 0))
    return out


def pair(a, b, value, keys=KEYS):
    d = by_map(a, b, value, keys)
    return sum(map(sum, d.values())) / len(keys), *cmp.boot(d), cmp.sign_flip([sum(v) for v in d.values()])


L = ["# The search players against everyone else", "", "The same 105 games: every map x variations 6-8, turn mode, one answer per 30 frames, 180 s. The settings were fixed on variations 1-3 before these games were played. "
     "Each search game went through the normal harness and its replay check. \"The same games\" means the same maps and starting seeds: once two players' answers differ, their dice differ too, so pairs are by map.", "",
     "| Player | Kills / game (95% by map) | Wins | Win rate (95% by map) | Eagle lost | Lives lost / game | Median s to win |", "|---|---|---|---|---|---|---|"]
for name, g in sorted(ALL.items(), key=lambda kv: -sum(x["kills"] for x in kv[1].values())):
    gs = [g[k] for k in KEYS]
    kc, wc = cmp.boot(by_map(g, None, kills)), cmp.boot(by_map(g, None, won))
    w = [x["seconds"] for x in gs if x["result"] == "won"]
    L.append(f"| {name} | {sum(x['kills'] for x in gs) / 105:.1f} ({kc[0]:.1f}-{kc[1]:.1f}) | {len(w)} | {100 * len(w) / 105:.0f}% ({100 * wc[0]:.0f}-{100 * wc[1]:.0f}%) | {sum(x['result'] == 'eagle' for x in gs)} | {sum(x['lives'] for x in gs) / 105:.2f} | {f"{statistics.median(w):.1f}" if w else '-'} |")
L += ["", "## Each player against the search without enemy plans, paired", "", "Player minus search; p is exact, uncorrected.", "", "| Player | Kills / game (95% by map), p | Wins / game (95% by map), p | Eagle lost / game (95% by map), p |", "|---|---|---|---|"]
for name in ("Claude Opus 5.5", "gpt-6.1-sol", "Built-in game AI", "gpt-6-luna", "Claude Haiku 5.5", "Claude Sonnet 5.5", "GLM 5 (open weights)", "TypeSafe Jev 1.14", "Hint follower, careful (baseline)", "Turret (baseline)"):
    c = [pair(ALL[name], ALL["Search, no enemy plans"], v) for v in (kills, won, eagle)]
    L.append(f"| {name} | " + " | ".join(f"{x[0]:+.2f} ({x[1]:+.2f} to {x[2]:+.2f}), {P(x[3])}" for x in c) + " |")
fresh = [(m, v) for m, v in KEYS if m > 4]
L += ["", "## Maps 5-35 only (the prompt was developed on maps 1-4)", "", "| Player | Kills / game | Wins |", "|---|---|---|"]
for name in ("Search that knows the enemies' plans", "Search, no enemy plans", "Claude Opus 5.5", "gpt-6.1-sol", "Hint follower, careful (baseline)"):
    L.append(f"| {name} | {sum(ALL[name][k]['kills'] for k in fresh) / len(fresh):.1f} | {sum(ALL[name][k]['result'] == 'won' for k in fresh)}/{len(fresh)} |")

# Do the same maps stop everyone?
stats = lambda name: [sum(ALL[name][(m, v)]["kills"] for v in VARS) / 3 for m in MAPS]
L += ["", "## Are the hard maps the same?", "", "Rank correlation of kills by map (35 maps).", "", "| | Opus | Sol | Careful script |", "|---|---|---|---|"]
for name in ("Search, no enemy plans", "Search that knows the enemies' plans", "Search that sees the future"):
    L.append(f"| {name} | " + " | ".join(f"{rank_stats.spearman(stats(name), stats(o)):+.2f}" for o in ("Claude Opus 5.5", "gpt-6.1-sol", "Hint follower, careful (baseline)")) + " |")

# The same checks on 210 games no setting saw, against the careful script.
fresh_path = HERE / "per-game/search-fair-fresh.jsonl"
if fresh_path.exists():
    FK = [(m, v) for m in MAPS for v in range(20, 26)]
    f = load(fresh_path, FK)
    careful = {}
    for line in (HERE / "per-game/careful-fresh.jsonl").read_text().splitlines():
        r = json.loads(line)
        careful[(r["stage"], r["seed"])] = {"result": r["result"], "kills": r["kills"], "lives": r["lives_lost"]}
    c = [pair(f, careful, v, FK) for v in (kills, won, eagle)]
    L += ["", "## 210 fresh games (every map x variations 20-25) against the careful script", "", f"Search, no enemy plans: {sum(x['kills'] for x in f.values()) / 210:.2f} kills, {sum(x['result'] == 'won' for x in f.values())} wins, eagle lost {sum(x['result'] == 'eagle' for x in f.values())}. "
          f"Careful script: {sum(x['kills'] for x in careful.values()) / 210:.2f}, {sum(x['result'] == 'won' for x in careful.values())}, {sum(x['result'] == 'eagle' for x in careful.values())}. "
          f"Differences: kills {c[0][0]:+.2f} ({c[0][1]:+.2f} to {c[0][2]:+.2f}), p {P(c[0][3])}; wins a game {c[1][0]:+.3f} ({c[1][1]:+.3f} to {c[1][2]:+.3f}), p {P(c[1][3])}; eagle lost a game {c[2][0]:+.3f} ({c[2][1]:+.3f} to {c[2][2]:+.3f}), p {P(c[2][3])}."]

# What computing buys on these 105 games, and a search that knows only what the rules text says.
per = lambda name: {(r["stage"], r["seed"]): r for r in map(json.loads, (HERE / f"per-game/{name}.jsonl").read_text().splitlines())}
per_lines = lambda name: map(json.loads, (HERE / f"per-game/{name}.jsonl").read_text().splitlines())
as_game = lambda name, keys=KEYS: load(HERE / f"per-game/{name}.jsonl", keys)
cpu = lambda name: sum(r["search_seconds"] for r in per(name).values()) / sum(r["turns"] for r in per(name).values())


def range90(a, b, value, keys=KEYS):
    d, rng = by_map(a, b, value, keys), random.Random(0)
    maps = sorted(d)
    draws = sorted(sum(x for m in (rng.choice(maps) for _ in maps) for x in d[m]) / len(keys) for _ in range(10000))
    return draws[500], draws[9499]


CURVE = [("No enemy plans", 1, "curve-k1"), ("No enemy plans", 3, "curve-k3"), ("No enemy plans", 5, "curve-k5"), ("No enemy plans", 12, "curve-k12"), ("No enemy plans", 20, "search-fair"), ("No enemy plans", 50, "curve-k50"), ("No enemy plans", 100, "curve-k100"), ("Rules text only", 20, "search-rules"), ("Rules text only", 50, "curve-rules-k50"), ("Rules text only", 100, "curve-rules-k100")]
curve = {name: as_game(name) for *_, name in CURVE}
tests = [pair(ALL[m], curve[name], kills) for m in ("Claude Opus 5.5", "gpt-6.1-sol") for *_, name in CURVE]
holm_c = cmp.holm([x[3] for x in tests])
L += ["", "## What computing buys: the same 105 games at more futures", "", "Each answer tries all 50 answers against this many random futures, looking 6 answers ahead: 9,000 simulated frames an answer per future. None of these settings was chosen on these games: the sizes were set in advance and each was run once. 20 futures is the locked setting; the other rows came after it. Model minus search, paired by map; Holm over these 20 tests.", "",
      "| Knows | Futures | Simulated frames an answer | Kills / game (95% by map) | Wins | Eagle lost | Lives lost / game | CPU s an answer | Opus minus it (95% by map), Holm | Sol minus it (95% by map), Holm |", "|---|---|---|---|---|---|---|---|---|---|"]
n = len(CURVE)
for i, (who, k, name) in enumerate(CURVE):
    g = curve[name]
    kc = cmp.boot(by_map(g, None, kills))
    cell = lambda x, q: f"{x[0]:+.2f} ({x[1]:+.2f} to {x[2]:+.2f}), {P(q)}"
    L.append(f"| {who} | {k} | {9000 * k:,} | {sum(x['kills'] for x in g.values()) / 105:.2f} ({kc[0]:.1f}-{kc[1]:.1f}) | {sum(x['result'] == 'won' for x in g.values())} | {sum(x['result'] == 'eagle' for x in g.values())} | {sum(x['lives'] for x in g.values()) / 105:.2f} | {cpu(name):.2f} | {cell(tests[i], holm_c[i])} | {cell(tests[n + i], holm_c[n + i])} |")
top = [(k, name) for who, k, name in CURVE if who == "No enemy plans"]
L += ["", f"Rank correlation of futures with kills over the seven no-plans rows: {rank_stats.spearman([k for k, _ in top], [sum(x['kills'] for x in curve[name].values()) for _, name in top]):+.2f}. The curve isn't smooth (5 futures above 12), which shows the noise in 105 games.",
      "From 20 to 100 futures: " + ", ".join(f"{label} {x[0]:+.2f} ({x[1]:+.2f} to {x[2]:+.2f}), p {P(x[3])}" for label, x in (("kills", pair(curve["curve-k100"], curve["search-fair"], kills)), ("wins a game", pair(curve["curve-k100"], curve["search-fair"], won)), ("eagle lost a game", pair(curve["curve-k100"], curve["search-fair"], eagle)))) + "."]

# What each kind of knowledge is worth, by steps. The computing differs between steps, as noted.
rules_t, fresh_rules = curve["search-rules"], load(HERE / "per-game/search-rules-fresh.jsonl", [(m, v) for m in MAPS for v in range(20, 26)])
L += ["", "## What knowledge buys", "", "\"Rules text only\" replaces each enemy in the copies with a brain written from the rules text alone (`DescribedBrain` in `tools/game.ts`; its numbers were set once before any game), and redraws spawn timers, spawn columns and gun cooldowns the text doesn't show. It keeps the perfect physics and the sub-cell bricks, and the order of the enemies to come, which the text shows. It is one reading of the text, not the only one.", "",
      "| Step | Kills / game | Wins | Eagle lost | Gain over the step before (95% by map), p |", "|---|---|---|---|---|"]
steps = [("Rules text only, 20 futures", rules_t), ("Enemy code, timers and cooldowns as well, 20 futures", curve["search-fair"]), ("The enemies' current plans as well, 5 futures, 8 ahead", ALL["Search that knows the enemies' plans"]), ("The game's dice as well, width 30", ALL["Search that sees the future"])]
for i, (label, g) in enumerate(steps):
    x = pair(g, steps[i - 1][1], kills) if i else None
    L.append(f"| {label} | {sum(y['kills'] for y in g.values()) / 105:.2f} | {sum(y['result'] == 'won' for y in g.values())} | {sum(y['result'] == 'eagle' for y in g.values())} | {f'{x[0]:+.2f} ({x[1]:+.2f} to {x[2]:+.2f}), {P(x[3])}' if x else '-'} |")
if fresh_path.exists():
    x, y = pair(f, fresh_rules, kills, FK), pair(fresh_rules, careful, kills, FK)
    L += ["", f"On the 210 fresh games: rules text only {sum(g['kills'] for g in fresh_rules.values()) / 210:.2f} kills, {sum(g['result'] == 'won' for g in fresh_rules.values())} wins, eagle lost {sum(g['result'] == 'eagle' for g in fresh_rules.values())}. The enemy code and timers are worth {x[0]:+.2f} ({x[1]:+.2f} to {x[2]:+.2f}), p {P(x[3])}. Against the careful script {y[0]:+.2f} ({y[1]:+.2f} to {y[2]:+.2f}), p {P(y[3])}. On practice games (variations 1-3): {sum(r['kills'] for r in per('tune-rules').values()) / 105:.2f} kills, {sum(r['result'] == 'won' for r in per('tune-rules').values())} wins."]
L += ["", "Each player against the rules-text search at 20 futures, paired by map; Holm over each column:", "", "| Player | Kills / game (95% by map), Holm | Wins / game (95% by map), Holm | Eagle lost / game (95% by map), Holm |", "|---|---|---|---|"]
names = ("Claude Opus 5.5", "gpt-6.1-sol", "Built-in game AI", "gpt-6-luna", "Claude Haiku 5.5", "Claude Sonnet 5.5", "GLM 5 (open weights)", "TypeSafe Jev 1.14", "Hint follower, careful (baseline)", "Turret (baseline)")
cols = [[pair(ALL[n], rules_t, v) for n in names] for v in (kills, won, eagle)]
qs = [cmp.holm([x[3] for x in c]) for c in cols]
for i, name in enumerate(names):
    L.append(f"| {name} | " + " | ".join(f"{c[i][0]:+.2f} ({c[i][1]:+.2f} to {c[i][2]:+.2f}), {P(q[i])}" for c, q in zip(cols, qs)) + " |")

# Any statement that two players are level needs a bound. These are the pairs the write-ups have been tempted to call level.
L += ["", "## How close is \"level\"?", "", "Two one-sided tests at 5% amount to the 90% range lying inside a chosen bound. No bound was fixed before these games were seen, so nothing here is a planned test of equivalence. A bound of 1 kill is 5% of the cap; the smallest difference 35 maps can detect is about 1.5-1.9 kills.", "",
      "| Pair | Difference | 90% by map | Smallest bound it fits | Inside 1 kill? | Inside 2 kills? |", "|---|---|---|---|---|---|"]
for label, a, b in (("Opus, search at 20 futures", ALL["Claude Opus 5.5"], curve["search-fair"]), ("Sol, search at 20 futures", ALL["gpt-6.1-sol"], curve["search-fair"]), ("Opus, search at 50 futures", ALL["Claude Opus 5.5"], curve["curve-k50"]), ("Sol, search at 50 futures", ALL["gpt-6.1-sol"], curve["curve-k50"]), ("Opus, Sol", ALL["Claude Opus 5.5"], ALL["gpt-6.1-sol"]), ("Opus, built-in AI", ALL["Claude Opus 5.5"], ALL["Built-in game AI"]),
                    ("Luna, careful script", ALL["gpt-6-luna"], ALL["Hint follower, careful (baseline)"]), ("Haiku, careful script", ALL["Claude Haiku 5.5"], ALL["Hint follower, careful (baseline)"]), ("Sonnet, careful script", ALL["Claude Sonnet 5.5"], ALL["Hint follower, careful (baseline)"]),
                    ("Luna, tank", ALL["gpt-6-luna"], ALL["Turret (baseline)"]), ("Haiku, tank", ALL["Claude Haiku 5.5"], ALL["Turret (baseline)"]), ("Sonnet, tank", ALL["Claude Sonnet 5.5"], ALL["Turret (baseline)"])):
    x, r = pair(a, b, kills), range90(a, b, kills)
    bound = max(abs(r[0]), abs(r[1]))
    L.append(f"| {label} | {x[0]:+.2f} | {r[0]:+.2f} to {r[1]:+.2f} | {bound:.2f} | {'yes' if bound < 1 else 'no'} | {'yes' if bound < 2 else 'no'} |")

# Real time: the search without enemy plans with each answer held back, against the scripts and the models.
rt_paths = [HERE / f"per-game/search-fair-delay-{n}.jsonl" for n in (15, 30, 60, 120, 240, 480, 960)]
if rt_paths:
    RK = [(m, 6) for m in MAPS]
    DS = (0.25, 0.5, 1.0, 2.0, 4.0, 8.0, 16.0)
    rt = collections.defaultdict(dict)
    for line in (line for path in rt_paths for line in path.read_text().splitlines()):
        r = json.loads(line)
        rt[r["delay_s"]][(r["stage"], r["seed"])] = r
    old = collections.defaultdict(dict)
    for line in (ROOT / "results/2026-11-05-realtime-delay/per-game/delay-curve.jsonl").read_text().splitlines():
        r = json.loads(line)
        old[(r["policy"], r["delay_s"])][(r["stage"], r["seed"])] = r
    row = lambda name, get: f"| {name} | " + " | ".join(get(d) for d in DS) + " |"
    mk = lambda g: f"{sum(x['kills'] for x in g.values()) / 35:.2f}"
    mw = lambda g: str(sum(x["result"] == "won" for x in g.values()))
    me = lambda g: str(sum(x["result"] == "eagle" for x in g.values()))
    L += ["", "## Real time: each answer held back a fixed time", "", "The same 35 games (every map x variation 6). The search's thinking costs no game time: the delay is the only cost, as for the scripts. Its games ran on a game clock, the scripts' on the wall clock.", "",
          "| Player | " + " | ".join(f"{d:g} s" for d in DS) + " |", "|---|" + "---|" * len(DS)]
    L.append(row("Search, no enemy plans, kills / game", lambda d: mk(rt[d])))
    L.append(row("Search, no enemy plans, wins", lambda d: mw(rt[d])))
    L.append(row("Search, no enemy plans, eagle lost", lambda d: me(rt[d])))
    L.append(row("Never-moving tank, kills / game", lambda d: mk(old[("turret", d)])))
    L.append(row("Careful script, kills / game", lambda d: mk(old[("hint-safe", d)])))
    L += ["", "The search without enemy plans against the never-moving tank at the same delay, paired by map; Holm over these seven:", "", "| Delay | Kills / game (95% by map) | p | Holm |", "|---|---|---|---|"]
    xs = [pair({k: {"kills": v["kills"]} for k, v in rt[d].items()}, {k: {"kills": v["kills"]} for k, v in old[("turret", d)].items()}, kills, RK) for d in DS]
    for d, x, q in zip(DS, xs, cmp.holm([x[3] for x in xs])):
        L.append(f"| {d:g} s | {x[0]:+.2f} ({x[1]:+.2f} to {x[2]:+.2f}) | {P(x[3])} | {P(q)} |")

    # Each model against the search without enemy plans at the delay nearest its own answer time (the seconds are those of results/2026-11-05-realtime-delay/tools/analyse.py).
    realtime = collections.defaultdict(dict)
    with open(ROOT / "results/paper/per_game.csv", newline="") as f:
        for r in csv.DictReader(f):
            if r["table"] == "realtime35" and r["variation"] == "6":
                realtime[r["player"]][(int(r["map"]), 6)] = {"kills": int(r["kills"])}
    low = collections.defaultdict(dict)
    for archive in (ROOT / "results/2026-11-05-realtime-low/logs").glob("*.tar.xz"):
        with tarfile.open(archive) as t:
            for m in t.getmembers():
                if m.name.endswith(".jsonl"):
                    s = json.loads(t.extractfile(m).read().decode().splitlines()[-1])
                    if s.get("result") != "error":
                        low[next(k for k in ("opus", "sol", "haiku", "luna") if f"-{k}_" in m.name)][(int(s["stage"]), 6)] = {"kills": sum(s["kills"].values())}
    near = lambda x: min(DS, key=lambda d: abs(d - x))
    turn_kills = {n: {k: ALL[n][k]["kills"] for k in RK} for n in realtime}
    players = [(n, e, s, realtime[n]) for n, e, s in (("Claude Opus 5.5", "medium", 7.5), ("gpt-6.1-sol", "medium", 3.8), ("gpt-6-luna", "medium", 15.5), ("Claude Haiku 5.5", "medium", 3.4), ("Claude Sonnet 5.5", "medium", 1.7), ("GLM 5 (open weights)", "none set", 1.6), ("TypeSafe Jev 1.14", "none", 0.2))]
    players += [(n, "low", s, low[w]) for n, w, s in (("Claude Opus 5.5", "opus", 2.3), ("gpt-6.1-sol", "sol", 3.1), ("gpt-6-luna", "luna", 3.5), ("Claude Haiku 5.5", "haiku", 1.1))]
    assert all(sorted(g) == RK for *_, g in players)
    diffs = [pair(g, rt[near(s)], kills, RK) for _, _, s, g in players]
    L += ["", "Each model against the search without enemy plans at the delay nearest its own answer time, paired by map; model minus search; Holm over these tests:", "", "| Model and effort | Seconds an answer | Search's delay | Model's kills | Search's kills | Difference (95% by map) | p | Holm |", "|---|---|---|---|---|---|---|---|"]
    for (n, e, s, g), x, q in zip(players, diffs, cmp.holm([x[3] for x in diffs])):
        L.append(f"| {n}, {e} | {s} | {near(s):g} s | {mk(g):s} | {mk(rt[near(s)]):s} | {x[0]:+.2f} ({x[1]:+.2f} to {x[2]:+.2f}) | {P(x[3])} | {P(q)} |")

    # Each model against the never-moving tank at the same delay, and how far turn-mode rank predicts real-time rank.
    tank = [pair(g, {k: {"kills": v["kills"]} for k, v in old[("turret", near(s))].items()}, kills, RK) for _, _, s, g in players]
    L += ["", "Each model against the never-moving tank at the delay nearest its own answer time, paired by map; Holm over these tests:", "", "| Model and effort | Tank's delay | Model's kills | Tank's kills | Difference (95% by map) | Holm |", "|---|---|---|---|---|---|"]
    for (n, e, s, g), x, q in zip(players, tank, cmp.holm([x[3] for x in tank])):
        L.append(f"| {n}, {e} | {near(s):g} s | {mk(g)} | {mk(old[('turret', near(s))])} | {x[0]:+.2f} ({x[1]:+.2f} to {x[2]:+.2f}) | {P(q)} |")
    seven = players[:7]
    L += ["", f"Rank correlation of turn-mode kills (these 35 games) with real-time kills, the seven models at their main setting: {rank_stats.spearman([sum(turn_kills[n][k] for k in RK) for n, *_ in seven], [sum(g[k]['kills'] for k in RK) for *_, g in seven]):+.2f}."]

    # The fall from turn mode, on both scales. Not planned in advance. They disagree, which is the finding: no reading of "the fall" holds on its own.
    random.seed(1)
    turn = lambda name: {k: ALL[name][k] for k in RK}
    def kept(g, base, keys):
        return sum(g[k]["kills"] for k in keys) / sum(base[k]["kills"] for k in keys)
    L += ["", "The fall from turn mode on these 35 games, on two scales (exploratory; the two scales disagree, so neither is a finding). Share kept is real-time kills over turn-mode kills. The low-effort rows start from the medium-effort turn games, so they mix effort with delay. The search can always stand and fire, worth about 10 kills, so its fall has a floor.", "",
          "| Model and effort | Model, turn to real time | Search, turn to that delay | Fall minus search's fall, kills (95% by map), Holm | Model's share kept over search's (95% by map) |", "|---|---|---|---|---|"]
    falls = [{k: {"kills": (g[k]["kills"] - turn(n)[k]["kills"]) - (rt[near(s)][k]["kills"] - turn("Search, no enemy plans")[k]["kills"])} for k in RK} for n, _, s, g in players]
    diffs = [pair(d, None, kills, RK) for d in falls]
    for (n, e, s, g), x, q in zip(players, diffs, cmp.holm([x[3] for x in diffs])):
        ref, base, sb = rt[near(s)], turn(n), turn("Search, no enemy plans")
        ratio = lambda keys: kept(g, base, keys) / kept(ref, sb, keys)
        draws = sorted(ratio([(m, 6) for m in random.choices(list(MAPS), k=35)]) for _ in range(10000))
        L.append(f"| {n}, {e} | {mk(base)} to {mk(g)} | {mk(sb)} to {mk(ref)} | {x[0]:+.2f} ({x[1]:+.2f} to {x[2]:+.2f}), {P(q)} | {ratio(RK):.2f} ({draws[250]:.2f}-{draws[9750]:.2f}) |")

    # Thinking limited to what the delay allows, knowledge limited to the rules text, and a plain script that stands and aims.
    limited = {d: per(f"rt-budget-{round(d * 60)}") for d in DS}
    rules_rt = {d: per(f"rt-rules-{round(d * 60)}") for d in DS}
    aim = {d: per(f"rt-aim-{round(d * 60)}") for d in DS}
    futures = lambda d: max(1, int(1000 * d // max(180, 3 * (round(d * 60) + 1))))
    tank_at = lambda d: {k: {"kills": v["kills"]} for k, v in old[("turret", d)].items()}
    L += ["", "## Real time with thinking limited to what the delay allows", "", "The search above spends 3-17 times the thinking its delay allows, for free. Here it gets 50,000 simulated frames for each second of delay, which is what one cluster core delivered (43,000-59,000 measured), so up to 1 s a longer delay buys more futures; from 1 s up it stays at 5 and buys a longer look-ahead. The same 35 games. \"Rules text only\" is the search of the section above. \"Aim\" is a plain script: stand, face the nearest enemy, fire unless that line reaches your own eagle; it reads the game state, not the text. Its first version lost the eagle 8 of 8 practice games, so the eagle rule was added, once, before these games.", "",
          "| Player | " + " | ".join(f"{d:g} s" for d in DS) + " |", "|---|" + "---|" * len(DS)]
    L.append(row("Limited search, futures an answer", lambda d: str(futures(d))))
    for label, g in (("Search, no enemy plans, free thinking", rt), ("Search, no enemy plans, limited", limited), ("Search, rules text only, limited", rules_rt), ("Aim script", aim)):
        L.append(row(f"{label}, kills / game", lambda d: mk(g[d])))
        L.append(row(f"{label}, wins", lambda d: mw(g[d])))
        L.append(row(f"{label}, eagle lost", lambda d: me(g[d])))
    L.append(row("Never-moving tank, kills / game", lambda d: mk(old[("turret", d)])))
    fam = [[pair({k: {"kills": v["kills"]} for k, v in g[d].items()}, tank_at(d), kills, RK) for d in DS] for g in (limited, rules_rt, aim)]
    hs = [cmp.holm([x[3] for x in c]) for c in fam]
    L += ["", "Against the never-moving tank at the same delay, paired by map; Holm over each column's seven:", "", "| Delay | Limited search minus tank (95% by map), Holm | Rules-text search minus tank (95% by map), Holm | Aim script minus tank (95% by map), Holm |", "|---|---|---|---|"]
    for i, d in enumerate(DS):
        L.append(f"| {d:g} s | " + " | ".join(f"{c[i][0]:+.2f} ({c[i][1]:+.2f} to {c[i][2]:+.2f}), {P(q[i])}" for c, q in zip(fam, hs)) + " |")

    # The same delays as each model's own games, answer by answer.
    code = lambda n, e: {"Claude Opus 5.5": "opus", "gpt-6.1-sol": "sol", "gpt-6-luna": "luna", "Claude Haiku 5.5": "haiku", "Claude Sonnet 5.5": "sonnet", "GLM 5 (open weights)": "glm5", "TypeSafe Jev 1.14": "jev"}[n] + ("-low" if e == "low" else "")
    seq = [per(f"rt-seq-{code(n, e)}") for n, e, *_ in players]
    seq_r = [per(f"rt-rules-seq-{code(n, e)}") for n, e, *_ in players]
    plain = lambda g: {k: {"kills": v["kills"]} for k, v in g.items()}
    d1 = [pair(p[3], plain(a), kills, RK) for p, a in zip(players, seq)]
    d2 = [pair(p[3], plain(a), kills, RK) for p, a in zip(players, seq_r)]
    h1, h2 = cmp.holm([x[3] for x in d1]), cmp.holm([x[3] for x in d2])
    L += ["", "## Each model against a search held to that model's own delays", "", "Each search game takes the delays of the model's game on that map, answer by answer, repeating them if its game runs longer, and is limited to the thinking those delays allow. Like the model, it isn't told the next delay: it plans for the mean of its last three, as the model's text says. Model minus search, paired by map; Holm over each comparison's eleven.", "",
          "| Model and effort | Model's kills | Search, no enemy plans | Model minus it (95% by map), Holm | Search, rules text only | Model minus it (95% by map), Holm | 90% range against rules text | Smallest bound |", "|---|---|---|---|---|---|---|---|"]
    for (n, e, s, g), a, b, x, y, q1, q2 in zip(players, seq, seq_r, d1, d2, h1, h2):
        r = range90(g, plain(b), kills, RK)
        L.append(f"| {n}, {e} | {mk(g)} | {mk(a)} | {x[0]:+.2f} ({x[1]:+.2f} to {x[2]:+.2f}), {P(q1)} | {mk(b)} | {y[0]:+.2f} ({y[1]:+.2f} to {y[2]:+.2f}), {P(q2)} | {r[0]:+.2f} to {r[1]:+.2f} | {max(abs(r[0]), abs(r[1])):.2f} |")
    avg = lambda gs: sum(sum(v["kills"] for v in g.values()) / 35 for g in gs) / len(gs)
    L += ["", f"Over the eleven settings, mean kills: models {avg([p[3] for p in players]):.2f}, search without enemy plans {avg(seq):.2f}, rules-text search {avg(seq_r):.2f}. Wins of 385: search without enemy plans {sum(int(mw(a)) for a in seq)}, rules-text search {sum(int(mw(a)) for a in seq_r)}. Eagle lost: {sum(int(me(a)) for a in seq)}, {sum(int(me(a)) for a in seq_r)}.",
          f"Rank correlation over the eleven settings of a model's kills with those of the search on its delays: {rank_stats.spearman([sum(p[3][k]['kills'] for k in RK) for p in players], [sum(a[k]['kills'] for k in RK) for a in seq]):+.2f}; with the rules-text search: {rank_stats.spearman([sum(p[3][k]['kills'] for k in RK) for p in players], [sum(a[k]['kills'] for k in RK) for a in seq_r]):+.2f}."]
    t1 = [pair(plain(a), tank_at(near(p[2])), kills, RK) for p, a in zip(players, seq)]
    t2 = [pair(plain(a), tank_at(near(p[2])), kills, RK) for p, a in zip(players, seq_r)]
    q1, q2 = cmp.holm([x[3] for x in t1]), cmp.holm([x[3] for x in t2])
    L += ["", "The same searches against the never-moving tank at the delay nearest that model's, paired by map; Holm over each column's eleven:", "", "| On the delays of | Tank's delay | Tank's kills | No enemy plans minus tank (95% by map), Holm | Rules text only minus tank (95% by map), Holm |", "|---|---|---|---|---|"]
    for (n, e, s, _), x, y, a, b in zip(players, t1, t2, q1, q2):
        L.append(f"| {n}, {e} | {near(s):g} s | {mk(old[('turret', near(s))])} | {x[0]:+.2f} ({x[1]:+.2f} to {x[2]:+.2f}), {P(a)} | {y[0]:+.2f} ({y[1]:+.2f} to {y[2]:+.2f}), {P(b)} |")
    v = [pair(plain(a), plain(limited[near(p[2])]), kills, RK) for p, a in zip(players, seq)]
    L += ["", "What a varying delay costs (exploratory): the search on a model's delays minus the same search at the nearest fixed delay, which it knows exactly. The means differ a little too.", "", "| On the delays of | Fixed delay | Its kills at the fixed delay | Its kills on the model's delays | Difference (95% by map), p |", "|---|---|---|---|---|"]
    for (n, e, s, _), a, x in zip(players, seq, v):
        L.append(f"| {n}, {e} | {near(s):g} s | {mk(limited[near(s)])} | {mk(a)} | {x[0]:+.2f} ({x[1]:+.2f} to {x[2]:+.2f}), {P(x[3])} |")

    # The same delays with thinking left free: 20 futures an answer whatever the delay.
    seq_f = [per(f"rt-seqfree-{code(n, e)}") for n, e, *_ in players]
    seq_rf = [per(f"rt-rules-seqfree-{code(n, e)}") for n, e, *_ in players]
    d3, d4 = [pair(p[3], plain(a), kills, RK) for p, a in zip(players, seq_f)], [pair(p[3], plain(a), kills, RK) for p, a in zip(players, seq_rf)]
    t3, t4 = [pair(plain(a), tank_at(near(p[2])), kills, RK) for p, a in zip(players, seq_f)], [pair(plain(a), tank_at(near(p[2])), kills, RK) for p, a in zip(players, seq_rf)]
    h3, h4, h5, h6 = (cmp.holm([x[3] for x in c]) for c in (d3, d4, t3, t4))
    L += ["", "The same delays with thinking left free (20 futures an answer, whatever the delay), so one cluster core isn't the limit. Holm over each column's eleven:", "", "| Model and effort | Model's kills | Tank | No enemy plans, free | Model minus it (95% by map), Holm | It minus tank (95% by map), Holm | Rules text only, free | Model minus it (95% by map), Holm | It minus tank (95% by map), Holm |", "|---|---|---|---|---|---|---|---|---|"]
    for i, (n, e, s, g) in enumerate(players):
        cell = lambda x, q: f"{x[0]:+.2f} ({x[1]:+.2f} to {x[2]:+.2f}), {P(q)}"
        L.append(f"| {n}, {e} | {mk(g)} | {mk(old[('turret', near(s))])} | {mk(seq_f[i])} | {cell(d3[i], h3[i])} | {cell(t3[i], h5[i])} | {mk(seq_rf[i])} | {cell(d4[i], h4[i])} | {cell(t4[i], h6[i])} |")
    L += ["", f"Over the eleven settings, mean kills: models {avg([p[3] for p in players]):.2f}; rules text only, limited {avg(seq_r):.2f}, free {avg(seq_rf):.2f}; no enemy plans, limited {avg(seq):.2f}, free {avg(seq_f):.2f}. Rank correlation of a model's kills with the free search's on its delays: {rank_stats.spearman([sum(p[3][k]['kills'] for k in RK) for p in players], [sum(a[k]['kills'] for k in RK) for a in seq_f]):+.2f}."]

    # Tests the notes quote (second review, 6 Nov evening): the one-rule aim script as a yardstick; answer time against kills; the change in the top models' lead.
    cell = lambda x, q: f"{x[0]:+.2f} ({x[1]:+.2f} to {x[2]:+.2f}), {P(q)}"
    d5 = [pair(p[3], plain(aim[near(p[2])]), kills, RK) for p in players]
    h7 = cmp.holm([x[3] for x in d5])
    L += ["", "Each model against the aim script at the delay nearest its own answer time, paired by map; Holm over the eleven. The aim script wasn't played on the models' own delays:", "",
          "| Model and effort | Aim's delay | Aim's kills | Model's kills | Model minus aim (95% by map), Holm |", "|---|---|---|---|---|"]
    for p, x, q in zip(players, d5, h7):
        L.append(f"| {p[0]}, {p[1]} | {near(p[2]):g} s | {mk(aim[near(p[2])])} | {mk(p[3])} | {cell(x, q)} |")
    seconds = [p[2] for p in players]
    model_kills = [sum(p[3][k]["kills"] for k in RK) for p in players]
    L += ["", f"Seconds an answer against kills, rank correlation: {rank_stats.spearman(seconds, model_kills):+.2f} over the eleven settings, {rank_stats.spearman(seconds[:7], model_kills[:7]):+.2f} over the main seven (few points: only about 0.62 or more would be clear on 11, about 0.79 on 7, and the settings aren't independent). The search's own kills against those delays: {rank_stats.spearman(seconds, [sum(a[k]['kills'] for k in RK) for a in seq]):+.2f}."]
    rules_turn = per("curve-rules-k20") if (HERE / "per-game/curve-rules-k20.jsonl").exists() else per("search-rules")
    L += ["", "The top models' lead over the rules-text search, turn mode (105 games, 20 futures) against real time (their own delays, limited), paired by map:", "", "| Model | Lead in turn mode | Lead in real time | Change (95% by map), p |", "|---|---|---|---|"]
    for n, i in (("Claude Opus 5.5", 0), ("gpt-6.1-sol", 1)):
        turn = by_map({k: {"kills": ALL[n][k]["kills"]} for k in KEYS}, {k: {"kills": rules_turn[k]["kills"]} for k in KEYS}, kills, KEYS)
        now = by_map(players[i][3], plain(seq_r[i]), kills, RK)
        change = {m: [sum(now[m]) - sum(turn[m]) / len(turn[m])] for m in now}
        lo, hi = cmp.boot(change)
        L.append(f"| {n} | {sum(map(sum, turn.values())) / len(KEYS):+.2f} | {sum(map(sum, now.values())) / 35:+.2f} | {sum(map(sum, change.values())) / 35:+.2f} ({lo:+.2f} to {hi:+.2f}), {P(cmp.sign_flip([sum(v) for v in change.values()]))} |")

    # The scripts played again, same maps, same variation, same delay.
    rep = collections.defaultdict(dict)
    for r in per_lines("script-repeat"):
        rep[(r["policy"], r["delay_s"])][r["stage"]] = r
    L += ["", "## How much a real-time score moves", "", "The tank and the careful script played all 35 games again at every delay, on the wall clock (one repeat of the three the review asked for: it shows more repeats add nothing). Same kills on how many of the 35 games, and kills in each play.", "", "| Script | " + " | ".join(f"{d:g} s" for d in DS) + " |", "|---|" + "---|" * len(DS)]
    for policy, label in (("turret", "Never-moving tank"), ("hint-safe", "Careful script")):
        cell = lambda d: f"{sum(rep[(policy, d)][m]['kills'] == old[(policy, d)][(m, 6)]['kills'] for m in MAPS)} of 35; {mk(old[(policy, d)])}, {sum(r['kills'] for r in rep[(policy, d)].values()) / 35:.2f}"
        L.append(row(label, cell))
    L += ["", "So the same seeds and the same answers give nearly the same game: this repeat says almost nothing about chance. The swing that matters comes from the seeds, which is what the next table measures."]

    # Other seeds: variations 7 and 8, the same 35 maps. Models have only played variation 6 in real time.
    seeds = collections.defaultdict(dict)
    for name in ("script-v7", "script-v8"):
        for r in per_lines(name):
            seeds[(r["policy"], r["delay_s"])][(r["stage"], r["seed"])] = r
    for policy in ("turret", "hint-safe"):
        for d in DS:
            seeds[(policy, d)] |= old[(policy, d)]
    for policy, prefix, got in (("limited", "rt-budget", limited), ("rules", "rt-rules", rules_rt), ("aim", "rt-aim", aim), ("free", "search-fair-delay", rt)):
        for d in DS:
            path = HERE / f"per-game/{prefix}-{round(d * 60)}-v78.jsonl"
            if path.exists():
                seeds[(policy, d)] |= got[d] | per(f"{prefix}-{round(d * 60)}-v78")
    # The search that knows the enemies' plans, free thinking (5 futures, 8 answers ahead, as in turn mode), on all three variations (7 Nov).
    for d in DS:
        if (HERE / f"per-game/rt-plans-{round(d * 60)}.jsonl").exists():
            seeds[("plans", d)] = per(f"rt-plans-{round(d * 60)}")
    RK3 = [(m, v) for m in MAPS for v in (6, 7, 8)]
    by_var = lambda g, v: sum(g[(m, v)]["kills"] for m in MAPS) / 35
    LABELS = (("turret", "Never-moving tank"), ("hint-safe", "Careful script"), ("plans", "Search that knows the enemies' plans, free thinking"), ("free", "Search, no enemy plans, free thinking"), ("limited", "Search, no enemy plans, limited"), ("rules", "Search, rules text only, limited"), ("aim", "Aim script"))
    L += ["", "Kills a game on each of variations 6, 7 and 8 (35 games each):", "", "| Player | " + " | ".join(f"{d:g} s" for d in DS) + " |", "|---|" + "---|" * len(DS)]
    for policy, label in LABELS:
        L.append(row(label, lambda d: " / ".join(f"{by_var(seeds[(policy, d)], v):.1f}" for v in (6, 7, 8)) if (policy, d) in seeds else "not played"))
    swings = [max(by_var(seeds[(q, d)], v) for v in (6, 7, 8)) - min(by_var(seeds[(q, d)], v) for v in (6, 7, 8)) for q, _ in LABELS for d in DS if (q, d) in seeds]
    placebo = [abs(by_var(seeds[("turret", d)], a) - by_var(seeds[("turret", d)], b)) for d in DS for a, b in ((6, 7), (6, 8), (7, 8))]
    sds = [statistics.pstdev([seeds[("turret", d)][(m, a)]["kills"] - seeds[("turret", d)][(m, b)]["kills"] for m in MAPS]) for d in DS for a, b in ((6, 7), (6, 8), (7, 8))]
    L += ["", f"The gap between one player's best and worst variation at one delay: median {statistics.median(swings):.2f} kills, largest {max(swings):.2f}. The tank against itself on another variation: median gap {statistics.median(placebo):.2f}, largest {max(placebo):.2f}, per-map spread of the difference about {statistics.mean(sds):.1f} kills, so a standard error near {statistics.mean(sds) / 35 ** 0.5:.2f} and a smallest detectable difference (80% power) near {2.8 * statistics.mean(sds) / 35 ** 0.5:.1f} kills on 35 games. Any real-time comparison on one variation has that much slack."]
    pooled = {q: [pair({k: {"kills": v["kills"]} for k, v in seeds[(q, d)].items()}, {k: {"kills": v["kills"]} for k, v in seeds[("turret", d)].items()}, kills, RK3) if (q, d) in seeds and len(seeds[(q, d)]) == 105 else None for d in DS] for q in ("plans", "free", "limited", "rules", "aim", "hint-safe")}
    hp = {q: cmp.holm([x[3] for x in c if x]) for q, c in pooled.items()}
    L += ["", "Against the never-moving tank at the same delay on all three variations, 105 games a cell, paired by map; Holm over each column:", "", "| Delay | Tank's kills | Knows the plans, free, minus tank (95% by map), Holm | Free thinking minus tank (95% by map), Holm | Limited minus tank (95% by map), Holm | Rules text, limited, minus tank (95% by map), Holm | Aim script minus tank (95% by map), Holm | Careful script minus tank (95% by map), Holm |", "|---|---|---|---|---|---|---|---|"]
    for i, d in enumerate(DS):
        cells = []
        for q in ("plans", "free", "limited", "rules", "aim", "hint-safe"):
            x = pooled[q][i]
            done = [y for y in pooled[q][:i] if y]
            cells.append(f"{x[0]:+.2f} ({x[1]:+.2f} to {x[2]:+.2f}), {P(hp[q][len(done)])}" if x else "not played")
        L.append(f"| {d:g} s | {sum(v['kills'] for v in seeds[('turret', d)].values()) / 105:.2f} | " + " | ".join(cells) + " |")

# Every setting tried on the practice games.
TRIED = [("Sees the future", "tune-a6", "width 6"), ("Sees the future", "tune-a30", "width 30 (locked)"), ("Knows the plans", "tune-f14", "1 future, 4 answers ahead"), ("Knows the plans", "tune-f18", "1 future, 8 ahead"), ("Knows the plans", "tune-f112", "1 future, 12 ahead"),
         ("Knows the plans", "tune-f38", "3 futures, 8 ahead"), ("Knows the plans", "tune-f58", "5 futures, 8 ahead (locked)"), ("Fair", "tune-b18", "1 future, 8 ahead"), ("Fair", "tune-b36", "3 futures, 6 ahead"), ("Fair", "tune-b38", "3 futures, 8 ahead"), ("Fair", "tune-b38g", "3 futures, 8 ahead, guard weight 20"),
         ("Fair", "tune-b58", "5 futures, 8 ahead"), ("Fair", "tune-b128", "12 futures, 8 ahead"), ("Fair", "tune-b206", "20 futures, 6 ahead (locked)"), ("Fair", "tune-b506", "50 futures, 6 ahead (after the lock, a curve point only)")]
L += ["", "## Every setting tried before the test games", "", "Every map x variations 1-3, 105 games each, on these practice games. The careful script on them: 10.67 kills, 14 wins. The test games were played once, after the lock. The real-time practice sets and the small first trials follow the table. All practice and test games are on the same 35 maps: only the seeds differ.", "", "| Player | Setting | Kills / game | Wins | Eagle lost | Lives lost / game | CPU s a game |", "|---|---|---|---|---|---|---|"]
for who, name, setting in TRIED:
    rows = [json.loads(line) for line in (HERE / f"per-game/{name}.jsonl").read_text().splitlines()]
    assert len(rows) == 105 and all(r["as_predicted"] and not r["problems"] for r in rows), name
    L.append(f"| {who} | {setting} | {sum(r['kills'] for r in rows) / 105:.2f} | {sum(r['result'] == 'won' for r in rows)} | {sum(r['result'] == 'eagle' for r in rows)} | {sum(r['lives_lost'] for r in rows) / 105:.2f} | {sum(r['search_seconds'] for r in rows) / 105:.0f} |")

L += ["", "Real-time practice (every map x variation 1, 35 games each) and small first trials (8 games each):", "", "| Set | Setting | Kills / game | Wins | Eagle lost |", "|---|---|---|---|---|"]
for name, setting in (("tune-rtb206-60", "no enemy plans, 20 futures, 6 ahead, 1 s delay"), ("tune-rtb206-240", "no enemy plans, 20 futures, 6 ahead, 4 s delay"), ("tune-rtf58-60", "knows the plans, 5 futures, 8 ahead, 1 s delay"), ("t-rt60", "knows the plans, 1 future, 8 ahead, 1 s delay"), ("t-fair", "knows the plans, a first trial"), ("t-ahead", "sees the future, a first trial"),
                      ("tune-rules", "rules text only, 20 futures, 6 ahead (every map x variations 1-3; settings as the no-plans search, not tuned)"), ("s-budget", "limited thinking, 1 s delay"), ("s-rules", "rules text only, 3 futures, 6 ahead, turn mode"), ("s-seq", "limited thinking on Opus's delays, a code check on 2 test seeds"), ("s-aim", "aim script's first version, no eagle rule, 1 s delay"), ("s-aim2", "aim script with the eagle rule, 1 s delay"), ("s-aim3", "aim script with the eagle rule, 8 s delay"),
                      ("t-v4", "code check, turn mode"), ("t-v5", "code check, turn mode"), ("s-v6", "code check, turn mode"), ("s-v7", "code check, turn mode"), ("s-v6rt", "code check, real time")):
    rows = [json.loads(line) for line in (HERE / f"per-game/{name}.jsonl").read_text().splitlines()]
    L.append(f"| {name} | {setting} | {sum(r['kills'] for r in rows) / len(rows):.2f} | {sum(r['result'] == 'won' for r in rows)} of {len(rows)} | {sum(r['result'] == 'eagle' for r in rows)} |")

# Leave maps out: does any choice or claim rest on a few maps? Practice and test share all 35 maps, so the seed split alone can't answer this.
fair_sets = {name: per(name) for name in ("tune-b18", "tune-b36", "tune-b38", "tune-b38g", "tune-b58", "tune-b128", "tune-b206")}
mean_on = lambda name, maps: sum(r["kills"] for k, r in fair_sets[name].items() if k[0] in maps) / (3 * len(maps))
rng = random.Random(1)
picks, gaps = collections.Counter(), []
for _ in range(2000):
    half = set(rng.sample(list(MAPS), 17))
    rest = set(MAPS) - half
    best = max(fair_sets, key=lambda name: mean_on(name, half))
    picks[best] += 1
    gaps.append(mean_on(best, rest) - mean_on("tune-b206", rest))
gaps.sort()
one_out = collections.Counter(max(fair_sets, key=lambda name: mean_on(name, set(MAPS) - {m})) for m in MAPS)
L += ["", "## Leave maps out", "", "Practice and test share all 35 maps, so this checks what the seed split can't. The search's setting: the seven no-plans settings tried before the lock, chosen on practice games of half the maps (2,000 random halves), then scored on practice games of the other half.", "",
      f"The chosen setting: {', '.join(f'{name} {100 * c / 2000:.0f}%' for name, c in picks.most_common())} (`tune-b206` is the locked one). Chosen setting minus the locked one on the held-out maps: mean {sum(gaps) / len(gaps):+.2f} kills, 2.5-97.5% of splits {gaps[50]:+.2f} to {gaps[1949]:+.2f}. Leaving out one map at a time: {', '.join(f'{name} {c} of 35' for name, c in one_out.most_common())}."]
order = [n for n in ALL if n in table1 or "Search" in n]
CORE = sorted(cmp.CORE)
OTHER = [m for m in MAPS if m not in cmp.CORE]
on = lambda name, maps: sum(ALL[name][(m, v)]["kills"] for m in maps for v in VARS) / (3 * len(maps))
wins_on = lambda name, maps: sum(ALL[name][(m, v)]["result"] == "won" for m in maps for v in VARS) / (3 * len(maps))
L += ["", f"The 12 core maps against the other 23, every player in the table above ({len(order)}): rank correlation of kills {rank_stats.spearman([on(n, CORE) for n in order], [on(n, OTHER) for n in order]):+.2f}, of wins {rank_stats.spearman([wins_on(n, CORE) for n in order], [wins_on(n, OTHER) for n in order]):+.2f}. The core maps are easier for most: mean kills {sum(on(n, CORE) for n in order) / len(order):.2f} against {sum(on(n, OTHER) for n in order) / len(order):.2f}."]
nohints = collections.defaultdict(dict)
with open(ROOT / "results/paper/per_game.csv", newline="") as f:
    for r in csv.DictReader(f):
        if r["table"] == "nohints":
            nohints[r["player"]][(int(r["map"]), int(r["variation"]))] = {"kills": int(r["kills"]), "result": r["result"]}
L += ["", "The hint effect on the core maps and the others, for the two models played on all 105 (without minus with; 95% by map):", "", "| Model | Core 12 maps | Other 23 maps |", "|---|---|---|"]
for name in ("Claude Haiku 5.5", "gpt-6-luna"):
    cells = []
    for maps in (CORE, OTHER):
        keys = [(m, v) for m in maps for v in VARS]
        x = pair(nohints[name], ALL[name], kills, keys)
        cells.append(f"{x[0]:+.2f} ({x[1]:+.2f} to {x[2]:+.2f})")
    L.append(f"| {name} | {cells[0]} | {cells[1]} |")
L += ["", "Main differences with maps taken away: the mean with any one map left out, then with the three maps that favour it most left out.", "", "| Difference | All maps | One left out, lowest to highest | Best three out |", "|---|---|---|---|"]
def sturdy(label, a, b, keys):
    d = {m: sum(v) for m, v in by_map(a, b, kills, keys).items()}
    n = len(keys) / len(d)
    drop = lambda out: sum(x for m, x in d.items() if m not in out) / (n * (len(d) - len(out)))
    ones = [drop({m}) for m in d]
    L.append(f"| {label} | {drop(set()):+.2f} | {min(ones):+.2f} to {max(ones):+.2f} | {drop(set(sorted(d, key=d.get, reverse=True)[:3])):+.2f} |")
for label, a, b in (("Opus minus careful script", "Claude Opus 5.5", "Hint follower, careful (baseline)"), ("Sol minus careful script", "gpt-6.1-sol", "Hint follower, careful (baseline)"), ("Opus minus tank", "Claude Opus 5.5", "Turret (baseline)"), ("Sol minus tank", "gpt-6.1-sol", "Turret (baseline)")):
    sturdy(label, ALL[a], ALL[b], KEYS)
sturdy("Opus minus rules-text search", ALL["Claude Opus 5.5"], rules_t, KEYS)
sturdy("Sol minus rules-text search", ALL["gpt-6.1-sol"], rules_t, KEYS)
if rt_paths:
    sturdy("Tank minus Opus, real time", {k: {"kills": v["kills"]} for k, v in old[("turret", near(7.5))].items()}, realtime["Claude Opus 5.5"], RK)
    sturdy("Tank minus Sol, real time", {k: {"kills": v["kills"]} for k, v in old[("turret", near(3.8))].items()}, realtime["gpt-6.1-sol"], RK)
    sturdy("Tank minus Luna, real time", {k: {"kills": v["kills"]} for k, v in old[("turret", near(15.5))].items()}, realtime["gpt-6-luna"], RK)

checks = [g for name in ("Search that sees the future", "Search that knows the enemies' plans", "Search, no enemy plans") for g in ALL[name].values()]
L += ["", f"Checks: {sum(g['as_predicted'] for g in checks)} of {len(checks)} test games ended exactly as the search predicted; {sum(g['problems'] for g in checks)} replay problems."]
text = "\n".join(L) + "\n"
if len(sys.argv) > 1:
    Path(sys.argv[1]).write_text(text)
print(text)
