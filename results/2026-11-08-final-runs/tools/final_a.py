"""Run A of the final list: hints off for Sonnet and Jev on the other 23 maps, and Question 1 tested as planned (free).

    nice -n 10 python3 results/2026-11-08-final-runs/tools/final_a.py LOGS     # from the repo root; LOGS: a folder of the
                                                                                # run's .jsonl files, or the .tar.xz of them
Plan: research_notes/analysis_plan_confirm_2026-11-08.md (A1-A3) and its amendment of 8 Nov about 11:10 pm ET.
With hints: Table 1's games (results/paper/per_game.csv, table common105). Without hints (prompt 1.2-nohints, the same
settings): per_game.csv's table nohints, the games of 8 Nov (results/2026-11-08-q1q2/logs/; a game stopped on purpose is
left out, its replay stands in), and this run's games. Kills a game, without minus with, paired by game.
- A1: each model, sign-flip by map on per-map sums (exact for 12 maps; 200,000 random patterns, seed 1, for 35), Holm over
  the 7 models; 95% ranges resample maps (10,000 draws, seed 1).
- A2: per map, the mean over the weaker models of (without minus with) minus the mean over the stronger two (Opus, Sol),
  every game on the map; with all five weaker (GLM on its 12 maps only), without GLM, and with each weaker model left out.
- A3: the stronger two, "the 95% range rules out a loss of more than X kills".
Writes results/2026-11-08-final-runs/final-a.md.
"""
from __future__ import annotations

import csv
import itertools
import json
import random
import sys
import tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[1]
PLAYERS = {"claude-opus-5-5": "Opus", "global.openai.gpt-6.1-sol": "Sol", "claude-sonnet-5-5": "Sonnet",
           "claude-haiku-5-5": "Haiku", "global.openai.gpt-6-luna": "Luna", "zai.glm-5": "GLM", "jev-1.14.0": "Jev"}
TABLE_NAMES = {"Claude Opus 5.5": "Opus", "gpt-6.1-sol": "Sol", "Claude Sonnet 5.5": "Sonnet", "Claude Haiku 5.5": "Haiku",
               "gpt-6-luna": "Luna", "GLM 5 (open weights)": "GLM", "TypeSafe Jev 1.14": "Jev"}
MODELS = ("Opus", "Sol", "Sonnet", "Haiku", "Luna", "GLM", "Jev")
STRONGER, WEAKER = ("Opus", "Sol"), ("Sonnet", "Haiku", "Luna", "GLM", "Jev")
DRAWS, PATTERNS = 10_000, 200_000


def texts(src: Path):
    if src.is_dir():
        for p in sorted(src.glob("*.jsonl")):
            yield p.read_text()
    else:
        with tarfile.open(src) as tar:
            for m in tar:
                if m.isfile() and m.name.endswith(".jsonl"):
                    yield tar.extractfile(m).read().decode()


def load(src: Path):
    rows = list(csv.DictReader(open(ROOT / "results/paper/per_game.csv")))
    withh = {(TABLE_NAMES[r["player"]], int(r["map"]), int(r["variation"])): int(r["kills"])
             for r in rows if r["table"] == "common105" and r["player"] in TABLE_NAMES}
    without = {(TABLE_NAMES[r["player"]], int(r["map"]), int(r["variation"])): int(r["kills"])
               for r in rows if r["table"] == "nohints" and r["player"] in TABLE_NAMES}
    # Each game's result (won, eagle, dead, timeout), for the secondary measures
    results = {(side, TABLE_NAMES[r["player"]], int(r["map"]), int(r["variation"])): r["result"]
               for r in rows for side, table in (("with", "common105"), ("without", "nohints"))
               if r["table"] == table and r["player"] in TABLE_NAMES}
    sources = [*sorted((ROOT / "results/2026-11-08-q1q2/logs").glob("*.tar.xz")), src]
    added = {}
    for s in sources:
        n = 0
        for text in texts(s):
            lines = text.splitlines()
            first, last = json.loads(lines[0]), json.loads(lines[-1])
            if first.get("prompt_version") != "1.2-nohints" or "result" not in last or last["result"] == "stopped":
                continue
            assert last["result"] != "error", (first["model"], first["stage"], first["seed"])
            key = (PLAYERS[first["model"]], int(first["stage"]), int(first["seed"]))
            if key in without:  # per_game.csv carries these games once the tables are rebuilt with them (9 Nov)
                assert without[key] == sum(last["kills"].values()), f"differs: {key}"
                continue
            without[key] = sum(last["kills"].values())
            results[("without", *key)] = last["result"]
            n += 1
        added[s.name] = n
    return withh, without, added, results


def boot_maps(keys, stat):
    maps = sorted({k[1] for k in keys})
    by = {m: [k for k in keys if k[1] == m] for m in maps}
    rng = random.Random(1)
    draws = sorted(stat([k for _ in maps for k in by[rng.choice(maps)]]) for _ in range(DRAWS))
    return stat(keys), draws[int(0.025 * DRAWS)], draws[int(0.975 * DRAWS) - 1]


def flip_p(sums):
    """Two-sided sign-flip p of the mean of per-map sums: exact up to 16 maps, else PATTERNS random patterns (seed 1)."""
    obs = abs(sum(sums))
    if len(sums) <= 16:
        null = [abs(sum(s * x for s, x in zip(sg, sums))) for sg in itertools.product((1, -1), repeat=len(sums))]
        return sum(v >= obs - 1e-9 for v in null) / len(null), "exact"
    rng = random.Random(1)
    hits = sum(abs(sum(x if rng.random() < 0.5 else -x for x in sums)) >= obs - 1e-9 for _ in range(PATTERNS))
    return (hits + 1) / (PATTERNS + 1), f"{PATTERNS:,} random"


def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    adj, run = [0.0] * len(ps), 0.0
    for rank, i in enumerate(order):
        run = max(run, min(1.0, (len(ps) - rank) * ps[i]))
        adj[i] = run
    return adj


def fmt(t):
    v, lo, hi = t
    return f"{v:+.2f} ({lo:+.2f} to {hi:+.2f}){' **clear**' if lo > 0 or hi < 0 else ''}"


def main():
    withh, without, added, results = load(Path(sys.argv[1]))
    diff = {k: without[k] - withh[k] for k in without if k in withh}
    assert len(diff) == len(without)
    counts = {m: sum(k[0] == m for k in diff) for m in MODELS}
    assert counts == {"Opus": 105, "Sol": 105, "Sonnet": 105, "Haiku": 105, "Luna": 105, "GLM": 36, "Jev": 105}, counts
    L = ["# Question 1: hints off, all 7 models (written by tools/final_a.py)", "",
         f"Games without hints a model: {', '.join(f'{m} {counts[m]}' for m in MODELS)}. Added from the logs: "
         + ", ".join(f"{k} {v}" for k, v in added.items()) + ". Kills a game, without minus with, paired by game.", "",
         "## A1, each model", "", "| Model | Games | Maps | Kills a game: with / without | Without minus with (95% by map) | "
         "Maps worse / better | p (sign-flip by map) | Holm over 7 |", "|---|---|---|---|---|---|---|---|"]
    rows = []
    for m in MODELS:
        keys = sorted(k for k in diff if k[0] == m)
        maps = sorted({k[1] for k in keys})
        sums = [sum(diff[k] for k in keys if k[1] == s) for s in maps]
        p, kind = flip_p(sums)
        rows.append((m, keys, maps, sums, p, kind, boot_maps(keys, lambda ks: sum(diff[k] for k in ks) / len(ks))))
    for r, a in zip(rows, holm([r[4] for r in rows])):
        m, keys, maps, sums, p, kind, b = r
        L.append(f"| {m} | {len(keys)} | {len(maps)} | {sum(withh[k] for k in keys) / len(keys):.2f} / "
                 f"{sum(without[k] for k in keys) / len(keys):.2f} | {fmt(b)} | {sum(x < 0 for x in sums)} / "
                 f"{sum(x > 0 for x in sums)} | {p:.4f} ({kind}) | {a:.4f}{' **clear**' if a < 0.05 else ''} |")
    L += ["", "## A2, the weaker models against the stronger two", "",
          "Per map: the mean over the weaker models' games of (without minus with) minus the mean over Opus's and Sol's; "
          "negative means the weaker lose more without hints. 95% ranges resample maps.", "",
          "| Weaker group | Maps | Weaker minus stronger (95% by map) | p (sign-flip by map) |", "|---|---|---|---|"]

    def contrast(weaker):
        def stat(keys_maps):
            vals = []
            for s in keys_maps:
                w = [diff[k] for k in diff if k[1] == s and k[0] in weaker]
                st = [diff[k] for k in diff if k[1] == s and k[0] in STRONGER]
                if w and st:
                    vals.append(sum(w) / len(w) - sum(st) / len(st))
            return sum(vals) / len(vals)
        maps = sorted({k[1] for k in diff if k[0] in weaker})
        per_map = {s: stat([s]) for s in maps}
        rng = random.Random(1)
        draws = sorted(sum(per_map[rng.choice(maps)] for _ in maps) / len(maps) for _ in range(DRAWS))
        p, kind = flip_p([per_map[s] for s in maps])
        return len(maps), (stat(maps), draws[int(0.025 * DRAWS)], draws[int(0.975 * DRAWS) - 1]), p, kind

    groups = [("All five (GLM on its 12 maps)", WEAKER), ("Without GLM", tuple(m for m in WEAKER if m != "GLM"))]
    groups += [(f"Without {x}", tuple(m for m in WEAKER if m != x)) for x in WEAKER if x != "GLM"]
    for name, weaker in groups:
        n, t, p, kind = contrast(weaker)
        L.append(f"| {name} | {n} | {fmt(t)} | {p:.4f} ({kind}) |")
    L += ["", "## Secondary measures (planned: reported, not claimed)", "",
          "| Model | Games | Wins: with / without | Eagle lost: with / without |", "|---|---|---|---|"]
    for m in MODELS:
        keys = sorted(k for k in diff if k[0] == m)
        count = lambda side, what: sum(results[(side, *k)] == what for k in keys)  # noqa: E731
        L.append(f"| {m} | {len(keys)} | {count('with', 'won')} / {count('without', 'won')} | "
                 f"{count('with', 'eagle')} / {count('without', 'eagle')} |")
    L += ["", "## A3, the stronger two", ""]
    for m in STRONGER:
        b = next(r[6] for r in rows if r[0] == m)
        L.append(f"- {m}: without minus with {b[0]:+.2f} kills a game; the 95% range rules out a loss of more than "
                 f"{-b[1]:.2f} kills.")
    (HERE / "final-a.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
