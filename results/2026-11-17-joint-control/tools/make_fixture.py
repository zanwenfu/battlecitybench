"""Write the run-log fixture for prompt 1.2-joint: a scripted stand-in (no model) controls both tanks for 12 turns of
map 1, variation 7, driving, turning and firing, with one unusable answer.

Run from the repo root: python3 -I results/2026-11-17-joint-control/tools/make_fixture.py
Writes python/tests/fixtures/logs/v4_turn_joint.jsonl ("prompt_version": "1.2-joint", "joint": true and "p2" in config,
no "p2_system"; P2's part of a turn record without a prompt or cost of its own; "joint": true in the summary).
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "python"))

from battle_city_bench.llm.claude import Decision  # noqa: E402
from battle_city_bench.llm.replay import verify_log  # noqa: E402
from battle_city_bench.llm.run import run_episode  # noqa: E402

ORDERS = [  # (P1's order, P2's order); None makes the answer unusable
    ({"move": "up", "cells": 2.0}, {"move": "up", "cells": 2.0}),
    ({"move": "left", "cells": 3.0, "then_face": "up", "fire": True}, {"move": "right", "cells": 3.0}),
    ({"move": "face_up", "fire": True}, {"move": "up", "cells": None, "fire": True}),
    ({"move": "stop"}, None),
    ({"move": "up", "cells": 1.5}, {"move": "face_left"}),
    ({"move": "right", "cells": 1.0, "then_face": "up", "fire": True}, {"move": "left", "cells": 2.0, "fire": True}),
] * 2


class ScriptedJoint:
    model, provider = "scripted-joint", "none"

    def __init__(self):
        self.turn, self.schema, self.parse = 0, {}, None

    def decide(self, system, user):
        p1, p2 = ORDERS[self.turn]
        self.turn += 1
        full = lambda o: {"move": o["move"], "fire": o.get("fire", False), "cells": o.get("cells"),
                          "then_face": o.get("then_face")}
        raw = json.dumps({"plan": f"Scripted answer {self.turn}.", "p1": full(p1),
                          "p2": full(p2) if p2 else {"move": "jump", "fire": False, "cells": None, "then_face": None}})
        try:
            move, fire, plan, cells, then_face = self.parse(raw)
        except ValueError as problem:
            return Decision(None, None, "", error=str(problem), raw=raw)
        return Decision(move, fire, plan, raw=raw, cells=cells, then_face=then_face)


out = ROOT / "python" / "tests" / "fixtures" / "logs" / "v4_turn_joint.jsonl"
summary = run_episode(ScriptedJoint(), stage="1", seed=7, decision_ticks=30, max_seconds=180, log_path=out,
                      max_turns=len(ORDERS), progress_every=0, joint=True)
problems = verify_log(out)
print(summary["result"], "turns", summary.get("turns"), "invalid", summary.get("invalid_replies"),
      "| replay problems:", problems)
sys.exit(1 if problems else 0)
