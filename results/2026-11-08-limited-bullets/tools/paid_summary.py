"""The paid games of the limited-bullets rule, version 2 (prompt 1.2-ammo2), each against the same model's normal game on
the same map and variation (Table 1's logs), paired by map (no model, no key).

    python results/2026-11-08-limited-bullets/tools/paid_summary.py    # writes paid.md and paid-games.csv

Games: logs-paid-once/ (variation 6). Bullets: under the rule, the engine's count (30 minus bullets left); in the normal
game, the outcome lines (a little low, so its kills a bullet is if anything a little high). Kills a bullet pools a model's
games (all kills over all bullets); ranges resample maps, 10,000 draws, seed 1; "clear" when the 95% range leaves out zero.
"""
from __future__ import annotations

import csv
import json
import random
import sys
import tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE / "tools"))
from read_paid import FIRED, ROOT, TABLE1, records  # noqa: E402

NAMES = {"claude-opus-5-5": "Opus", "global.openai.gpt-6.1-sol": "Sol", "claude-sonnet-5-5": "Sonnet", "claude-haiku-5-5": "Haiku",
         "global.openai.gpt-6-luna": "Luna", "zai.glm-5": "GLM", "jev-1.14.0": "Jev"}
DRAWS = 10_000


def counts(rows, limited):
    turns = [r for r in rows if r.get("type") == "turn"]
    s = rows[-1]
    fired = [sum(int(m.group(1) or 1) for part in (r.get("outcome") or "").split("; ")
                 for m in [FIRED.match(part.strip().rstrip("."))] if m) for r in turns]
    shots = s["ammo"] - s["bullets_left"] if limited else sum(fired)
    # Answers that fired at least once: under one bullet an answer this is the bullet count; in the normal game a held key
    # can fire 2-3 bullets in one answer, so kills a bullet there is lowered by the format, and kills per firing answer
    # (which credits all of an answer's shots to it) is the fair comparison.
    return {"result": s["result"], "kills": sum(s["kills"].values()), "lives_lost": s["deaths"], "answers": len(turns),
            "asked_fire": sum(bool(r["action"].get("fire")) for r in turns), "bullets": shots,
            "firing_answers": shots if limited else sum(f > 0 for f in fired),
            "seconds": s["game_seconds"], "cost": s.get("total_cost_usd") or 0}


def pooled(games, field="kills", per="bullets"):
    return sum(g[field] for g in games) / max(1, sum(g[per] for g in games))


def boot(maps, stat):
    """stat(maps) for the real maps, and its 95% range resampling maps."""
    rng = random.Random(1)
    draws = sorted(stat([rng.choice(maps) for _ in maps]) for _ in range(DRAWS))
    return stat(maps), draws[int(0.025 * DRAWS)], draws[int(0.975 * DRAWS) - 1]


def fmt(v, lo, hi):
    return f"{v:+.2f} ({lo:+.2f} to {hi:+.2f}){' clear' if lo > 0 or hi < 0 else ''}"


def main():
    # The limited games, by model and map
    limited = {}
    for path in sorted((HERE / "logs-paid-once").glob("*.jsonl")):
        rows = records(path.read_text())
        c = rows[0]
        limited[(c["model"], int(c["stage"]))] = (counts(rows, True), int(c["seed"]))

    # Their normal games, one pass over each archive
    wanted = {}
    for model in {m for m, _ in limited}:
        manifest = json.loads(next((ROOT / "results").glob(f"*/sweeps/{TABLE1[model]}.json")).read_text())
        for g in manifest["games"]:
            key = (model, int(g["stage"]))
            if key in limited and int(g["seed"]) == limited[key][1]:
                wanted[g["log"]] = key
    normal = {}
    for archive in sorted((ROOT / "results").glob("*/logs/*.tar.xz")):
        with tarfile.open(archive) as tar:
            for member in tar:
                if member.name in wanted and wanted[member.name] not in normal:
                    normal[wanted[member.name]] = counts(records(tar.extractfile(member).read().decode()), False)
    missing = sorted(set(limited) - set(normal))
    assert not missing, f"no normal game for {missing}"

    L = ["# Paid games, version 2: each model against its own normal game", "",
         "Built by `tools/paid_summary.py` from `logs-paid-once/` (prompt 1.2-ammo2: 30 bullets, one an answer; turn mode, 0.5 s "
         "a turn, 180 s, variation 6) and the same model's Table 1 game on the same map and variation. Rates pool each model's "
         "games; differences are the rule minus the normal game; ranges resample maps (10,000 draws, seed 1).", "",
         "**Read kills per firing answer, not kills a bullet.** Version 2 changes two things against the normal game: the stock "
         "of 30, and one bullet an answer. In the normal game a held fire key fires 2-3 bullets in about a third of firing "
         "answers, so kills a bullet there is lowered by the format, and the cap alone raises it. Kills per firing answer credits "
         "all of an answer's shots to that answer, so the cap can't raise it (if anything it favours the normal game). The share "
         "of answers asking to fire is the model's own choice.", "",
         "| Model | Maps | Answers asking to fire: rule / normal | Difference (95% by map) | Kills per firing answer: rule / normal "
         "| Difference (95% by map) | Rose on | Kills a bullet: rule / normal (format-affected) | Kills a game: rule / normal "
         "| Difference (95% by map) | Lives lost a game: rule / normal | Cost |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    rows_csv = []
    for model in sorted({m for m, _ in limited}, key=lambda m: list(NAMES).index(m)):
        maps = sorted(s for m, s in limited if m == model)
        lim = {s: limited[(model, s)][0] for s in maps}
        nor = {s: normal[(model, s)] for s in maps}
        fire = lambda gs: pooled(gs, "asked_fire", "answers")  # noqa: E731
        kpf = lambda gs: pooled(gs, "kills", "firing_answers")  # noqa: E731
        fdiff = boot(maps, lambda ms: fire([lim[s] for s in ms]) - fire([nor[s] for s in ms]))
        kdiff = boot(maps, lambda ms: kpf([lim[s] for s in ms]) - kpf([nor[s] for s in ms]))
        kpg = boot(maps, lambda ms: sum(lim[s]["kills"] - nor[s]["kills"] for s in ms) / len(ms))
        rose = sum(kpf([lim[s]]) > kpf([nor[s]]) for s in maps)
        pct = lambda t: f"{t[0] * 100:+.1f} points ({t[1] * 100:+.1f} to {t[2] * 100:+.1f}){' clear' if t[1] > 0 or t[2] < 0 else ''}"  # noqa: E731
        L.append(f"| {NAMES[model]} | {len(maps)} | {fire(lim.values()):.0%} / {fire(nor.values()):.0%} | {pct(fdiff)} | "
                 f"{kpf(lim.values()):.2f} / {kpf(nor.values()):.2f} | {fmt(*kdiff)} | {rose} of {len(maps)} | "
                 f"{pooled(lim.values()):.2f} / {pooled(nor.values()):.2f} | {sum(g['kills'] for g in lim.values()) / len(maps):.2f} / "
                 f"{sum(g['kills'] for g in nor.values()) / len(maps):.2f} | {fmt(*kpg)} | "
                 f"{sum(g['lives_lost'] for g in lim.values()) / len(maps):.2f} / {sum(g['lives_lost'] for g in nor.values()) / len(maps):.2f} | "
                 f"${sum(g['cost'] for g in lim.values()):.2f} |")
        for s in maps:
            rows_csv.append({"model": NAMES[model], "map": s, **{f"rule_{k}": v for k, v in lim[s].items()},
                             **{f"normal_{k}": v for k, v in nor[s].items()}})
    L += ["", "## Each game", "", "| Model | Map | Rule: ending, kills, bullets = firing answers, kills per firing answer, fire asked "
          "| Normal: ending, kills, bullets, firing answers, kills per firing answer, fire asked |", "|---|---|---|---|"]
    for r in rows_csv:
        def cell(p):
            return (f"{r[p + 'result']}, {r[p + 'kills']}, {r[p + 'bullets']}{'' if p == 'rule_' else ', ' + str(r[p + 'firing_answers'])}, "
                    f"{r[p + 'kills'] / max(1, r[p + 'firing_answers']):.2f}, {r[p + 'asked_fire'] / max(1, r[p + 'answers']):.0%}")
        L.append(f"| {r['model']} | {r['map']} | {cell('rule_')} | {cell('normal_')} |")
    (HERE / "paid.md").write_text("\n".join(L) + "\n")
    with open(HERE / "paid-games.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows_csv[0]))
        w.writeheader()
        w.writerows(rows_csv)
    print("\n".join(L))



if __name__ == "__main__":
    main()
