"""Job 2: Rule 2's 21 pair comparisons, recomputed with p-values and Holm across the 21 (free; no model, no network)

    nice -n 10 python3 results/2026-11-08-review-followups/tools/rule2_holm.py

1. Reads the Rule 2 games exactly as results/2026-11-06-new-rules/tools/tables.py does (free-for-all, 30 frames a turn:
   12 games, one a core map) and checks the data (kills = deaths in every game, per-type kills = the totals).
2. Reproduces that tool's pair list exactly: it computed **no p-values**. It drew a 95% percentile bootstrap range of
   each pair's per-game difference (10,000 draws, resampling the 12 games, one random.Random(1) shared by all its
   bootstraps in turn) and listed the pairs whose range missed zero, "before any correction for the 21 pairs".
3. Adds, for all 21 pairs: an exact two-sided sign-flip test on the 12 per-game differences (the test the analysis plan
   names: research_notes/analysis_plan_new_rules_2026-11-06.md, section 5, "exact sign-flip tests"; with one game a map
   the game is the map), a bootstrap p-value from the tool's own method (its own seed-1 stream per pair), and Holm across
   the 21 for each (the plan, section 5: "Holm correction across models within a rule").
4. Rechecks the rank correlation with Table 1 (+0.86) and gives its exact permutation p over the 5,040 orders.
Writes rule2_holm.md and rule2_holm.json in this folder's parent.
"""
from __future__ import annotations

import collections
import itertools
import json
import math
import random
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[1]
LOGS = ROOT / "results/2026-11-06-new-rules/logs-paid-sample"
DRAWS = 10_000
MODELS = ["sol", "opus", "sonnet", "luna", "glm5", "haiku", "jev"]
NAMES = {"sol": "gpt-6.1-sol", "opus": "Claude Opus 5.5", "sonnet": "Claude Sonnet 5.5", "luna": "gpt-6-luna",
         "glm5": "GLM 5", "haiku": "Claude Haiku 5.5", "jev": "TypeSafe Jev 1.14"}
SHORT = {"sol": "Sol", "opus": "Opus", "sonnet": "Sonnet", "luna": "Luna", "glm5": "GLM", "haiku": "Haiku", "jev": "Jev"}
TABLE1 = {"opus": 15.7, "sol": 15.4, "sonnet": 10.5, "haiku": 10.4, "luna": 10.2, "glm5": 8.7, "jev": 4.7}
# The ten lines tables.md prints (results/2026-11-06-new-rules/tables.md, Table R2), to check the reproduction.
PRINTED = [
    "gpt-6.1-sol over Claude Haiku 5.5: +2.17 (+1.25 to +3.00)",
    "gpt-6.1-sol over TypeSafe Jev 1.14: +2.75 (+1.75 to +3.83)",
    "Claude Opus 5.5 over GLM 5: +1.00 (+0.08 to +2.00)",
    "Claude Opus 5.5 over Claude Haiku 5.5: +1.75 (+0.42 to +3.17)",
    "Claude Opus 5.5 over TypeSafe Jev 1.14: +2.33 (+1.42 to +3.33)",
    "Claude Sonnet 5.5 over Claude Haiku 5.5: +1.67 (+0.67 to +2.67)",
    "Claude Sonnet 5.5 over TypeSafe Jev 1.14: +2.25 (+1.50 to +3.17)",
    "gpt-6-luna over Claude Haiku 5.5: +1.58 (+0.17 to +3.17)",
    "gpt-6-luna over TypeSafe Jev 1.14: +2.17 (+1.17 to +3.33)",
    "GLM 5 over TypeSafe Jev 1.14: +1.33 (+0.42 to +2.42)",
]


def kills_of(seat: dict) -> int:
    return sum(seat["kills"].values()) if isinstance(seat["kills"], dict) else seat["kills"]


def rule2_games() -> list[dict]:
    out = []
    for path in sorted(LOGS.glob("*.jsonl")):  # same order as tables.py, so its random draws can be reproduced
        rows = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
        config = rows[0]
        if config.get("arena_game") != "free-for-all" or config["decision_ticks"] != 30:
            continue
        summary = [r for r in rows if r["type"] == "summary"][-1]
        names = config["names"]
        seats = summary["seats"]
        kills = {names[i]: kills_of(s) for i, s in enumerate(seats)}
        deaths = {names[i]: s["deaths"] for i, s in enumerate(seats)}
        for i, s in enumerate(seats):  # data checks
            assert kills_of(s) == s["kills_total"] == sum(summary["arena"]["kills"][i]), path.name
            assert s["deaths"] == summary["arena"]["deaths"][i], path.name
        assert sum(kills.values()) == sum(deaths.values()), ("kills and deaths differ", path.name)
        out.append({"log": path.name, "map": int(config["stage"]), "kills": kills, "deaths": deaths,
                    "result": summary["result"]})
    assert len(out) == 12 and len({g["map"] for g in out}) == 12, len(out)
    assert sorted(g["map"] for g in out) == [1, 10, 12, 13, 15, 17, 20, 25, 28, 29, 30, 34]
    return out


def signflip_exact(diffs: list[int]) -> float:
    t = abs(sum(diffs))
    nz = [abs(d) for d in diffs if d != 0]
    dist = {0: 1}
    for d in nz:
        nxt: dict[int, int] = collections.defaultdict(int)
        for s, c in dist.items():
            nxt[s + d] += c
            nxt[s - d] += c
        dist = nxt
    return sum(c for s, c in dist.items() if abs(s) >= t) / 2 ** len(nz)


def signflip_brute(diffs: list[int]) -> float:
    """The same test by listing all 2^12 sign patterns: a check on signflip_exact."""
    t = abs(sum(diffs))
    hits = sum(abs(sum(s * d for s, d in zip(signs, diffs))) >= t for signs in itertools.product((1, -1), repeat=len(diffs)))
    return hits / 2 ** len(diffs)


def holm(ps: list[float]) -> list[float]:
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    adj, run = [0.0] * len(ps), 0.0
    for rank, i in enumerate(order):
        run = max(run, min(1.0, (len(ps) - rank) * ps[i]))
        adj[i] = run
    return adj


def ranks(x: list[float]) -> list[float]:
    idx = sorted(range(len(x)), key=lambda i: x[i])
    r, i = [0.0] * len(x), 0
    while i < len(idx):
        j = i
        while j + 1 < len(idx) and x[idx[j + 1]] == x[idx[i]]:
            j += 1
        for k in range(i, j + 1):
            r[idx[k]] = (i + j) / 2 + 1
        i = j + 1
    return r


def spearman(a: list[float], b: list[float]) -> float:
    ra, rb = ranks(a), ranks(b)
    ma, mb = sum(ra) / len(ra), sum(rb) / len(rb)
    cov = sum((x - ma) * (y - mb) for x, y in zip(ra, rb))
    return cov / math.sqrt(sum((x - ma) ** 2 for x in ra) * sum((y - mb) ** 2 for y in rb))


def fmt_p(p: float) -> str:
    """A bootstrap p of 0 means no draw reached zero: below the 1/10,000 resolution."""
    return "<0.0001" if p == 0 else f"{p:.4f}"


def fmt_h(h: float) -> str:
    return "<0.003" if h == 0 else f"{h:.3f}"


def main() -> None:
    r2 = rule2_games()

    # --- 2. Reproduce tables.py exactly (one shared stream, per-model ranges first, then the pairs) ---
    rng = random.Random(1)

    def boot(values):
        draws = sorted(sum(rng.choice(values) for _ in values) / len(values) for _ in range(DRAWS))
        return draws[int(0.025 * DRAWS)], draws[int(0.975 * DRAWS) - 1]

    means, model_range = {}, {}
    for m in sorted(MODELS, key=lambda m: -sum(g["kills"][m] for g in r2)):
        v = [g["kills"][m] for g in r2]
        model_range[m] = boot(v)
        means[m] = sum(v) / len(v)
    order = sorted(MODELS, key=lambda m: -means[m])
    pairs, printed = [], []
    for i, a in enumerate(order):
        for b in order[i + 1:]:
            d = [g["kills"][a] - g["kills"][b] for g in r2]
            lo, hi = boot(d)
            pairs.append({"a": a, "b": b, "d": d, "diff": sum(d) / len(d), "orig_lo": lo, "orig_hi": hi,
                          "orig_clear": lo > 0 or hi < 0})
            if lo > 0 or hi < 0:
                printed.append(f"{NAMES[a]} over {NAMES[b]}: {sum(d) / len(d):+.2f} ({lo:+.2f} to {hi:+.2f})")
    assert printed == PRINTED, ("the reproduction differs from tables.md", printed)
    assert len(pairs) == 21

    # --- 3. p-values and Holm ---
    for p in pairs:
        p["p_signflip"] = signflip_exact(p["d"])
        assert abs(p["p_signflip"] - signflip_brute(p["d"])) < 1e-12
        own = random.Random(1)
        draws = [sum(own.choice(p["d"]) for _ in p["d"]) / len(p["d"]) for _ in range(DRAWS)]
        p["p_boot"] = min(1.0, 2 * min(sum(x <= 0 for x in draws), sum(x >= 0 for x in draws)) / DRAWS)
        p["a_better"] = sum(x > 0 for x in p["d"])
        p["b_better"] = sum(x < 0 for x in p["d"])
    for key in ("p_signflip", "p_boot"):
        for p, h in zip(pairs, holm([p[key] for p in pairs])):
            p[key + "_holm"] = h

    # --- 4. Rank correlation with Table 1 and its exact permutation p ---
    x = [means[m] for m in MODELS]
    y = [TABLE1[m] for m in MODELS]
    rho = spearman(x, y)
    perms = [spearman(x, [y[i] for i in perm]) for perm in itertools.permutations(range(7))]
    p_rho_two = sum(abs(r) >= abs(rho) - 1e-12 for r in perms) / len(perms)
    p_rho_one = sum(r >= rho - 1e-12 for r in perms) / len(perms)

    json.dump({"games": [{k: g[k] for k in ("log", "map", "kills", "deaths", "result")} for g in r2],
               "means": means, "order": order, "pairs": pairs,
               "spearman_with_table1": rho, "spearman_p_two_sided": p_rho_two, "spearman_p_one_sided": p_rho_one},
              open(HERE / "rule2_holm.json", "w"), indent=1)

    L = ["# Job 2. Rule 2's 21 pair comparisons, with p-values and Holm", "",
         "Generated by `tools/rule2_holm.py` from `results/2026-11-06-new-rules/logs-paid-sample/` (12 games at 0.5 s a turn, one on each core map). Checks passed: in every game the kills add up to the deaths; per-type kills equal the totals; the tool's ten printed pairs are reproduced digit for digit.", "",
         "Kills a game: " + ", ".join(f"{SHORT[m]} {means[m]:.2f}" for m in order) + ".", "",
         "*Original*: the 95% range `tables.py` printed (bootstrap over the 12 games, one shared seed-1 stream; no p-value). *Sign-flip*: exact two-sided test on the 12 per-game differences (4,096 sign patterns; the test the plan names). *Bootstrap p*: twice the smaller share of 10,000 resampled mean differences at or beyond zero (each pair its own seed-1 stream). Holm across all 21 pairs.", "",
         "| Pair | Difference a game | Games a better / b better | Original 95% range | Clear before correction | Sign-flip p | Holm | Bootstrap p | Holm |",
         "|---|---|---|---|---|---|---|---|---|"]
    for p in pairs:
        L.append(f"| {SHORT[p['a']]} > {SHORT[p['b']]} | {p['diff']:+.2f} | {p['a_better']} / {p['b_better']} | {p['orig_lo']:+.2f} to {p['orig_hi']:+.2f} | {'yes' if p['orig_clear'] else 'no'} | {p['p_signflip']:.4f} | {p['p_signflip_holm']:.3f} | {fmt_p(p['p_boot'])} | {fmt_h(p['p_boot_holm'])} |")
    clear_sf = [p for p in pairs if p["p_signflip_holm"] < 0.05]
    clear_bt = [p for p in pairs if p["p_boot_holm"] < 0.05]
    raw_sf = [p for p in pairs if p["p_signflip"] < 0.05]
    L += ["",
          f"- Clear before correction: {sum(p['orig_clear'] for p in pairs)} by the original ranges; {len(raw_sf)} by the sign-flip test (p < 0.05).",
          f"- **Clear after Holm, sign-flip test: {len(clear_sf)} of 21**: " + ("; ".join(f"{SHORT[p['a']]} > {SHORT[p['b']]} ({p['diff']:+.2f}, Holm {p['p_signflip_holm']:.3f})" for p in clear_sf) or "none") + ".",
          f"- Clear after Holm, bootstrap p: {len(clear_bt)} of 21: " + ("; ".join(f"{SHORT[p['a']]} > {SHORT[p['b']]} (Holm {fmt_h(p['p_boot_holm'])})" for p in clear_bt) or "none") + ".",
          f"- Smallest p the sign-flip test can give on 12 games: {2 / 4096:.5f} (all 12 games one way); Holm's first step needs p under {0.05 / 21:.5f}.",
          f"- Rank correlation of Rule 2 kills with Table 1 kills over the seven models: {rho:+.3f}; exact permutation p over all 5,040 orders {p_rho_two:.4f} two-sided ({p_rho_one:.4f} one-sided). (This is a planned secondary measure, one test.)"]
    (HERE / "rule2_holm.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
