"""Amendment 2, item 3: the count of M2 by team turns, reported beside the registered count by answers (a team turn
counts if either tank acts on a sighting, plan "Sighting L."). Also the scrambled turns with an empty donor message, as
turns. Descriptive; read from the logs with the registered pv_common.Game. usage: team_turns.py OUT.json"""
import json, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, "${BCB_REPO}/results/2026-12-07-partial-view/tools")
import pv_common as C
RUNS = Path("${BCB_REPO}/results/2026-12-08-partial-view-test/runs")
DONORS = Path("${BCB_REPO}/results/2026-12-08-partial-view-practice/runs")
out = {}
for arm, team in (("PS", "share"), ("PX", "scrambled")):
    games, problems = C.load_arm(RUNS, team, 8, C.TEST_VARIATIONS)
    assert not problems, problems
    turns = acting = 0
    empty_turns, games_with_empty = 0, 0
    for g in games.values():
        for r in g.turns:
            turns += 1
            acting += any(C.plan_of(p).startswith("Sighting ") for p in C.parts_of(r))
        if team == "scrambled":
            donor_turns = {r["turn"] for r in C.records_of(DONORS / g.config["donor"]) if r["type"] == "turn"}
            e = sum(r["turn"] + g.config["scramble"]["offset"] not in donor_turns for r in g.turns)
            empty_turns += e
            games_with_empty += e > 0
    out[arm] = {"team_turns": turns, "team_turns_acting_on_a_sighting": acting, "rate": acting / turns}
    if team == "scrambled":
        out[arm].update(empty_donor_turns=empty_turns, games_with_an_empty_donor_turn=games_with_empty)
out["ratio_PX_over_PS"] = out["PX"]["rate"] / out["PS"]["rate"]
Path(sys.argv[1]).write_text(json.dumps(out, indent=1) + "\n")
print(json.dumps(out, indent=1))
