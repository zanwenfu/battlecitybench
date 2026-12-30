"""The hint study: each model's games with prompt 1.2-nohints against its own v1.2 games on the same map and variation
(results/paper/per_game.csv, table common105). Paired by game; intervals and tests with the map as the unit (a map's
variations are not independent): mean difference per game, 95% bootstrap CI over maps (10,000 resamples, seed 0), an
exact sign-flip test on the per-map sums, and Holm over the 8 tests of the full comparison.

Usage, from the repo root: python results/2026-11-04-hints-off/tools/compare.py PER_GAME.jsonl [OUT.md]
  PER_GAME.jsonl: one line per no-hints game (model, stage, seed, result, kills, lives_lost), from logs/ (per-game/).
  Holm is over the tests of the models in the file: Haiku and gpt-6-luna here, Opus and gpt-6.1-sol in
  results/2026-11-05-hints-off-frontier.
"""
import collections
import csv
import itertools
import json
import random
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
NAMES = {"haiku": "Claude Haiku 5.5", "luna": "gpt-6-luna", "opus": "Claude Opus 5.5", "sol": "gpt-6.1-sol"}


def v12_games() -> dict[tuple[str, int, int], dict]:
    out = {}
    for r in csv.DictReader((ROOT / "results/paper/per_game.csv").open()):
        if r["table"] != "common105" or r["player"] not in NAMES.values() or int(r["variation"]) not in (6, 7, 8):
            continue
        out[(r["player"], int(r["map"]), int(r["variation"]))] = {
            "won": r["result"] == "won", "eagle": r["result"] == "eagle", "kills": int(r["kills"]),
            "lives": int(r["lives_lost"]), "seconds": float(r["game_seconds"])}
    return out


def sign_flip(values: list[float]) -> float:
    """Exact two-sided sign-flip p-value for the sum of per-map sums, by convolving the maps (as the statistics tools do:
    results/2026-11-04-statistics/tools/stats.py); the per-map sums here are whole numbers."""
    d = [abs(round(v)) for v in values if round(v) != 0]
    dist = {0: 1}
    for x in d:
        nxt = collections.defaultdict(int)
        for s, c in dist.items():
            nxt[s + x] += c
            nxt[s - x] += c
        dist = nxt
    obs = abs(round(sum(values)))
    return sum(c for s, c in dist.items() if abs(s) >= obs) / 2 ** len(d)


def holm(ps: list[float]) -> list[float]:
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    out, worst = [0.0] * len(ps), 0.0
    for rank, i in enumerate(order):
        worst = max(worst, min(1.0, ps[i] * (len(ps) - rank)))
        out[i] = worst
    return out


def boot(by_map: dict[int, list[float]], n: int = 10_000) -> tuple[float, float]:
    rng, maps = random.Random(0), sorted(by_map)
    means = []
    for _ in range(n):
        pick = [rng.choice(maps) for _ in maps]
        vals = [v for m in pick for v in by_map[m]]
        means.append(sum(vals) / len(vals))
    means.sort()
    return means[int(0.025 * n)], means[int(0.975 * n) - 1]


CORE = {1, 10, 12, 13, 15, 17, 20, 25, 28, 29, 30, 34}  # batch 2's maps; the other 23 were played after reading them


def val(g: dict, key: str) -> float:
    return {"won": float(g["result"] == "won"), "eagle": float(g["result"] == "eagle"), "kills": float(g["kills"]),
            "lives": float(g["lives_lost"])}[key]


def table(pairs: list[tuple[dict, dict]], lines: list[str], ps: list[float]) -> None:
    """One model's measures on these paired games; appends each sign-flip p to ps, with a placeholder for Holm."""
    lines += ["| Measure | v1.2 (hints) | 1.2-nohints | Difference a game (95% CI) | Maps worse / better / same | Sign-flip p | Holm |",
              "|---|---|---|---|---|---|---|"]
    for key, label in (("kills", "Kills"), ("won", "Wins"), ("eagle", "Eagle lost"), ("lives", "Lives lost")):
        by_map = collections.defaultdict(list)
        for r, b in pairs:
            by_map[r["stage"]].append(val(r, key) - float(b[key]))
        sums = [sum(v) for v in by_map.values()]
        lo, hi = boot(by_map)
        d = sum(sums) / len(pairs)
        more_is_better = key in ("won", "kills")
        worse = sum((s < 0) if more_is_better else (s > 0) for s in sums)
        better = sum((s > 0) if more_is_better else (s < 0) for s in sums)
        fmt = (lambda x: f"{x:.0f}") if key in ("won", "eagle") else (lambda x: f"{x / len(pairs):.2f} a game")
        p = sign_flip(sums)
        ps.append(p)
        lines.append(f"| {label} | {fmt(sum(float(b[key]) for _, b in pairs))} | {fmt(sum(val(r, key) for r, _ in pairs))} | "
                     f"{d:+.2f} ({lo:+.2f} to {hi:+.2f}) | {worse} / {better} / {len(sums) - worse - better} | "
                     f"{f'{p:.3f}' if p >= 0.001 else '<0.001'} | @HOLM{len(ps) - 1}@ |")
    lines.append("")


def against_turret(rows: list[dict]) -> str:
    """The no-hints games against the baselines with no model on the same games (results/2026-11-04-baselines)."""
    out = ["## Without hints, against the scripts with no model (the same games)", "",
           "| Player | Script | Player's kills a game | Script's | Difference (95% CI) | Sign-flip p | Player's wins | Script's |",
           "|---|---|---|---|---|---|---|---|"]
    scripts = {"turret": "Turret (never moves)", "hint-safe": "Careful hint follower"}
    for model, name in NAMES.items():
        mine = {(r["stage"], r["seed"]): r for r in rows if r["model"] == model}
        for key, label in scripts.items():
            path = ROOT / f"results/2026-11-04-baselines/per-game/{key}.jsonl"
            base = {(r["stage"], r["seed"]): r for r in map(json.loads, path.read_text().splitlines())}
            common = sorted(mine.keys() & base.keys())
            if not common:
                continue
            by_map = collections.defaultdict(list)
            for k in common:
                by_map[k[0]].append(float(mine[k]["kills"]) - float(base[k]["kills"]))
            lo, hi = boot(by_map)
            n = len(common)
            p = sign_flip([sum(v) for v in by_map.values()])
            out.append(f"| {name} | {label} | {sum(mine[k]['kills'] for k in common) / n:.2f} | "
                       f"{sum(base[k]['kills'] for k in common) / n:.2f} | "
                       f"{sum(sum(v) for v in by_map.values()) / n:+.2f} ({lo:+.2f} to {hi:+.2f}) | "
                       f"{f'{p:.3f}' if p >= 0.001 else '<0.001'} | {sum(mine[k]['result'] == 'won' for k in common)} | "
                       f"{sum(base[k]['result'] == 'won' for k in common)} |")
    return "\n".join(out) + "\n"


def main() -> None:
    rows = [json.loads(line) for line in Path(sys.argv[1]).read_text().splitlines() if line.strip()]
    base = v12_games()
    models = [m for m in NAMES if any(r["model"] == m for r in rows)]
    lines = ["# The hint study: prompt 1.2-nohints against v1.2, the same games", "",
             "Paired by map and variation; differences are no-hints minus v1.2; 95% CI by resampling maps; exact sign-flip "
             f"test on per-map sums; Holm over the {4 * len(models)} tests of the {len({r['stage'] for r in rows})} maps.", ""]
    ps: list[float] = []
    subsets: list[tuple[str, str, list]] = []
    for model in models:
        name = NAMES[model]
        mine = [r for r in rows if r["model"] == model]
        pairs = [(r, base[(name, r["stage"], r["seed"])]) for r in mine if (name, r["stage"], r["seed"]) in base]
        lines += [f"## {name}: {len(pairs)} games on {len({r['stage'] for r, _ in pairs})} maps", ""]
        table(pairs, lines, ps)
        subsets.append((name, "the 12 core maps (read first)", [x for x in pairs if x[0]["stage"] in CORE]))
        subsets.append((name, "the other 23 maps (played after)", [x for x in pairs if x[0]["stage"] not in CORE]))
    text = "\n".join(lines)
    for i, q in enumerate(holm(ps)):
        text = text.replace(f"@HOLM{i}@", f"{q:.3f}" if q >= 0.001 else "<0.001")
    extra = ["## The two map sets separately (a check that the first look was not a fluke)", ""]
    if all(r["stage"] in CORE for r in rows):
        subsets, extra = [], []  # only the core maps were played: the split would repeat the table above
    for name, label, pairs in subsets:
        if not pairs:
            continue
        extra += [f"### {name}: {label}, {len(pairs)} games", ""]
        scratch: list[float] = []
        table(pairs, extra, scratch)
    tail = "\n".join(extra)
    for i in range(4):
        tail = tail.replace(f"@HOLM{i}@", "-")
    text = text + "\n" + tail + "\n" + against_turret(rows)
    if len(sys.argv) > 2:
        Path(sys.argv[2]).write_text(text + "\n")
    print(text)


if __name__ == "__main__":
    main()
