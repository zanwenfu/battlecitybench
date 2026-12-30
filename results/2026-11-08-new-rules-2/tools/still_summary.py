"""Question 2's second rule, standing still costs a life (prompt 1.2-still): each model's games under the rule against its
normal game on the same map and variation (Table 1), paired by map (no model, no key).

    python results/2026-11-08-new-rules-2/tools/still_summary.py LOGS.tar.xz    # writes still.md and still-games.csv
    python results/2026-11-08-new-rules-2/tools/still_summary.py LOGS2.tar.xz 1.2-still2 LOGS.tar.xz
        # the count-only turn line (prompt 1.2-still2): writes still2.md and still2-games.csv, and adds a table of
        # 1.2-still2 against 1.2-still on the same maps (LOGS.tar.xz holds the 1.2-still games)

Measures: the share of answers that leave the tank where it is (the outcome line starts "stayed" or "now facing": no
drive), the model's own choice the rule makes costly; the longest run of such answers in a game (6 in a row cost a life
under the rule); lives lost to the rule (the summary's still_deaths); kills a game; lives lost a game. 95% ranges resample
maps, 10,000 draws, seed 1; "clear" when the range leaves out zero.
"""
import csv
import json
import random
import sys
import tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "results/2026-11-08-limited-bullets/tools"))
from read_paid import TABLE1, records  # noqa: E402

NAMES = {"claude-opus-5-5": "Opus", "global.openai.gpt-6.1-sol": "Sol", "claude-sonnet-5-5": "Sonnet", "claude-haiku-5-5": "Haiku",
         "global.openai.gpt-6-luna": "Luna", "zai.glm-5": "GLM", "jev-1.14.0": "Jev"}
DRAWS = 10_000


def stays(outcome):
    """The model chose not to drive: it stopped, or only turned. ("blocked, did not move" is an attempt to drive, and
    "nothing" a turn with no tank on the field; neither counts, though the rule counts a blocked tank as standing still.)"""
    o = (outcome or "").strip()
    return o.startswith("stayed") or o.startswith("now facing")


def counts(rows):
    turns = [r for r in rows if r.get("type") == "turn"]
    s = rows[-1]
    run = best = 0
    for r in turns:
        run = run + 1 if stays(r.get("outcome")) else 0
        best = max(best, run)
    return {"result": s["result"], "kills": sum(s["kills"].values()), "lives_lost": s["deaths"], "answers": len(turns),
            "stays": sum(stays(r.get("outcome")) for r in turns), "asked_stop": sum(r["action"].get("move") == "stop" for r in turns),
            "longest_stay": best, "still_deaths": s.get("still_deaths") or 0, "seconds": s["game_seconds"], "cost": s.get("total_cost_usd") or 0}


VERSION = sys.argv[2] if len(sys.argv) > 2 else "1.2-still"
assert VERSION in ("1.2-still", "1.2-still2"), VERSION
STEM = "still" if VERSION == "1.2-still" else "still2"


def read_rule(path, version):
    games = {}
    with tarfile.open(path) as tar:
        for m in tar:
            if m.isfile() and m.name.endswith(".jsonl") and "/paid/" in "/" + m.name:
                rows = records(tar.extractfile(m).read().decode())
                c = rows[0]
                if c.get("prompt_version") == version:
                    assert (c["model"], int(c["stage"])) not in games, m.name
                    games[(c["model"], int(c["stage"]))] = (counts(rows), int(c["seed"]))
    return games


rule = read_rule(sys.argv[1], VERSION)
assert rule, f"no {VERSION} games in {sys.argv[1]}"
first = read_rule(sys.argv[3], "1.2-still") if VERSION == "1.2-still2" else {}
wanted = {}
for model in {m for m, _ in rule}:
    manifest = json.loads(next((ROOT / "results").glob(f"*/sweeps/{TABLE1[model]}.json")).read_text())
    for g in manifest["games"]:
        key = (model, int(g["stage"]))
        if key in rule and int(g["seed"]) == rule[key][1]:
            wanted[g["log"]] = key
normal = {}
for archive in sorted((ROOT / "results").glob("*/logs/*.tar.xz")):
    with tarfile.open(archive) as tar:
        for member in tar:
            if member.name in wanted and wanted[member.name] not in normal:
                normal[wanted[member.name]] = counts(records(tar.extractfile(member).read().decode()))
missing = sorted(set(rule) - set(normal))
assert not missing, f"no normal game for {missing}"


def boot(maps, stat):
    rng = random.Random(1)
    draws = sorted(stat([rng.choice(maps) for _ in maps]) for _ in range(DRAWS))
    return stat(maps), draws[int(0.025 * DRAWS)], draws[int(0.975 * DRAWS) - 1]


def fmt(t, scale=1, unit=""):
    v, lo, hi = (x * scale for x in t)
    return f"{v:+.2f}{unit} ({lo:+.2f} to {hi:+.2f}){' clear' if lo > 0 or hi < 0 else ''}"


share = lambda gs, k: sum(g[k] for g in gs) / max(1, sum(g["answers"] for g in gs))  # noqa: E731
TITLE = {"1.2-still": "# Standing still costs a life: each model against its own normal game",
         "1.2-still2": "# Standing still costs a life, count-only turn line: each model against its own normal game"}[VERSION]
L = [TITLE, "",
     f"Built by `tools/still_summary.py` (prompt {VERSION}, 12 core maps x variation 6; the normal game is the same model's "
     "Table 1 game on the same map and variation). An answer that stays: its outcome line starts \"stayed\" or \"now facing\" "
     "(no drive). Rule minus normal, paired by map; 95% ranges resample maps.", "",
     "| Model | Answers that stay: rule / normal | Difference (95% by map) | Longest run staying, mean a game: rule / normal "
     "| Lives lost to the rule a game | Kills a game: rule / normal | Difference (95% by map) | Lives lost a game: rule / normal | Cost |",
     "|---|---|---|---|---|---|---|---|---|"]
out = []
for model in NAMES:
    maps = sorted(s for m, s in rule if m == model)
    if not maps:
        continue
    lim = {s: rule[(model, s)][0] for s in maps}
    nor = {s: normal[(model, s)] for s in maps}
    ds = boot(maps, lambda ms: share([lim[s] for s in ms], "stays") - share([nor[s] for s in ms], "stays"))
    dk = boot(maps, lambda ms: sum(lim[s]["kills"] - nor[s]["kills"] for s in ms) / len(ms))
    n = len(maps)
    L.append(f"| {NAMES[model]} | {share(lim.values(), 'stays'):.0%} / {share(nor.values(), 'stays'):.0%} | {fmt(ds, 100, ' points')} | "
             f"{sum(g['longest_stay'] for g in lim.values()) / n:.1f} / {sum(g['longest_stay'] for g in nor.values()) / n:.1f} | "
             f"{sum(g['still_deaths'] for g in lim.values()) / n:.2f} | {sum(g['kills'] for g in lim.values()) / n:.2f} / "
             f"{sum(g['kills'] for g in nor.values()) / n:.2f} | {fmt(dk)} | {sum(g['lives_lost'] for g in lim.values()) / n:.2f} / "
             f"{sum(g['lives_lost'] for g in nor.values()) / n:.2f} | ${sum(g['cost'] for g in lim.values()):.2f} |")
    out += [{"model": NAMES[model], "map": s, **{f"rule_{k}": v for k, v in lim[s].items()}, **{f"normal_{k}": v for k, v in nor[s].items()}}
            for s in maps]
if first:
    L += ["", "## Against the first version (1.2-still: the turn line also said \"If your tank doesn't move, it is destroyed in ...\")", "",
          "1.2-still2 minus 1.2-still on the same map and variation, paired by map; 95% ranges resample maps.", "",
          "| Model | Answers that stay: count only / with the warning | Difference (95% by map) | Lives lost to the rule a game: "
          "count only / with the warning | Kills a game: count only / with the warning | Difference (95% by map) |",
          "|---|---|---|---|---|---|"]
    for model in NAMES:
        maps = sorted(s for m, s in rule if m == model)
        if not maps:
            continue
        missing = [s for s in maps if (model, s) not in first or first[(model, s)][1] != rule[(model, s)][1]]
        assert not missing, f"no 1.2-still game for {model} on {missing}"
        two = {s: rule[(model, s)][0] for s in maps}
        one = {s: first[(model, s)][0] for s in maps}
        ds = boot(maps, lambda ms: share([two[s] for s in ms], "stays") - share([one[s] for s in ms], "stays"))
        dk = boot(maps, lambda ms: sum(two[s]["kills"] - one[s]["kills"] for s in ms) / len(ms))
        n = len(maps)
        L.append(f"| {NAMES[model]} | {share(two.values(), 'stays'):.0%} / {share(one.values(), 'stays'):.0%} | {fmt(ds, 100, ' points')} | "
                 f"{sum(g['still_deaths'] for g in two.values()) / n:.2f} / {sum(g['still_deaths'] for g in one.values()) / n:.2f} | "
                 f"{sum(g['kills'] for g in two.values()) / n:.2f} / {sum(g['kills'] for g in one.values()) / n:.2f} | {fmt(dk)} |")
(HERE / f"{STEM}.md").write_text("\n".join(L) + "\n")
with open(HERE / f"{STEM}-games.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0]))
    w.writeheader()
    w.writerows(out)
print("\n".join(L))
