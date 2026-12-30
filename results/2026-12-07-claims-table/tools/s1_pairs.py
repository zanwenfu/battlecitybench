"""(a) Which agent pairs the solo score tells apart, with hints on and with hints off. Rule: ../reanalyses.md, part (a),
written before this ran. Free: reads results/paper/per_game.csv only.

    nice -n 10 python3 -I results/2026-12-07-claims-table/tools/s1_pairs.py      # repo root

Per pair: A's kills minus B's kills in the same game (map, variation); 95% interval resampling maps (10,000 draws,
seed 0); exact two-sided sign-flip on per-map sums; Holm over the 21 pairs within each condition.
"""
import collections
import csv
import importlib.util
import itertools
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parents[1] / "outputs"
_spec = importlib.util.spec_from_file_location("stats", ROOT / "results/2026-11-04-statistics/tools/stats.py")
S = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(S)

AGENTS = [("Opus", "Claude Opus 5.5"), ("Sol", "gpt-6.1-sol"), ("Sonnet", "Claude Sonnet 5.5"), ("Haiku", "Claude Haiku 5.5"),
          ("Luna", "gpt-6-luna"), ("GLM", "GLM 5 (open weights)"), ("Jev", "TypeSafe Jev 1.14")]
TIER = {"Opus": 0, "Sol": 0, "Sonnet": 1, "Haiku": 1, "Luna": 1, "GLM": 1, "Jev": 2}
TIER_NAME = {0: "top", 1: "middle", 2: "bottom"}
R2 = {"Opus": 0.35, "Sol": 0.29, "Haiku": 2.08, "Sonnet": 3.03, "Luna": 0.94, "Jev": 1.55, "GLM": 6.67}  # final-reading.md
CONDS = (("on", "common105"), ("off", "nohints"))
BOOT, SEED = 10_000, 0


def load():
    data = {c: {a: {} for a, _ in AGENTS} for c, _ in CONDS}
    name_of = {full: short for short, full in AGENTS}
    table_of = {t: c for c, t in CONDS}
    with open(ROOT / "results/paper/per_game.csv", newline="") as f:
        for r in csv.DictReader(f):
            if r["table"] in table_of and r["player"] in name_of:
                key = (int(r["map"]), int(r["variation"]))
                d = data[table_of[r["table"]]][name_of[r["player"]]]
                assert key not in d, ("two rows for", r["table"], r["player"], key)
                d[key] = {"kills": int(r["kills"]), "won": float(r["result"] == "won")}
    return data


def main():
    data = load()
    counts = {c: {a: len(data[c][a]) for a, _ in AGENTS} for c, _ in CONDS}
    assert all(n == 105 for n in counts["on"].values()), counts["on"]
    assert all(counts["off"][a] == (36 if a == "GLM" else 105) for a, _ in AGENTS), counts["off"]
    core = sorted(data["off"]["GLM"])
    assert len(core) == 36 and len({m for m, _ in core}) == 12

    # Data check against final-reading.md R2 (kills a game lost without hints; GLM on its 36 games).
    check = []
    for a, _ in AGENTS:
        keys = sorted(data["off"][a])
        lost = sum(data["on"][a][k]["kills"] - data["off"][a][k]["kills"] for k in keys) / len(keys)
        check.append((a, len(keys), lost, R2[a], abs(round(lost, 2) - R2[a]) < 0.005))
    assert all(ok for *_, ok in check), check

    rows = []
    for set_name in ("main", "core36"):
        for cond, _ in CONDS:
            for metric in ("kills", "won"):
                block = []
                for (a, _), (b, _) in itertools.combinations(AGENTS, 2):
                    if set_name == "core36":
                        keys = core
                    else:
                        keys = sorted(set(data[cond][a]) & set(data[cond][b]))
                    groups = collections.defaultdict(list)
                    for k in keys:
                        groups[k[0]].append(data[cond][a][k][metric] - data[cond][b][k][metric])
                    groups = dict(groups)
                    mean = S.mean_of(groups)
                    lo, hi = S.cluster_boot(groups, BOOT, SEED)
                    p = S.signflip(groups)
                    across = TIER[a] != TIER[b]
                    block.append({"set": set_name, "condition": f"hints {cond}", "metric": metric, "pair": f"{a} - {b}", "a": a, "b": b,
                                  "games": len(keys), "maps": len(groups), "a_mean": sum(data[cond][a][k][metric] for k in keys) / len(keys),
                                  "b_mean": sum(data[cond][b][k][metric] for k in keys) / len(keys), "diff": mean, "lo": lo, "hi": hi, "p": p,
                                  "across_tiers": across, "tiers": f"{TIER_NAME[TIER[a]]} - {TIER_NAME[TIER[b]]}"})
                for row, h in zip(block, S.holm([r["p"] for r in block])):
                    row["holm"] = h
                    row["separates"] = h < 0.05
                    # Every pair is listed higher tier first (AGENTS is in tier order), so the tiers' direction is diff > 0.
                    row["tier_direction"] = (row["diff"] > 0) if row["across_tiers"] else None
                rows += block

    with open(OUT / "s1_pairs.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        for r in rows:
            w.writerow({k: (f"{v:.6g}" if isinstance(v, float) else v) for k, v in r.items()})

    P = lambda p: "<0.0001" if p < 0.0001 else f"{p:.4f}"  # noqa: E731
    L = ["# (a) Which agent pairs the solo score tells apart, hints on and off (generated by tools/s1_pairs.py)", "",
         "Rule: ../reanalyses.md, part (a). Per pair: A minus B in the same game; 95% interval resampling maps (10,000 draws, seed 0); "
         "exact sign-flip on per-map sums; Holm over the 21 pairs within each condition and metric. Exploratory.", "",
         "Data check (kills a game lost without hints, against final-reading.md R2): " +
         "; ".join(f"{a} {lost:+.2f} on {n} games (R2 {r2:+.2f}) {'ok' if ok else 'DIFFERS'}" for a, n, lost, r2, ok in check), ""]
    verdicts = {}
    for set_name, title in (("main", "All games (hints off: 36 games for the pairs with GLM)"), ("core36", "Both conditions on the same 36 core-map games")):
        L += [f"## {title}", ""]
        for metric in ("kills", "won"):
            for cond, _ in CONDS:
                block = [r for r in rows if r["set"] == set_name and r["metric"] == metric and r["condition"] == f"hints {cond}"]
                means = {}
                for r in block:
                    means.setdefault(r["a"], (r["a_mean"], r["games"]))
                    means.setdefault(r["b"], (r["b_mean"], r["games"]))
                L += [f"### {'Kills a game' if metric == 'kills' else 'Wins a game'}, hints {cond}", "",
                      "Agent means on the games of their pairs: " + ", ".join(f"{a} {m:.2f}" for a, (m, _) in means.items() if set_name == "core36" or a != "GLM" or cond == "on")
                      + (f"; GLM {means['GLM'][0]:.2f} (36 games)" if set_name == "main" and cond == "off" else ""), "",
                      "| Pair | Tiers | Games | Difference (95% by map) | p | Holm | Separates |", "|---|---|---|---|---|---|---|"]
                for r in block:
                    L.append(f"| {r['pair']} | {r['tiers']} | {r['games']} | {r['diff']:+.2f} ({r['lo']:+.2f} to {r['hi']:+.2f}) | {P(r['p'])} | {P(r['holm'])} | "
                             f"{'yes' if r['separates'] else 'no'} |")
                across = [r for r in block if r["across_tiers"]]
                inside = [r for r in block if not r["across_tiers"]]
                fail = [r["pair"] for r in across if not (r["separates"] and r["tier_direction"])]
                extra = [r["pair"] for r in inside if r["separates"]]
                fits = not fail and not extra
                verdicts[(set_name, metric, cond)] = (len(across) - len(fail), len(across), len(extra), len(inside), fail, extra, fits)
                L += ["", f"Pairs separated: {sum(r['separates'] for r in block)} of 21. Across tiers: {len(across) - len(fail)} of {len(across)} separate in the tiers' direction"
                      + (f" (not: {', '.join(fail)})" if fail else "") + f". Inside a tier: {len(extra)} of {len(inside)} separate" + (f" ({', '.join(extra)})" if extra else "")
                      + f". The rule's verdict (" + ("main" if metric == "kills" and set_name == "main" else "reported, no verdict") + f"): {'fits' if fits else 'does not fit'}.", ""]
    (OUT / "s1_pairs.md").write_text("\n".join(L) + "\n")
    (OUT / "s1_pairs_summary.json").write_text(json.dumps({f"{s}|{m}|hints {c}": {"across_separated": v[0], "across": v[1], "inside_separated": v[2], "inside": v[3],
                                                                                   "across_failing": v[4], "inside_separating": v[5], "fits": v[6]}
                                                          for (s, m, c), v in verdicts.items()}, indent=1) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
