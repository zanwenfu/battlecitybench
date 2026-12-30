"""The free check of the two new script teams (plan B, "a free check on 2 maps each"): every game replays exactly, the
guard (P1) stays near the eagle, and the focus team often goes for the same enemy. Run on a compute node from the
cluster workspace's repo root:

    python -I results/2026-11-15-team-control/tools/check_pairs.py CODE_PYTHON_DIR RUNS_DIR [RUNS_DIR ...]
"""
import glob
import json
import re
import statistics
import sys

YOU = re.compile(r"^YOU \(P[12]\): row ([0-9.]+), col ([0-9.]+)", re.M)
FOCUS = re.compile(r"Focus on ([A-Z]+)\.")

sys.path.insert(0, sys.argv[1])
from battle_city_bench.llm.replay import verify_log  # noqa: E402

for runs in sys.argv[2:]:
    for f in sorted(glob.glob(f"{runs}/team-script_none_turn_stage*_seed6.jsonl")):
        recs = [json.loads(x) for x in open(f)]
        turns = [r for r in recs if r["type"] == "turn"]
        s = next(r for r in recs if r["type"] == "summary")
        dist = {0: [], 1: []}
        focus_both = focus_any = 0
        for t in turns:
            for k, part in enumerate((t, t["p2"])):
                if m := YOU.search(part.get("prompt") or ""):
                    dist[k].append(max(abs(float(m.group(1)) - 24), abs(float(m.group(2)) - 12)))
            a = FOCUS.search((t.get("decision") or {}).get("plan") or "")
            b = FOCUS.search((t["p2"].get("decision") or {}).get("plan") or "")
            focus_any += bool(a or b)
            focus_both += bool(a and b and a.group(1) == b.group(1))
        mean = lambda xs: statistics.mean(xs) if xs else float("nan")  # noqa: E731
        print(f"{f.split('/')[-2]} map {s['stage']}: {s['result']}, kills {sum(s['kills'].values())}+"
              f"{sum(s['p2']['kills'].values())}, {s['game_seconds']} s, {len(turns)} turns | replay problems "
              f"{len(verify_log(f))} | distance from the eagle P1 {mean(dist[0]):.1f}, P2 {mean(dist[1]):.1f} cells | "
              f"turns with a focus note {focus_any}, both on the same agreed enemy {focus_both}")
