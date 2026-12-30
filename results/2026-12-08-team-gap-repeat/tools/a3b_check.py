"""A3b, plan section 7: are the counted games complete and checked? Free, no model. Wins are not read here.

Usage: a3b_check.py CODE_PYTHON_DIR COUNTED_DIR "ARMS" MAPS VARIATIONS WORKERS     (MAPS like 1-35, VARIATIONS like 18,19)
For each arm: rows_<ARM>.jsonl holds exactly one row for every map and variation, and nothing else; every game ended
(won, eagle, dead or timeout); its log runs_<ARM>/<log> exists and its config names the same map and variation with
November's team settings (two agents, turn mode, 30 frames an answer, 180 s, hints on). Search rows must be as the search
predicted with 0 replay problems (team_plans_to_logs.py's own check); every heeding log is replayed here by verify_log
and must have 0 problems. Exit 0 only if everything holds; the last line is the verdict.
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ENDED = {"won", "eagle", "dead", "timeout"}


def nums(t):
    out = []
    for p in t.split(","):
        a, _, b = p.partition("-")
        out += list(range(int(a), int(b) + 1)) if b else [int(a)]
    return out


def replay(job):
    code, log = job
    if code not in sys.path:
        sys.path.insert(0, code)
    from battle_city_bench.llm.replay import verify_log
    try:
        return log, len(verify_log(log))
    except Exception as e:  # a log that cannot be replayed counts as a problem
        return log, f"error {e!r}"


if __name__ == "__main__":
    code, co, arms, maps, variations, workers = sys.argv[1], Path(sys.argv[2]), sys.argv[3].split(), sys.argv[4], sys.argv[5], int(sys.argv[6])
    want = {(m, v) for m in nums(maps) for v in nums(variations)}
    bad, total, heed_logs = [], 0, []
    for arm in arms:
        p = co / f"rows_{arm}.jsonl"
        if not p.exists():
            bad.append(f"{arm}: no rows file"); continue
        rows = [json.loads(l) for l in open(p, encoding="utf-8") if l.strip()]
        keys = [(int(r["stage"]), int(r["seed"])) for r in rows]
        got = set(keys)
        if len(keys) != len(got):
            bad.append(f"{arm}: {len(keys) - len(got)} doubled games")
        if got - want:
            bad.append(f"{arm}: games outside the plan {sorted(got - want)[:5]}")
        if want - got:
            bad.append(f"{arm}: {len(want - got)} games missing, e.g. {sorted(want - got)[:5]}")
        for r in rows:
            tag = f"{arm} map {r['stage']} variation {r['seed']}"
            if r.get("result") not in ENDED:
                bad.append(f"{tag}: not ended ({r.get('result')})")
            if arm != "HEED" and (r.get("as_predicted") is not True or r.get("problems") != 0 or "error" in r):
                bad.append(f"{tag}: harness check failed (as predicted {r.get('as_predicted')}, problems {r.get('problems')})")
            log = co / f"runs_{arm}" / r["log"]
            if not log.exists():
                bad.append(f"{tag}: log missing"); continue
            with open(log, encoding="utf-8") as f:
                cfg = json.loads(f.readline())
            ok = (cfg.get("type") == "config" and str(cfg.get("stage")) == str(r["stage"]) and int(cfg.get("seed")) == int(r["seed"])
                  and cfg.get("players") == ["agent", "agent"] and cfg.get("mode") == "turn" and cfg.get("decision_ticks") == 30
                  and cfg.get("max_seconds") == 180 and cfg.get("assist") is True)
            if not ok:
                bad.append(f"{tag}: log config differs from the plan's settings")
            if arm == "HEED":
                heed_logs.append(str(log))
        total += len(rows)
        print(f"{arm}: {len(rows)} rows for {len(want)} planned games", flush=True)
    if heed_logs:
        with ProcessPoolExecutor(max_workers=workers) as pool:
            for log, n in pool.map(replay, [(code, l) for l in heed_logs]):
                if n != 0:
                    bad.append(f"{Path(log).name}: replay problems {n}")
        print(f"HEED: {len(heed_logs)} logs replayed", flush=True)
    for b in bad[:40]:
        print("PROBLEM", b)
    print(f"{'FAIL' if bad else 'OK'}: {total} games in {len(arms)} arms, {len(bad)} problems")
    sys.exit(1 if bad else 0)
