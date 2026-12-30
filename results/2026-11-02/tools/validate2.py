"""Validate result sets: every game listed in each sweep manifest must exist, match the manifest's settings,
have a summary that agrees with its turn records, and replay exactly (verify_log). Writes validation.json
and prints a summary. Usage: validate.py RUNS_DIR LABEL..."""
import hashlib, json, math, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

sys.path.insert(0, "${BCB_WORK}/code13/python")


def check(args):
    runs, label, settings, commit, game = args
    from battle_city_bench.llm.replay import verify_log
    path = Path(runs) / game["log"]
    problems = []
    if not path.exists():
        return {"label": label, "log": game["log"], "problems": ["missing"]}
    data = path.read_bytes()
    recs = [json.loads(l) for l in data.decode().splitlines() if l.strip()]
    cfg = recs[0]
    turns = [r for r in recs if r["type"] == "turn"]
    summary = next((r for r in recs if r["type"] == "summary"), None)
    want = {"model": settings["model"], "stage": str(game["stage"]), "seed": game["seed"],
            "decision_ticks": settings["decision_ticks"], "max_seconds": settings["max_seconds"], "mode": settings["mode"]}
    for k, v in want.items():
        got = cfg.get(k)
        same = float(got) == float(v) if k in ("seed", "decision_ticks", "max_seconds") else str(got) == str(v)
        if not same:
            problems.append(f"config {k} {got!r} != {v!r}")
    options = cfg.get("options") or {}
    # OpenAI-compatible models carry the effort as params.reasoning_effort.
    effort = options.get("effort") or (options.get("params") or {}).get("reasoning_effort")
    if effort != settings["effort"]:
        problems.append(f"effort {effort!r} != {settings['effort']!r}")
    if summary is None:
        problems.append("no summary")
    else:
        cost = sum(t.get("cost_usd") or 0 for t in turns)
        invalid = sum(1 for t in turns if t["decision"].get("error"))
        deaths = sum(1 for t in turns if "YOU WERE DESTROYED" in (t.get("outcome") or ""))
        if summary.get("turns") != len(turns):
            problems.append(f"summary turns {summary.get('turns')} != {len(turns)} turn records")
        # Each answer's cost is logged rounded to 6 decimals (seats.cost_field); the total is not.
        if not math.isclose(summary.get("total_cost_usd") or 0, cost, abs_tol=5e-7 * len(turns) + 1e-6):
            problems.append(f"summary cost {summary.get('total_cost_usd')} != sum of turns {cost}")
        if summary.get("invalid_replies") != invalid:
            problems.append(f"summary invalid {summary.get('invalid_replies')} != {invalid}")
        if summary.get("deaths") != deaths:
            problems.append(f"summary deaths {summary.get('deaths')} != {deaths} outcomes saying destroyed")
    replay = verify_log(path)
    problems += [f"replay: {p}" for p in replay]
    return {"label": label, "log": game["log"], "stage": game["stage"], "seed": game["seed"],
            "result": summary and summary.get("result"), "turns": len(turns), "commit": commit,
            "sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data), "problems": problems}


def main():
    runs = Path(sys.argv[1])
    jobs = []
    sets = {}
    for label in sys.argv[2:]:
        m = json.loads((runs / "sweeps" / f"{label}.json").read_text())
        pairs = [(g["stage"], g["seed"]) for g in m["games"]]
        sets[label] = {"commit": m["commit"], "settings": m["settings"], "games": len(pairs),
                       "duplicates": len(pairs) - len(set(pairs))}
        jobs += [(str(runs), label, m["settings"], m["commit"], g) for g in m["games"]]
    with ProcessPoolExecutor(max_workers=16) as pool:
        results = list(pool.map(check, jobs))
    bad = [r for r in results if r["problems"]]
    (runs / "validation-20261102.json").write_text(json.dumps({"sets": sets, "games": results}, indent=1))
    for label, s in sets.items():
        mine = [r for r in results if r["label"] == label]
        print(f"{label}: {s['games']} games, commit {s['commit']}, {s['settings']['model']} {s['settings']['effort']}, "
              f"duplicates {s['duplicates']}, problems in {sum(1 for r in mine if r['problems'])}, "
              f"results {dict(sorted(__import__('collections').Counter(r['result'] for r in mine).items(), key=str))}")
    kinds = __import__("collections").Counter(p.split(" ")[0] + " " + p.split(" ")[1] for r in bad for p in r["problems"])
    print("problem kinds:", dict(kinds) or "none")
    for r in bad[:30]:
        print("  PROBLEM", r["log"], r["problems"][:3])
    print(f"ALL {len(results)} games checked; {len(bad)} with problems")


if __name__ == "__main__":
    main()
