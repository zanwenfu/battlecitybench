"""Three free checks the reviewers asked for: cost per game, repeat-run reliability, ratings with error ranges.
Plan, fixed before any number: research_notes/polish_plan_2026-11-16.md. Free: saved game records only, no model.

    python3 -I results/2026-11-16-polish/tools/polish.py [OUT]      # repo root

Intervals: 95%, the maps resampled with their variations (10,000 draws, seed 1).
"""
import csv
import importlib.util
import json
import random
import re
import sys
import tarfile
from itertools import combinations
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
R = ROOT / "results"
SEEDRE = re.compile(r"_stage(\d+)_seed(\d+)\.jsonl$")
TALK = [R / "2026-11-14-talk-test/outputs" / f for f in ("sample_runs.tar.xz", "b1_runs.tar.xz", "b2_runs.tar.xz")]
API_PAIR = [R / "2026-11-02-team/logs/team-haiku.tar.xz"]
CLI_PAIR_78 = [R / "2026-11-15-haiku-team-power/outputs/haiku78_runs.tar.xz"]
N_BOOT = 10_000


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def summaries(archives, keep):
    """(map, variation) -> (config, summary) for each game file whose name passes keep."""
    out = {}
    for a in archives:
        with tarfile.open(a) as tar:
            for m in tar.getmembers():
                hit = SEEDRE.search(m.name)
                if not (m.isfile() and hit and keep(m.name)) or Path(m.name).name.startswith("._"):
                    continue
                lines = tar.extractfile(m).read().decode().splitlines()
                c = json.loads(lines[0])
                s = next(json.loads(x) for x in reversed(lines) if '"type": "summary"' in x)
                key = (int(hit.group(1)), int(hit.group(2)))
                assert key not in out, (a, key)
                out[key] = (c, s)
    return out


def team_game(c, s):
    """One two-tank game's cost, answers, tokens and outcome, from its first and last records."""
    mate = s.get("p2") or {}
    t1, t2 = s.get("tokens") or {}, mate.get("tokens") or {}
    tok_in = sum(t.get(k, 0) for t in (t1, t2) for k in ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens"))
    cost = s.get("total_cost_usd")
    if cost is None:
        cost = (s.get("cost_usd") or 0) + (mate.get("cost_usd") or 0)
    by_type = {k: t1.get(k, 0) + t2.get(k, 0) for k in ("input_tokens", "cache_read_input_tokens", "cache_creation_input_tokens", "output_tokens")}
    return {"cost": cost, "answers": s["turns"] + mate.get("turns", 0), "in": tok_in, "by_type": by_type,
            "out": t1.get("output_tokens", 0) + t2.get("output_tokens", 0),
            "won": s["result"] == "won", "eagle": s["result"] == "eagle",
            "kills": sum(s["kills"].values()) + sum((mate.get("kills") or {}).values()),
            "model": (c.get("model"), (c.get("p2") or {}).get("model")), "provider": c.get("provider"),
            "effort": (c.get("options") or {}).get("effort"), "version": c.get("prompt_version", "1.2"), "talk": bool(c.get("talk"))}


def boot(maps, fn, n=N_BOOT):
    rnd = random.Random(1)
    xs = sorted(fn([maps[rnd.randrange(len(maps))] for _ in maps]) for _ in range(n))
    return xs[int(0.025 * n)], xs[int(0.975 * n) - 1]


def by_map(games):
    out = {}
    for (m, v), g in games.items():
        out.setdefault(m, []).append(g)
    return out


def mean_of(groups, ms, f):
    xs = [f(g) for m in ms for g in groups[m]]
    return sum(xs) / len(xs)


def ci_mean(games, f):
    groups = by_map(games)
    maps = sorted(groups)
    lo, hi = boot(maps, lambda ms: mean_of(groups, ms, f))
    return mean_of(groups, maps, f), lo, hi


def paired_ratio(a, b, f):
    """Ratio of means a/b on the keys both have, with maps resampled."""
    keys = sorted(set(a) & set(b))
    maps = sorted({k[0] for k in keys})
    per = {m: [k for k in keys if k[0] == m] for m in maps}

    def ratio(ms):
        ks = [k for m in ms for k in per[m]]
        return sum(f(a[k]) for k in ks) / sum(f(b[k]) for k in ks)
    lo, hi = boot(maps, ratio)
    return ratio(maps), lo, hi, len(keys)


# ---------------------------------------------------------------------------------------------------------- cost
def cost_section(L, api, cli6, cli78, talk):
    L.append("1. COST OF EACH ARRANGEMENT (list price; command-line games were not billed)")
    solo = {}
    for r in csv.DictReader(open(R / "paper/per_game.csv")):
        if r["table"] == "common105" and r["cost_usd"]:
            solo.setdefault(r["player"], {})[(int(r["map"]), int(r["variation"]))] = {
                "cost": float(r["cost_usd"]), "answers": float(r["answers"] or 0)}
    L.append("   One model alone (105 games each, through the API or each model's own service):")
    for p, games in sorted(solo.items(), key=lambda kv: -sum(g["cost"] for g in kv[1].values())):
        if len(games) != 105:
            continue
        est, lo, hi = ci_mean(games, lambda g: g["cost"])
        a = sum(g["answers"] for g in games.values()) / len(games)
        L.append(f"     {p:28}: ${est:.3f} a game ({lo:.3f} to {hi:.3f}); {a:.0f} answers a game")
    cli = {**cli6, **cli78}
    rows = [("Two Haiku, API, no talk (35)", api), ("Two Haiku, command line, no talk (105)", cli),
            ("  of which variation 6 (35)", cli6), ("Two Haiku, command line, talk (35)", talk)]
    L.append("   Two Haiku teammates:")
    for name, games in rows:
        est, lo, hi = ci_mean(games, lambda g: g["cost"])
        n = len(games)
        L.append(f"     {name:40}: ${est:.3f} a game ({lo:.3f} to {hi:.3f}); {sum(g['answers'] for g in games.values()) / n:.0f} answers, "
                 f"{sum(g['in'] for g in games.values()) / n / 1000:.0f}k input and {sum(g['out'] for g in games.values()) / n / 1000:.1f}k output tokens a game")
    L.append("   Script teams: no model and no cost.")
    L.append("   Paired on the same games (maps 1-35, variation 6), ratio of dollars a game (95% interval):")
    haiku_solo = {k: {"cost": g["cost"]} for k, g in solo.get("Claude Haiku 5.5", {}).items() if k[1] == 6}
    for name, a, b, f in (("C1 two Haiku through the API / one Haiku alone", api, haiku_solo, lambda g: g["cost"]),
                          ("C2 command line / API, the same pair games", cli6, api, lambda g: g["cost"]),
                          ("C3 talk / no talk, both command line", talk, cli6, lambda g: g["cost"]),
                          ("   talk / no talk, output tokens", talk, cli6, lambda g: g["out"]),
                          ("   talk / no talk, input tokens", talk, cli6, lambda g: g["in"]),
                          ("   talk / no talk, answers", talk, cli6, lambda g: g["answers"])):
        est, lo, hi, n = paired_ratio(a, b, f)
        L.append(f"     {name:48}: {est:.2f} ({lo:.2f} to {hi:.2f}) on {n} games")
    # Where talk's extra cost goes (added after the first run showed input tokens growing more than output; Haiku 5.5's
    # list prices from the harness's price table, per million tokens)
    price = {"input_tokens": 0.10, "cache_read_input_tokens": 0.01, "cache_creation_input_tokens": 0.125, "output_tokens": 0.50}
    keys6 = sorted(set(talk) & set(cli6))
    parts = []
    for k_, pr in price.items():
        dt = sum(talk[k]["by_type"][k_] - cli6[k]["by_type"][k_] for k in keys6) / len(keys6)
        parts.append(f"{k_.replace('_input_tokens', '').replace('_tokens', '').replace('_', ' ')} {dt / 1000:+.1f}k tokens = ${dt * pr / 1e6:+.4f}")
    L.append("   Talk's extra a game, by token type at Haiku 5.5's list prices: " + "; ".join(parts))
    tot = {name: sum(g["cost"] for g in games.values()) for name, games in rows}
    L.append("   Totals at list price: " + "; ".join(f"{k.strip()} ${v:.2f}" for k, v in tot.items()))
    L.append("")


# ---------------------------------------------------------------------------------------------- repeat runs
def icc1(pairs):
    """One-way random-effects intraclass correlation for n targets x 2 runs."""
    n, k = len(pairs), 2
    means = [(a + b) / 2 for a, b in pairs]
    g = sum(means) / n
    msb = k * sum((m - g) ** 2 for m in means) / (n - 1)
    msw = sum((a - m) ** 2 + (b - m) ** 2 for (a, b), m in zip(pairs, means)) / (n * (k - 1))
    return (msb - msw) / (msb + (k - 1) * msw)


def kappa(xs, ys):
    n = len(xs)
    po = sum(x == y for x, y in zip(xs, ys)) / n
    px, py = sum(xs) / n, sum(ys) / n
    pe = px * py + (1 - px) * (1 - py)
    return (po - pe) / (1 - pe) if pe < 1 else float("nan")


def pearson(xs, ys):
    n = len(xs)
    mx, my = sum(xs) / n, sum(ys) / n
    sxy = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    sxx, syy = sum((x - mx) ** 2 for x in xs), sum((y - my) ** 2 for y in ys)
    return sxy / (sxx * syy) ** 0.5


def repeat_section(L, api, cli6):
    L.append("2. REPEAT-RUN RELIABILITY: the Haiku pair on the same 35 games, twice (API on 2 Nov; command line on 14-15 Nov)")
    keys = sorted(set(api) & set(cli6))
    assert len(keys) == 35 and all(k[1] == 6 for k in keys), keys
    a = [api[k] for k in keys]
    b = [cli6[k] for k in keys]
    assert all(x["model"] == y["model"] == ("claude-haiku-5-5", "claude-haiku-5-5") and x["effort"] == y["effort"] == "medium"
               and x["version"] == y["version"] == "1.2" and not x["talk"] and not y["talk"] for x, y in zip(a, b))
    maps = list(range(len(keys)))

    def stat(fn):
        est = fn(maps)
        lo, hi = boot(maps, fn)
        return f"{est:.2f} ({lo:.2f} to {hi:.2f})"
    won_a, won_b = [x["won"] for x in a], [y["won"] for y in b]
    L.append(f"   Wins: API {sum(won_a)} of 35, command line {sum(won_b)} of 35.")
    L.append(f"   R1 same outcome (won or not): {sum(x == y for x, y in zip(won_a, won_b))} of 35 = "
             + stat(lambda ms: sum(won_a[i] == won_b[i] for i in ms) / len(ms))
             + "; kappa " + stat(lambda ms: kappa([won_a[i] for i in ms], [won_b[i] for i in ms])))
    eg_a, eg_b = [x["eagle"] for x in a], [y["eagle"] for y in b]
    L.append(f"   Base lost: API {sum(eg_a)}, command line {sum(eg_b)}; same outcome {sum(x == y for x, y in zip(eg_a, eg_b))} of 35.")
    ka, kb = [x["kills"] for x in a], [y["kills"] for y in b]
    L.append(f"   R2 team kills: API {sum(ka) / 35:.2f}, command line {sum(kb) / 35:.2f} a game; difference "
             + stat(lambda ms: sum(kb[i] - ka[i] for i in ms) / len(ms)) + "; correlation "
             + stat(lambda ms: pearson([ka[i] for i in ms], [kb[i] for i in ms])))
    L.append("   R3 share of the variance in team kills from the map (intraclass correlation): "
             + stat(lambda ms: icc1([(ka[i], kb[i]) for i in ms])))
    wa, wb = [float(x) for x in won_a], [float(y) for y in won_b]
    L.append("      the same for wins: " + stat(lambda ms: icc1([(wa[i], wb[i]) for i in ms])))
    L.append("")


# ---------------------------------------------------------------------------------------------- ratings
NAMES = {"opus": "Opus", "sol": "Sol", "sonnet": "Sonnet", "haiku": "Haiku", "luna": "Luna", "glm5": "GLM", "jev": "Jev"}


FAILED = {"no finite rating": 0, "not converged": 0}


def fit_bt(W, iters=60, tol=1e-9):
    """Bradley-Terry by maximum likelihood (Newton's method). W[a, b] = a's wins over b, draws half each. Elo-scale
    ratings, mean 0 over the finite ones. An agent with no win (or no loss) among those left has no finite rating and
    gets -inf (or +inf); the rest are fitted among themselves."""
    k = len(W)
    out = np.zeros(k)
    live = list(range(k))
    while True:
        sub = np.array(live)
        Ws = W[np.ix_(sub, sub)]
        w, g = Ws.sum(axis=1), (Ws + Ws.T).sum(axis=1)
        gone = [a for t, a in enumerate(live) if w[t] == 0 or w[t] == g[t]]
        if not gone:
            break
        for t, a in enumerate(live):
            if a in gone:
                out[a] = -np.inf if w[t] == 0 else np.inf
        FAILED["no finite rating"] += 1
        live = [a for a in live if a not in gone]
        if len(live) < 2:
            break
    if len(live) >= 2:
        sub = np.array(live)
        Ws = W[np.ix_(sub, sub)]
        Ns = Ws + Ws.T
        th = np.zeros(len(live))
        for _ in range(iters):
            P = 1 / (1 + np.exp(th[None, :] - th[:, None]))  # P[a, b]: a beats b
            grad = (Ws - Ns * P).sum(axis=1)
            V = Ns * P * (1 - P)
            info = np.diag(V.sum(axis=1)) - V
            step = np.linalg.solve(info[:-1, :-1], grad[:-1])
            step = np.clip(step, -2, 2)
            th[:-1] += step
            if np.max(np.abs(step)) < tol:
                break
        else:
            FAILED["not converged"] += 1
        r = th * 400 / np.log(10)
        r = r - r.mean()
        for t, a in enumerate(live):
            out[a] = r[t]
    return out


def order(r, agents):
    return [agents[i] for i in sorted(range(len(agents)), key=lambda i: -r[i])]


def kendall(o1, o2):
    pos1 = {a: i for i, a in enumerate(o1)}
    pos2 = {a: i for i, a in enumerate(o2)}
    conc = disc = 0
    for x, y in combinations(o1, 2):
        s = (pos1[x] - pos1[y]) * (pos2[x] - pos2[y])
        conc += s > 0
        disc += s < 0
    return (conc - disc) / (conc + disc)


def ratings_section(L, QC):
    L.append("3. RATINGS WITH ERROR RANGES: Bradley-Terry on the 1,470 eagle duels (draws half a win each)")
    games = QC.duels()
    agents = sorted({g[0] for g in games} | {g[1] for g in games}, key=lambda a: -QC.SOLO[a])
    idx = {a: i for i, a in enumerate(agents)}
    k = len(agents)
    maps = sorted({g[3] for g in games})
    per_pair = {}
    for g in games:
        per_pair[frozenset((g[0], g[1]))] = per_pair.get(frozenset((g[0], g[1])), 0) + 1
    L.append(f"   Games {len(games)}, agents {k}, pairs {len(per_pair)} (games a pair: {sorted(set(per_pair.values()))}), maps {len(maps)}; "
             f"draws {sum(g[2] is None for g in games)}.")
    Wm = {m: np.zeros((k, k)) for m in maps}
    for p1, p2, winner, m, _ in games:
        i, j = idx[p1], idx[p2]
        if winner is None:
            Wm[m][i, j] += 0.5
            Wm[m][j, i] += 0.5
        else:
            w, l = (i, j) if winner == p1 else (j, i)
            Wm[m][w, l] += 1
    stack = np.stack([Wm[m] for m in maps])

    def fit(ms_idx):
        return fit_bt(stack[ms_idx].sum(axis=0))
    full = fit(np.arange(len(maps)))
    assert FAILED == {"no finite rating": 0, "not converged": 0}, FAILED
    rnd = np.random.default_rng(1)
    draws = rnd.integers(0, len(maps), size=(N_BOOT, len(maps)))
    R = np.array([fit(d) for d in draws])
    L.append(f"   Resampled fits: {N_BOOT}; with an agent left without a finite rating {FAILED['no finite rating']}, "
             f"not converged {FAILED['not converged']}.")
    ranks = 1 + (R[:, None, :] > R[:, :, None]).sum(axis=2)  # ranks[n, i]: 1 + agents rated above i in draw n
    infinite = np.mean(~np.isfinite(R), axis=0)
    L.append("   Rating (Elo scale, mean 0; 95% interval) and rank (95% interval, one agent at a time); solo kills a game for reference:")
    for i in sorted(range(k), key=lambda i: -full[i]):
        lo, hi = np.percentile(R[:, i], [2.5, 97.5], method="nearest")
        rlo, rhi = np.percentile(ranks[:, i], [2.5, 97.5], method="nearest")
        L.append(f"     {NAMES[agents[i]]:7}: {full[i]:+7.0f} ({lo:+.0f} to {hi:+.0f}); rank {1 + sum(full > full[i])} "
                 f"({rlo:.0f} to {rhi:.0f}); solo {QC.SOLO[agents[i]]:.2f}"
                 + (f"; no finite rating in {100 * infinite[i]:.1f}% of draws" if infinite[i] else ""))
    full_order = order(full, agents)
    solo_order = sorted(agents, key=lambda a: -QC.SOLO[a])
    L.append(f"   Rating order: {', '.join(NAMES[a] for a in full_order)}. Solo order: {', '.join(NAMES[a] for a in solo_order)}.")
    L.append(f"   K4 Kendall's tau, solo order against rating order: {kendall(solo_order, full_order):.2f}")
    # split halves
    srnd = random.Random(1)
    taus, same, flips = [], 0, {}
    for _ in range(1000):
        ms = list(range(len(maps)))
        srnd.shuffle(ms)
        o1 = order(fit(np.array(ms[:17])), agents)
        o2 = order(fit(np.array(ms[17:])), agents)
        taus.append(kendall(o1, o2))
        same += o1 == o2
        for x, y in combinations(agents, 2):  # added to name which pairs the halves disagree on
            if (o1.index(x) < o1.index(y)) != (o2.index(x) < o2.index(y)):
                flips[(x, y)] = flips.get((x, y), 0) + 1
    taus.sort()
    L.append(f"   K1 split halves (1,000 random splits of the maps into 17 and 18): mean tau {sum(taus) / len(taus):.2f} "
             f"(middle 95% of splits {taus[25]:.2f} to {taus[974]:.2f}); the same full order in {same / 10:.1f}% of splits.")
    L.append("      Pairs the two halves order differently, in % of splits: "
             + ", ".join(f"{NAMES[x]}-{NAMES[y]} {v / 10:.1f}" for (x, y), v in sorted(flips.items(), key=lambda kv: -kv[1])))
    # transitivity
    clear = {}
    for a, b in combinations(agents, 2):
        i, j = idx[a], idx[b]
        share = lambda ms: stack[ms][:, i, j].sum() / (stack[ms][:, i, j].sum() + stack[ms][:, j, i].sum())  # noqa: E731
        est = share(np.arange(len(maps)))
        vals = np.sort(np.array([share(d) for d in draws[:N_BOOT]]))
        lo, hi = vals[int(0.025 * N_BOOT)], vals[int(0.975 * N_BOOT) - 1]
        if lo > 0.5 or hi < 0.5:
            clear[(a, b)] = a if est > 0.5 else b
    against = [(a, b) for (a, b), w in clear.items() if full[idx[w]] < full[idx[b if w == a else a]]]
    cycles = 0
    for x, y, z in combinations(agents, 3):
        edges = [(x, y), (y, z), (x, z)]
        if all(e in clear for e in edges):
            beats = {(clear[e], (e[1] if clear[e] == e[0] else e[0])) for e in edges}
            if ((x, y) in beats and (y, z) in beats and (z, x) in beats) or ((y, x) in beats and (z, y) in beats and (x, z) in beats):
                cycles += 1
    L.append(f"   K2 transitivity: {len(clear)} of 21 pairs are clear (map-resampled interval of the win share excludes 50%); "
             f"{len(against)} go against the rating order{(': ' + ', '.join(f'{NAMES[a]}-{NAMES[b]}' for a, b in against)) if against else ''}; "
             f"cyclic triads among clear pairs: {cycles}.")
    unclear = [(a, b) for a, b in combinations(agents, 2) if (a, b) not in clear]
    L.append("      Pairs not clear: " + ", ".join(f"{NAMES[a]}-{NAMES[b]}" for a, b in unclear))
    L.append("")


def main(out=None):
    QC = module("quick_checks", R / "2026-11-16-quick-checks/tools/quick_checks.py")
    api = {k: team_game(c, s) for k, (c, s) in summaries(API_PAIR, lambda n: True).items()}
    cli6 = {k: team_game(c, s) for k, (c, s) in summaries(TALK, lambda n: "-notalk_" in n).items()}
    talk = {k: team_game(c, s) for k, (c, s) in summaries(TALK, lambda n: "-talk_" in n).items()}
    cli78 = {k: team_game(c, s) for k, (c, s) in summaries(CLI_PAIR_78, lambda n: "_seed7." in n or "_seed8." in n).items()}
    assert len(api) == len(cli6) == len(talk) == 35 and len(cli78) == 70, (len(api), len(cli6), len(talk), len(cli78))
    assert {g["provider"] for g in api.values()} == {"anthropic"} and {g["provider"] for g in (*cli6.values(), *cli78.values(), *talk.values())} == {"claude-cli"}
    assert all(g["talk"] and g["version"] == "1.2-talk" for g in talk.values())
    L = ["Three free checks (16 Nov 2026). Plan: research_notes/polish_plan_2026-11-16.md. Intervals 95%, maps resampled "
         "with their variations (10,000 draws, seed 1).", ""]
    cost_section(L, api, cli6, cli78, talk)
    repeat_section(L, api, cli6)
    ratings_section(L, QC)
    text = "\n".join(L) + "\n"
    if out:
        Path(out).parent.mkdir(parents=True, exist_ok=True)
        Path(out).write_text(text)
    print(text)


if __name__ == "__main__":
    main(*sys.argv[1:2])
