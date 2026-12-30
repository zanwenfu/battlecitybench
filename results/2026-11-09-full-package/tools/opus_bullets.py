"""Opus under limited bullets on the 23 fresh maps (the Full package, 9 Nov), with the six models' Run B (free: no model).

    nice -n 10 python3 results/2026-11-09-full-package/tools/opus_bullets.py LOGS    # from the repo root; LOGS: a folder
                                                                                   # of the package's .jsonl files or a .tar.xz

Every definition, test and setting is Run B's (results/2026-11-08-final-runs/tools/final_b.py, imported): need, cut,
placebo; B2 and B3 by resampling maps; the per-model sign-flip by map (200,000 random patterns, seed 1) with Holm.
Added after Run B, so reported as an addition, not as its planned tests: (1) Opus alone on its 23 games; (2) all seven
models on the 23 fresh maps (B4 with Holm over 21; B2 and B3 on 161 games); (3) all seven pooled over all 35 maps.
Writes results/2026-11-09-full-package/opus-bullets.md and opus-bullets-games.csv.
"""
from __future__ import annotations

import csv
import sys
import tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "results/2026-11-08-final-runs/tools"))
import final_b as fb  # noqa: E402

num = lambda r: {k: (float(v) if k not in ("model", "result") and not k.endswith("_result") else v) for k, v in r.items()}  # noqa: E731


def opus_games(src: Path) -> dict:
    texts = ([p.read_text() for p in sorted(src.glob("*.jsonl"))] if src.is_dir() else
             [t.extractfile(m).read().decode() for t in [tarfile.open(src)] for m in t if m.name.endswith(".jsonl")])
    out = {}
    for text in texts:
        rows = fb.records(text)
        c = rows[0]
        if c.get("prompt_version") != "1.2-ammo2":
            continue  # the duels and arena games share the folder
        assert c.get("ammo") == 30 and c.get("fire_once") and int(c["seed"]) == 6 and int(c["stage"]) in fb.OTHER23, c
        key = (fb.NAMES[c["model"]], int(c["stage"]))
        assert key[0] == "Opus" and key not in out, key
        g = fb.counts(rows, True)
        assert g["result"] not in ("stopped", "error", "cost_limit"), (key, g["result"])
        out[key] = g
    assert len(out) == len(fb.OTHER23), len(out)
    return out


def main():
    rule = opus_games(Path(sys.argv[1]))
    normal = fb.normal_games(fb.OTHER23, (6, 7))
    opus = [fb.row("Opus", s, rule[("Opus", s)], normal[("Opus", s, 6)], normal[("Opus", s, 7)]) for s in fb.OTHER23]
    six = [num(r) for r in csv.DictReader(open(ROOT / "results/2026-11-08-final-runs/final-b-games.csv"))]
    assert len(six) == 138
    first = [num(r) for r in csv.DictReader(open(fb.BUL / "paid-games.csv"))]
    n7 = {(r["model"], int(r["map"])): num(r) for r in csv.DictReader(open(fb.Q2 / "cache/normal-games.csv")) if r["variation"] == "7"}
    old = []
    for r in first:
        m, s = r["model"], int(r["map"])
        old.append(fb.row(m, s, {k[5:]: r[k] for k in r if k.startswith("rule_")}, {k[7:]: r[k] for k in r if k.startswith("normal_")}, n7[(m, s)]))
    assert len(old) == 84

    L = ["# Opus under limited bullets on the 23 fresh maps (written by tools/opus_bullets.py)", "",
         "Opus on maps " + ", ".join(map(str, fb.OTHER23)) + ", variation 6, prompt 1.2-ammo2 (30 bullets, one an answer), "
         "each paired with its Table 1 game on the same map and variation (placebo: variation 7); the six other models' games "
         "are Run B's. Added after Run B's plan, so reported as an addition.", ""]
    g = opus
    L += ["## Opus's 23 games", "", "| Asks to fire: rule / normal | Kills a game: rule / normal | Kills per firing answer: rule / normal | "
          "Games that needed a cut | Results (rule) |", "|---|---|---|---|---|",
          f"| {100 * sum(r['rule_asked_fire'] for r in g) / sum(r['rule_answers'] for r in g):.0f}% / "
          f"{100 * sum(r['normal_asked_fire'] for r in g) / sum(r['normal_answers'] for r in g):.0f}% | "
          f"{fb.mean(r['rule_kills'] for r in g):.2f} / {fb.mean(r['normal_kills'] for r in g):.2f} | "
          f"{sum(r['rule_kills'] for r in g) / sum(r['rule_firing_answers'] for r in g):.3f} / "
          f"{sum(r['normal_kills'] for r in g) / sum(r['normal_firing_answers'] for r in g):.3f} | "
          f"{sum(r['normal_firing_answers'] > fb.STOCK for r in g)} of {len(g)} | "
          + ", ".join(f"{k} {v}" for k, v in sorted(__import__('collections').Counter(r['rule_result'] for r in g).items())) + " |", ""]
    t, _ = fb.per_model_tests(opus, ["Opus"], "Opus alone on its 23 new games")
    L += t + [""]
    fresh = six + opus
    t, _ = fb.per_model_tests(fresh, fb.MODELS, "All seven models on the 23 fresh maps")
    L += t + [""]
    t, passed, _ = fb.need_tests(fresh, list(fb.OTHER23), "All seven models on the 23 fresh maps (161 games)")
    L += ["## Does the cut track need, with Opus?", ""] + t + ["", f"B2 and B3 both clear: {'yes' if passed else 'no'}.", ""]
    pooled = old + fresh
    t, passed, _ = fb.need_tests(pooled, sorted(set(fb.CORE) | set(fb.OTHER23)), "All seven pooled over all 35 maps (245 games)")
    L += t + ["", f"B2 and B3 both clear: {'yes' if passed else 'no'}.", ""]
    t, _ = fb.per_model_tests(pooled, fb.MODELS, "Each model pooled over all 35 maps")
    L += t
    (HERE / "opus-bullets.md").write_text("\n".join(L) + "\n")
    with open(HERE / "opus-bullets-games.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(opus[0]))
        w.writeheader()
        w.writerows(opus)
    print("\n".join(L))


if __name__ == "__main__":
    main()
