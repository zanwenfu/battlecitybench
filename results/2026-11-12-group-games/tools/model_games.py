"""Part 2 of research_notes/group_games_plan_2026-11-12.md: the 54 saved model games of one against two set out like
the scripted games of ladder_play.py (free: reads logs and last night's trace; no replay, no model).

    python3 -I results/2026-11-12-group-games/tools/model_games.py OUT.jsonl        # from the repo root

Per game: who played, the lone slot, every lost life (the step it happened in, the killer where known, the victim; from
results/2026-11-12-heldout/outputs/arena_trace.jsonl, which found them by exact replay), where every tank was after
each step (the log's own record), the engine's count of hits on a teammate, the result, and each team member's plans.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "results/2026-11-12-heldout/tools"))
from arena_trace import sources  # noqa: E402  (the same selection of logs as the trace)

trace = {}
for line in open(ROOT / "results/2026-11-12-heldout/outputs/arena_trace.jsonl"):
    g = json.loads(line)
    if g["rule"] == "one-against-two":
        trace[g["game"]] = g

MATE = re.compile(r"Your teammate is tank (\d+)")
rows = []
for name, raw in sources():
    if name not in trace:
        continue
    recs = [json.loads(x) for x in raw.splitlines() if x.strip()]
    cfg, summ = recs[0], recs[-1]
    steps = [r for r in recs if r["type"] == "step"]
    index = {s["turn"]: i for i, s in enumerate(steps)}
    t = trace[name]
    lone = summ["lone_slot"]
    events = [[steps[index[d["turn"]]]["after"]["tick"], d["killer"], d["victim"], index[d["turn"]]] for d in t["deaths"]]
    plans = {}
    for r in recs:
        if r["type"] == "turn" and r["player"] != lone and r.get("prompt"):
            m = MATE.search(r["prompt"])
            plans.setdefault(r["player"], {"mate": int(m[1]) if m else None, "plans": []})["plans"].append(
                (r.get("decision") or {}).get("plan") or "")
    teams = cfg["arena"]["teams"]
    rows.append({"game": name, "stage": int(cfg["stage"]), "seed": cfg["seed"], "names": cfg["names"], "teams": teams,
                 "lone": lone, "n_team": 2, "start_tick": steps[0]["tick"], "end_tick": summ["end_tick"],
                 "result": summ.get("result"), "winning_team": summ.get("winning_team"), "lone_won": summ.get("winning_team") == teams[lone],
                 "kills": [sum(r) for r in summ["arena"]["kills"]], "deaths": summ["arena"]["deaths"],
                 "freezes": summ["arena"]["freezes"], "events": sorted(events, key=lambda e: (e[0], e[3])),
                 "pos": [s["after"]["tanks"] for s in steps],
                 "plans": {str(k): v for k, v in plans.items()},
                 "trace_check": t["check"]})
out = Path(sys.argv[1])
out.parent.mkdir(parents=True, exist_ok=True)
out.write_text("".join(json.dumps(r) + "\n" for r in rows))
print(len(rows), "games written;", sum(1 for r in rows if not (r["trace_check"]["kills"] and r["trace_check"]["deaths"])),
      "whose traced counts differ from the game's own summary")
