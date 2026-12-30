"""Write the run-log fixtures of the partial view (prompts 1.2-pv-talk and 1.2-pv; research_notes/
partial_view_plan_2026-12-07.md, section 3, "New fixtures"). Free: script players only, no model.

- v4_turn_partial_view_talk.jsonl: prompt 1.2-pv-talk, window 6, prompts logged, played by two share scripts: the share
  team of section 5 (tools/pv_teams.py, team "share": the heeding script with the reader and the exploring step, sending
  every enemy in its own view). The game is the first map, in order 1-35, at variation 0 (variations 1-3 are the practice
  seeds and 14-19 the test seeds) in which, within 60 turns, a non-empty message has reached the teammate's TEAM TALK and
  an enemy has been destroyed. It runs from the start to the first turn by which both have happened.
- v4_turn_partial_view.jsonl: prompt 1.2-pv (silent), the full view (window 26), 5 turns of the same game, so the
  full-view text is replayed word for word too.
- v4_turn_partial_view_r6.jsonl: prompt 1.2-pv (silent), window 6, 12 turns of the same game, so the silent partial-view
  text (its rules without TEAM TALK) is replayed word for word too.
The two silent fixtures are played by the heeding script itself (results/2026-11-14-team-fixes/tools/team_pairs.py,
"heed"), marked `scripted`: the share team reads TEAM TALK, which a silent game has not.

First written 7 Dec 2026 about 9:45 pm ET with the heeding script plus the share sender only; rewritten about 11:00 pm ET,
after the design and rules reviews, to use the share team of section 5 and to add the silent partial-view fixture.

Run from the repo root: python3 -I results/2026-12-07-partial-view/tools/make_fixture.py [--out DIR]
"""
import argparse
import importlib.util
import json
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "python"))

from battle_city_bench.llm.replay import verify_log  # noqa: E402
from battle_city_bench.llm.run import run_episode  # noqa: E402

FIXTURES = ROOT / "python" / "tests" / "fixtures" / "logs"
TEAM_PAIRS = ROOT / "results" / "2026-11-14-team-fixes" / "tools" / "team_pairs.py"
PV_TEAMS = Path(__file__).resolve().parent / "pv_teams.py"
WINDOW, FULL, VARIATION, MAX_TURNS, SILENT_TURNS = 6, 26, 0, 60, (5, 12)


def load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


PV = load("pv_teams", PV_TEAMS)
TP = load("team_pairs", TEAM_PAIRS)


class SilentScript(TP.Script):
    """The heeding script, marked scripted, for the silent fixtures."""

    provider = "none"
    scripted = True

    def __init__(self, slot: int) -> None:
        super().__init__("heed", slot)
        self.model = "script-heed"


def play_talk(path: Path, stage: int, turns: int) -> dict:
    players = [PV.TeamScript("share", slot) for slot in (0, 1)]
    return run_episode(players[0], p2=players[1], stage=str(stage), seed=VARIATION, decision_ticks=30, max_seconds=180,
                       log_path=path, max_turns=turns, progress_every=0, talk=True, view_window=WINDOW,
                       config={"team": "share"})


def play_silent(path: Path, stage: int, turns: int, cells: int) -> dict:
    return run_episode(SilentScript(0), p2=SilentScript(1), stage=str(stage), seed=VARIATION, decision_ticks=30,
                       max_seconds=180, log_path=path, max_turns=turns, progress_every=0, view_window=cells)


def first_turn_with_both(path: Path) -> int | None:
    """The first turn by which a non-empty message has reached the teammate (sent the turn before) and an enemy has
    been destroyed; None if not within the log."""
    turns = [json.loads(line) for line in path.read_text().splitlines()]
    turns = [r for r in turns if r["type"] == "turn"]
    sent = killed = None
    for r in turns:
        if sent is None and (r["message"] or r["p2"]["message"]):
            sent = r["turn"]
        if killed is None and r["killed"]:
            killed = r["turn"]
    if sent is None or killed is None or max(sent + 1, killed) > len(turns):
        return None
    return max(sent + 1, killed)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--out", default=str(FIXTURES), help="the folder to write the fixtures to (the tests' by default)")
    out = Path(ap.parse_args(argv).out)
    with tempfile.TemporaryDirectory() as folder:
        for stage in range(1, 36):
            trial = Path(folder) / f"stage{stage}.jsonl"
            play_talk(trial, stage, MAX_TURNS)
            turn = first_turn_with_both(trial)
            print(f"map {stage}: {'both by turn ' + str(turn) if turn else 'not within 60 turns'}", flush=True)
            if turn is not None:
                break
        else:
            print("no map qualifies", file=sys.stderr)
            return 1
    talk_log = out / "v4_turn_partial_view_talk.jsonl"
    full_log = out / "v4_turn_partial_view.jsonl"
    silent_log = out / "v4_turn_partial_view_r6.jsonl"
    play_talk(talk_log, stage, turn)
    play_silent(full_log, stage, SILENT_TURNS[0], FULL)
    play_silent(silent_log, stage, SILENT_TURNS[1], WINDOW)
    problems = verify_log(talk_log) + verify_log(full_log) + verify_log(silent_log)
    print(f"map {stage}, variation {VARIATION}: {turn} turns (window {WINDOW}, talk, share team), {SILENT_TURNS[0]} turns "
          f"(window {FULL}, silent) and {SILENT_TURNS[1]} turns (window {WINDOW}, silent); "
          f"{talk_log.stat().st_size}, {full_log.stat().st_size} and {silent_log.stat().st_size} bytes; "
          f"replay problems: {problems}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
