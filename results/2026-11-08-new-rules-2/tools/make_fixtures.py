"""Write the two log fixtures of the new rules (python/tests/fixtures/logs/), free: no model, no API.

    python results/2026-11-08-new-rules-2/tools/make_fixtures.py

v4_turn_still.jsonl: prompt 1.2-still on map 1, variation 6, 0.5 s turns, 14 answers with their prompts: one drive up,
then "stop" every answer, so the tank is destroyed for standing still in turn 7 and reappears.
v4_turn_hurt.jsonl: prompt 1.2-hurt on map 1, variation 6, the chaser script (tools/play_rules.py), up to the answer
after its first touch of a power-up (prompts left out, to keep the file small).
"""
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "python"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from battle_city_bench.llm.claude import Decision  # noqa: E402
from battle_city_bench.llm.prompt import STILL_LIMIT_FRAMES  # noqa: E402
from battle_city_bench.llm.run import run_episode  # noqa: E402
from play_rules import Scripted  # noqa: E402

OUT = ROOT / "python/tests/fixtures/logs"


class DriveThenStand:
    model = "drive-then-stand"
    provider = "none"

    def __init__(self):
        self.turn = 0

    def decide(self, system, user):
        self.turn += 1
        if self.turn == 1:
            return Decision("up", False, "Up a cell.", cells=1.0)
        return Decision("stop", False, "Hold.")


run_episode(DriveThenStand(), stage="1", seed=6, decision_ticks=30, max_seconds=180, still_limit=STILL_LIMIT_FRAMES,
            log_path=OUT / "v4_turn_still.jsonl", max_turns=14, progress_every=0)

# The chaser's game up to its first touch of a power-up, then one answer more.
with tempfile.TemporaryDirectory() as folder:
    probe = Path(folder) / "probe.jsonl"
    run_episode(Scripted("chaser"), stage="1", seed=6, decision_ticks=30, max_seconds=180, powerups_hurt=True,
                log_path=probe, log_prompts=False, progress_every=0)
    turns = [r for r in map(json.loads, probe.read_text().splitlines()) if r["type"] == "turn"]
    first = next(t["turn"] for t in turns if "(a power-up touched your tank)" in t["outcome"])
run_episode(Scripted("chaser"), stage="1", seed=6, decision_ticks=30, max_seconds=180, powerups_hurt=True,
            log_path=OUT / "v4_turn_hurt.jsonl", log_prompts=False, max_turns=first + 1, progress_every=0)
print(f"wrote {OUT / 'v4_turn_still.jsonl'} and {OUT / 'v4_turn_hurt.jsonl'} (first touch in turn {first})")
