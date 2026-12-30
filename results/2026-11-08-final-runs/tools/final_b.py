"""Run B of the final list: limited bullets on the 23 other maps for six models, tested as planned (free: no model, no key).

    nice -n 10 python3 results/2026-11-08-final-runs/tools/final_b.py LOGS     # from the repo root; LOGS: a folder of the
                                                                                # run's .jsonl files, or the .tar.xz of them
Plan: research_notes/analysis_plan_confirm_2026-11-08.md, amendment of 8 Nov about 11:10 pm ET. Definitions are
q2_adjusted.py's, imported from it: need = the normal game's firing answers / 30; cut = the normal game's share of answers
asking to fire minus the rule game's, in points; placebo = the normal game on variation 7 in place of the rule game.
- On the 138 new games alone (95% ranges resample the 23 maps, 10,000 draws, seed 1):
  B2 (pass condition) the slope of cut on need within models; B3 (pass condition) B2's slope minus the placebo's, paired
  by map; B1 (reported) the rank correlation of cut with need; B4 per model, rule minus normal for the share asking to
  fire, kills per firing answer and kills a game, sign-flip by map with 200,000 random patterns (seed 1), Holm over 18.
- Then pooled over all 35 maps with the first 84 games (Opus on its 12): the same, Holm over 21.
Writes results/2026-11-08-final-runs/final-b.md and final-b-games.csv.
"""
from __future__ import annotations

import csv
import json
import random
import sys
import tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[1]
BUL = ROOT / "results/2026-11-08-limited-bullets"
Q2 = ROOT / "results/2026-11-08-q2-adjusted"
sys.path.insert(0, str(BUL / "tools"))
sys.path.insert(0, str(Q2 / "tools"))
from paid_summary import NAMES, counts  # noqa: E402
from q2_adjusted import MODELS, STOCK, boot_maps, f2, holm, mean, spearman, within  # noqa: E402
from q2_extract import FIRST  # noqa: E402
from read_paid import TABLE1, records  # noqa: E402

OTHER23 = (2, 3, 4, 5, 6, 7, 8, 9, 11, 14, 16, 18, 19, 21, 22, 23, 24, 26, 27, 31, 32, 33, 35)
CORE = (1, 10, 12, 13, 15, 17, 20, 25, 28, 29, 30, 34)
NEW = ("Sol", "Sonnet", "Haiku", "Luna", "GLM", "Jev")
PATTERNS = 200_000
MEASURES = (("Share of answers asking to fire", "asked_fire", "answers", 100, " points"),
            ("Kills per firing answer", "kills", "firing_answers", 1, ""),
            ("Kills a game", "kills", None, 1, ""))


def normal_games(maps, variations):
    """Table 1's games (prompt v1.2) for every model on these maps and variations, counted as the published tables are."""
    wanted = {}
    for model, label in TABLE1.items():
        manifest = json.loads(next((ROOT / "results").glob(f"*/sweeps/{label}.json")).read_text())
        for g in manifest["games"]:
            key = (NAMES[model], int(g["stage"]), int(g["seed"]))
            if key[1] in maps and key[2] in variations:
                wanted[g["log"]] = key
    out = {}
    archives = [ROOT / "results" / f"{a}.tar.xz" for a in FIRST]
    archives += [a for a in sorted((ROOT / "results").glob("*/logs/*.tar.xz")) if a not in archives]
    for archive in archives:
        if len(out) == len(wanted):
            break
        with tarfile.open(archive) as tar:
            for member in tar:
                key = wanted.get(member.name)
                if key is not None and key not in out:
                    out[key] = counts(records(tar.extractfile(member).read().decode()), False)
    assert len(out) == len(wanted) == 7 * len(maps) * len(variations), (len(out), len(wanted))
    return out


def rule_games(src: Path):
    """The run's limited-bullets games: (model, map) -> counts; every one checked to be what the plan says."""
    if src.is_dir():
        texts = [p.read_text() for p in sorted(src.glob("*.jsonl"))]
    else:
        with tarfile.open(src) as tar:
            texts = [tar.extractfile(m).read().decode() for m in tar if m.name.endswith(".jsonl")]
    out = {}
    for text in texts:
        rows = records(text)
        c = rows[0]
        if c.get("prompt_version") != "1.2-ammo2":
            continue  # the hints-off games of Run A share the folder
        assert c.get("ammo") == 30 and c.get("fire_once") and int(c["seed"]) == 6 and int(c["stage"]) in OTHER23, c
        key = (NAMES[c["model"]], int(c["stage"]))
        assert key[0] in NEW and key not in out, key
        g = counts(rows, True)
        assert g["result"] not in ("stopped", "error"), (key, g["result"])
        out[key] = g
    assert len(out) == len(NEW) * len(OTHER23), len(out)
    return out


def flip_p(per, rng):
    """per: per map (rule_num, rule_den, normal_num, normal_den). Pooled rule minus pooled normal, and its two-sided
    sign-flip p by map: exact up to 16 maps, else PATTERNS random patterns."""
    def stat(flips):
        a = b = c = d = 0.0
        for (rn, rd, nn, nd), f in zip(per, flips):
            if f:
                rn, rd, nn, nd = nn, nd, rn, rd
            a, b, c, d = a + rn, b + rd, c + nn, d + nd
        return a / b - c / d
    obs = stat([False] * len(per))
    if len(per) <= 16:
        import itertools
        null = [stat(f) for f in itertools.product((False, True), repeat=len(per))]
        return obs, sum(abs(v) >= abs(obs) - 1e-12 for v in null) / len(null), "exact"
    hits = sum(abs(stat([rng.random() < 0.5 for _ in per])) >= abs(obs) - 1e-12 for _ in range(PATTERNS))
    return obs, (hits + 1) / (PATTERNS + 1), f"{PATTERNS:,} random"


def per_model_tests(rows, models, title):
    rng = random.Random(1)
    tests = []
    for name, num, den, scale, unit in MEASURES:
        for m in models:
            g = sorted((r for r in rows if r["model"] == m), key=lambda r: r["map"])
            per = [(r[f"rule_{num}"], r[f"rule_{den}"] if den else 1.0, r[f"normal_{num}"], r[f"normal_{den}"] if den else 1.0)
                   for r in g]
            obs, p, kind = flip_p(per, rng)
            tests.append({"measure": name, "model": m, "maps": len(g), "obs": obs * scale, "unit": unit, "p": p, "kind": kind})
    for t, a in zip(tests, holm([t["p"] for t in tests])):
        t["holm"] = a
    L = [f"**{title}** (rule minus normal; sign-flip by map; Holm over the {len(tests)} tests)", "",
         "| Measure | Model | Maps | Rule minus normal | p | Holm | Clear after Holm |", "|---|---|---|---|---|---|---|"]
    for t in tests:
        d = 1 if t["unit"] else (3 if t["measure"] == "Kills per firing answer" else 2)
        L.append(f"| {t['measure']} | {t['model']} | {t['maps']} | {t['obs']:+.{d}f}{t['unit']} | {t['p']:.4f} ({t['kind']}) | "
                 f"{t['holm']:.4f} | {'**yes**' if t['holm'] < 0.05 else 'no'} |")
    return L, tests


def row(m, s, rule, n6, n7):
    f_rule, f_norm, f7 = rule["asked_fire"] / rule["answers"], n6["asked_fire"] / n6["answers"], n7["asked_fire"] / n7["answers"]
    out = {"model": m, "map": s, "cut": 100 * (f_norm - f_rule), "need": n6["firing_answers"] / STOCK, "placebo": 100 * (f_norm - f7)}
    for side, g in (("rule", rule), ("normal", n6)):
        for k in ("result", "kills", "lives_lost", "answers", "asked_fire", "bullets", "firing_answers"):
            out[f"{side}_{k}"] = g[k]
    return out


def need_tests(G, maps, label):
    tests = [("B2, the slope of cut on need within models (points per stock of 30)", boot_maps(G, lambda ss: within(ss, "need", "cut"), maps)),
             ("B3, B2's slope minus the placebo's, paired by map",
              boot_maps(G, lambda ss: within(ss, "need", "cut") - within(ss, "need", "placebo"), maps)),
             ("The placebo's own slope within models", boot_maps(G, lambda ss: within(ss, "need", "placebo"), maps)),
             ("B1, the rank correlation of cut with need (reported; it can pass from differences between models alone)",
              boot_maps(G, lambda ss: spearman([g["need"] for g in ss], [g["cut"] for g in ss]), maps))]
    L = [f"**{label}** (95% ranges resampling the {len(maps)} maps, 10,000 draws, seed 1)", "", "| Test | Estimate |", "|---|---|"]
    L += [f"| {name} | {f2(t)} |" for name, t in tests]
    passed = tests[0][1][1] > 0 and tests[1][1][1] > 0
    return L, passed, tests


def main():
    src = Path(sys.argv[1])
    rule = rule_games(src)
    normal = normal_games(OTHER23, (6, 7))
    new = [row(m, s, rule[(m, s)], normal[(m, s, 6)], normal[(m, s, 7)]) for m in NEW for s in OTHER23]
    # The first 84 games (variation 6 of the 12 core maps), as q2_adjusted.py reads them
    num = lambda r: {k: (float(v) if k not in ("model", "result") and not k.endswith("_result") else v) for k, v in r.items()}  # noqa: E731
    first = [num(r) for r in csv.DictReader(open(BUL / "paid-games.csv"))]
    n7 = {(r["model"], int(r["map"])): num(r) for r in csv.DictReader(open(Q2 / "cache/normal-games.csv")) if r["variation"] == "7"}
    old = []
    for r in first:
        m, s = r["model"], int(r["map"])
        rr = {k[5:]: r[k] for k in r if k.startswith("rule_")}
        nn = {k[7:]: r[k] for k in r if k.startswith("normal_")}
        old.append(row(m, s, rr, nn, n7[(m, s)]))
    assert len(old) == 84

    L = ["# Run B: limited bullets on the 23 other maps (written by tools/final_b.py)", "",
         f"{len(new)} new games: {', '.join(NEW)} on maps {', '.join(map(str, OTHER23))}, variation 6, prompt 1.2-ammo2 (30 "
         "bullets, one an answer), each paired with its Table 1 game on the same map and variation; the placebo uses its "
         "variation-7 game. Plan: research_notes/analysis_plan_confirm_2026-11-08.md, amendment.", ""]
    L += ["## Each model, the new games", "", "| Model | Asks to fire: rule / normal | Kills a game: rule / normal | "
          "Games that needed a cut (normal over 30 firing answers) |", "|---|---|---|---|"]
    for m in NEW:
        g = [r for r in new if r["model"] == m]
        L.append(f"| {m} | {100 * sum(r['rule_asked_fire'] for r in g) / sum(r['rule_answers'] for r in g):.0f}% / "
                 f"{100 * sum(r['normal_asked_fire'] for r in g) / sum(r['normal_answers'] for r in g):.0f}% | "
                 f"{mean(r['rule_kills'] for r in g):.2f} / {mean(r['normal_kills'] for r in g):.2f} | "
                 f"{sum(r['normal_firing_answers'] > STOCK for r in g)} of {len(g)} |")
    L.append("")
    t, passed, _ = need_tests(new, list(OTHER23), "The planned tests on the 138 new games alone")
    L += ["## Does the cut track need? (confirmation)", ""] + t + [""]
    L.append(f"**Verdict by the plan:** {'B2 and B3 both pass: found on 12 maps, confirmed on 23 fresh maps (six models).' if passed else 'B2 and B3 do not both pass: see the plan for what the paper says.'}")
    L.append("")
    t4, _ = per_model_tests(new, NEW, "B4, each model on its 23 new games")
    L += t4 + [""]
    pooled = old + new
    t, _, _ = need_tests(pooled, sorted(set(CORE) | set(OTHER23)), "Pooled over all 35 maps (the first 84 games and the new 138)")
    L += ["## Pooled over all 35 maps", ""] + t + [""]
    t4p, _ = per_model_tests(pooled, MODELS, "Each model pooled (Opus on its 12 maps, the others on 35)")
    L += t4p
    (HERE / "final-b.md").write_text("\n".join(L) + "\n")
    with open(HERE / "final-b-games.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(new[0]))
        w.writeheader()
        w.writerows(new)
    print("\n".join(L))


if __name__ == "__main__":
    main()
