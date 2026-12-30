"""(b) Each model against players with no model held to its own answer delays. Rule: ../reanalyses.md, part (b), written
before this ran. Free: reads saved per-game files only.

This re-computes, from the per-game files, the analysis in results/2026-11-06-search-players/comparison.md ("Each model
against a search held to that model's own delays", built by that folder's tools/compare.py) with the same helpers and
seeds, checks every number against comparison.md, and writes a plot-ready table for the S2 figure.

    nice -n 10 python3 -I results/2026-12-07-claims-table/tools/s2_own_delay.py      # repo root
"""
import collections
import csv
import importlib.util
import json
import statistics
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parents[1] / "outputs"
SP = ROOT / "results/2026-11-06-search-players"
_spec = importlib.util.spec_from_file_location("cmp", ROOT / "results/2026-11-04-hints-off/tools/compare.py")
cmp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(cmp)

MAPS = range(1, 36)
RK = [(m, 6) for m in MAPS]
DS = (0.25, 0.5, 1.0, 2.0, 4.0, 8.0, 16.0)
P = lambda p: "under 0.0001" if p < 0.0001 else f"{p:.4f}"  # noqa: E731  (comparison.md's format)
near = lambda x: min(DS, key=lambda d: abs(d - x))  # noqa: E731
# The settings and the seconds an answer exactly as tools/compare.py states them (from 2026-11-05-realtime-delay).
SETTINGS = [("Claude Opus 5.5", "medium", 7.5, "opus"), ("gpt-6.1-sol", "medium", 3.8, "sol"), ("gpt-6-luna", "medium", 15.5, "luna"),
            ("Claude Haiku 5.5", "medium", 3.4, "haiku"), ("Claude Sonnet 5.5", "medium", 1.7, "sonnet"),
            ("GLM 5 (open weights)", "none set", 1.6, "glm5"), ("TypeSafe Jev 1.14", "none", 0.2, "jev"),
            ("Claude Opus 5.5", "low", 2.3, "opus-low"), ("gpt-6.1-sol", "low", 3.1, "sol-low"), ("gpt-6-luna", "low", 3.5, "luna-low"),
            ("Claude Haiku 5.5", "low", 1.1, "haiku-low")]
SHORT = {"Claude Opus 5.5": "Opus", "gpt-6.1-sol": "Sol", "gpt-6-luna": "Luna", "Claude Haiku 5.5": "Haiku", "Claude Sonnet 5.5": "Sonnet",
         "GLM 5 (open weights)": "GLM", "TypeSafe Jev 1.14": "Jev"}
SEARCHES = [("rt-seq", "Search, no enemy plans, limited"), ("rt-seqfree", "Search, no enemy plans, free"),
            ("rt-rules-seq", "Search, rules text only, limited"), ("rt-rules-seqfree", "Search, rules text only, free")]


def per(name):
    out = {}
    for line in (SP / f"per-game/{name}.jsonl").read_text().splitlines():
        r = json.loads(line)
        out[(r["stage"], r["seed"])] = {"kills": r["kills"]}
    return out


def pair(a, b):
    d = collections.defaultdict(list)
    for k in RK:
        d[k[0]].append(a[k]["kills"] - b[k]["kills"])
    lo, hi = cmp.boot(d)
    return sum(map(sum, d.values())) / len(RK), lo, hi, cmp.sign_flip([sum(v) for v in d.values()])


def mean(g):
    return sum(g[k]["kills"] for k in RK) / len(RK)


def main():
    # The models' real-time games: the main settings from results/paper/per_game.csv, low effort from 2026-11-05-realtime-low.
    realtime = collections.defaultdict(dict)
    with open(ROOT / "results/paper/per_game.csv", newline="") as f:
        for r in csv.DictReader(f):
            if r["table"] == "realtime35" and r["variation"] == "6":
                realtime[r["player"]][(int(r["map"]), 6)] = {"kills": int(r["kills"])}
    low = collections.defaultdict(dict)
    for archive in sorted((ROOT / "results/2026-11-05-realtime-low/logs").glob("*.tar.xz")):
        with tarfile.open(archive) as t:
            for m in t.getmembers():
                if m.name.endswith(".jsonl"):
                    s = json.loads(t.extractfile(m).read().decode().splitlines()[-1])
                    if s.get("result") != "error":
                        low[next(k for k in ("opus", "sol", "haiku", "luna") if f"-{k}_" in m.name)][(int(s["stage"]), 6)] = {"kills": sum(s["kills"].values())}
    old = collections.defaultdict(dict)
    for line in (ROOT / "results/2026-11-05-realtime-delay/per-game/delay-curve.jsonl").read_text().splitlines():
        r = json.loads(line)
        old[(r["policy"], r["delay_s"])][(r["stage"], r["seed"])] = {"kills": r["kills"]}
    aim = {d: per(f"rt-aim-{round(d * 60)}") for d in DS}

    players = []
    for n, e, s, code in SETTINGS:
        g = realtime[n] if e != "low" else low[code.replace("-low", "")]
        assert sorted(g) == RK, (n, e)
        frames = [x for v in json.loads((SP / f"delays/{code}.json").read_text()).values() for x in v]
        players.append({"name": n, "effort": e, "seconds": s, "code": code, "games": g, "delay_s_from_file": statistics.mean(frames) / 60,
                        "answers_in_file": len(frames), "searches": {key: per(f"{key}-{code}") for key, _ in SEARCHES}})

    # Comparisons, each a family of 11 (as comparison.md): model minus each search; each search minus the tank at the
    # nearest fixed delay; model minus the tank at the nearest fixed delay.
    fam = {}
    for key, _ in SEARCHES:
        fam[("model-search", key)] = [pair(p["games"], p["searches"][key]) for p in players]
        fam[("search-tank", key)] = [pair(p["searches"][key], old[("turret", near(p["seconds"]))]) for p in players]
    fam[("model-tank", None)] = [pair(p["games"], old[("turret", near(p["seconds"]))]) for p in players]
    holm = {k: cmp.holm([x[3] for x in v]) for k, v in fam.items()}

    # Check against comparison.md: each recomputed cell must appear on that setting's line, in comparison.md's format.
    text = (SP / "comparison.md").read_text()
    lines = text.splitlines()
    checks = []

    def find(prefix, fragment, after):
        """True if a line after the header `after` starts with `prefix` and holds `fragment`."""
        start = next(i for i, ln in enumerate(lines) if ln.startswith(after))
        for ln in lines[start:]:
            if ln.startswith(prefix) and fragment in ln:
                return True
            if ln.startswith("## ") and ln != lines[start] and not ln.startswith(after):
                pass
        return False

    for i, p in enumerate(players):
        row = f"| {p['name']}, {p['effort']} |"
        for key, label in SEARCHES:
            x, q = fam[("model-search", key)][i], holm[("model-search", key)][i]
            frag = f"{x[0]:+.2f} ({x[1]:+.2f} to {x[2]:+.2f}), {P(q)}"
            checks.append((p["code"], f"model minus {label}", frag, find(row, frag, "## Each model against a search held")))
            x, q = fam[("search-tank", key)][i], holm[("search-tank", key)][i]
            frag = f"{x[0]:+.2f} ({x[1]:+.2f} to {x[2]:+.2f}), {P(q)}"
            row2 = f"| {p['name']}, {p['effort']} |"
            checks.append((p["code"], f"{label} minus tank", frag, find(row2, frag, "## Each model against a search held")))
        x, q = fam[("model-tank", None)][i], holm[("model-tank", None)][i]
        frag = f"{x[0]:+.2f} ({x[1]:+.2f} to {x[2]:+.2f}) | {P(q)}"
        checks.append((p["code"], "model minus tank", frag, find(row, frag, "Each model against the never-moving tank at the delay nearest")))
        frag = f"| {mean(p['games']):.2f} |"
        checks.append((p["code"], "model's kills", frag, find(row, frag, "## Each model against a search held")))

    # Outputs: the per-setting table (plot-ready) and a short report.
    fields = ["agent", "effort", "seconds_an_answer_stated", "seconds_an_answer_from_delay_file", "answers_in_delay_file", "nearest_fixed_delay_s",
              "model_kills", "tank_kills_nearest", "aim_script_kills_nearest", "careful_script_kills_nearest"]
    fields += [f"{key}_kills" for key, _ in SEARCHES]
    fields += [f"model_minus_{key}" for key, _ in SEARCHES] + [f"model_minus_{key}_holm" for key, _ in SEARCHES]
    fields += [f"{key}_minus_tank" for key, _ in SEARCHES] + [f"{key}_minus_tank_holm" for key, _ in SEARCHES]
    fields += ["model_minus_tank", "model_minus_tank_lo", "model_minus_tank_hi", "model_minus_tank_holm"]
    rows = []
    for i, p in enumerate(players):
        d = near(p["seconds"])
        r = {"agent": SHORT[p["name"]], "effort": p["effort"], "seconds_an_answer_stated": p["seconds"],
             "seconds_an_answer_from_delay_file": round(p["delay_s_from_file"], 2), "answers_in_delay_file": p["answers_in_file"],
             "nearest_fixed_delay_s": d, "model_kills": round(mean(p["games"]), 2), "tank_kills_nearest": round(mean(old[("turret", d)]), 2),
             "aim_script_kills_nearest": round(mean(aim[d]), 2), "careful_script_kills_nearest": round(mean(old[("hint-safe", d)]), 2)}
        for key, _ in SEARCHES:
            r[f"{key}_kills"] = round(mean(p["searches"][key]), 2)
            r[f"model_minus_{key}"] = round(fam[("model-search", key)][i][0], 2)
            r[f"model_minus_{key}_holm"] = float(f"{holm[('model-search', key)][i]:.3g}")
            r[f"{key}_minus_tank"] = round(fam[("search-tank", key)][i][0], 2)
            r[f"{key}_minus_tank_holm"] = float(f"{holm[('search-tank', key)][i]:.3g}")
        x = fam[("model-tank", None)][i]
        r.update({"model_minus_tank": round(x[0], 2), "model_minus_tank_lo": round(x[1], 2), "model_minus_tank_hi": round(x[2], 2),
                  "model_minus_tank_holm": float(f"{holm[('model-tank', None)][i]:.3g}")})
        rows.append(r)
    with open(OUT / "s2_own_delay.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)

    main7 = range(7)
    L = ["# (b) Each model against players with no model held to its own answer delays (generated by tools/s2_own_delay.py)", "",
         "Re-computed from the per-game files of results/2026-11-06-search-players (35 games: every map, variation 6), with the helpers and seeds "
         "of its tools/compare.py. Paired by map; 95% interval resampling maps (10,000 draws, seed 0); exact sign-flip; Holm over each column's 11 settings.", "",
         f"Check against comparison.md: {sum(c[3] for c in checks)} of {len(checks)} recomputed cells found there, digit for digit."]
    bad = [c for c in checks if not c[3]]
    if bad:
        L.append("Not found: " + "; ".join(f"{c[0]} {c[1]} {c[2]}" for c in bad))
    L += ["", "Seconds an answer: as stated in comparison.md, and the mean of the delays the searches replayed (frames / 60):",
          "", "| Setting | Stated | From the delay file | Answers in the file |", "|---|---|---|---|"]
    for p in players:
        L.append(f"| {SHORT[p['name']]}, {p['effort']} | {p['seconds']} | {p['delay_s_from_file']:.2f} | {p['answers_in_file']} |")
    L += ["", "## The seven agents at their main setting", "",
          "| Agent | s an answer | Model | Tank (nearest fixed delay) | No plans, limited | No plans, free | Rules text, limited | Rules text, free | Aim script (nearest) | Careful script (nearest) |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows[:7]:
        L.append(f"| {r['agent']} | {r['seconds_an_answer_stated']} | {r['model_kills']:.2f} | {r['tank_kills_nearest']:.2f} ({r['nearest_fixed_delay_s']:g} s) | "
                 f"{r['rt-seq_kills']:.2f} | {r['rt-seqfree_kills']:.2f} | {r['rt-rules-seq_kills']:.2f} | {r['rt-rules-seqfree_kills']:.2f} | "
                 f"{r['aim_script_kills_nearest']:.2f} | {r['careful_script_kills_nearest']:.2f} |")
    L += ["", "## Verdicts (rule in ../reanalyses.md, part b)", ""]
    mt = fam[("model-tank", None)]
    below = [i for i in main7 if mt[i][0] < 0 and holm[("model-tank", None)][i] < 0.05]
    L.append(f"- Model below the never-moving tank at the nearest fixed delay, Holm below 0.05: {len(below)} of 7 main settings "
             f"({', '.join(f'{SHORT[players[i]['name']]} {mt[i][0]:+.2f}' for i in main7)}); "
             f"{sum(1 for i in range(11) if mt[i][0] < 0 and holm[('model-tank', None)][i] < 0.05)} of 11 settings.")
    for key, label in SEARCHES:
        st, hq = fam[("search-tank", key)], holm[("search-tank", key)]
        c7 = [i for i in main7 if st[i][0] < 0 and hq[i] < 0.05]
        c11 = [i for i in range(11) if st[i][0] < 0 and hq[i] < 0.05]
        L.append(f"- {label} on the models' delays, below the tank with Holm below 0.05: {len(c7)} of 7 main settings, {len(c11)} of 11 "
                 f"(main settings: {', '.join(f'{SHORT[players[i]['name']]} {st[i][0]:+.2f} (Holm {P(hq[i])})' for i in main7)}). "
                 f"Fits: {'yes' if len(c7) == 7 else 'no'}.")
    for key, label in SEARCHES:
        ms, hq = fam[("model-search", key)], holm[("model-search", key)]
        L.append(f"- Model minus {label.lower()} on its delays, main settings: "
                 + ", ".join(f"{SHORT[players[i]['name']]} {ms[i][0]:+.2f} ({ms[i][1]:+.2f} to {ms[i][2]:+.2f}, Holm {P(hq[i])})" for i in main7)
                 + f". Clearly below: {sum(1 for i in main7 if ms[i][0] < 0 and hq[i] < 0.05)} of 7; clearly above: {sum(1 for i in main7 if ms[i][0] > 0 and hq[i] < 0.05)} of 7.")
    (OUT / "s2_own_delay.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
