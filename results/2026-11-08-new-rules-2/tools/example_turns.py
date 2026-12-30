"""Write the prompts of the two new rules for the user to read, free (no model, no API):

    python results/2026-11-08-new-rules-2/tools/example_turns.py

prompts/print-prompt-1.2-still.txt and prompts/print-prompt-1.2-hurt.txt: `python -m battle_city_bench.llm.run
--print-prompt` with prompts/1.2-still.toml and prompts/1.2-hurt.toml (map 1, variation 6, 0.5 s turns): the rules and
the first turn. prompts/example-turns.txt: two later turns in full, as a script met them on map 1, variation 6: the
careful hint follower one answer before standing still destroys it (1.2-still), and the chaser's first turn with a
power-up on the map (1.2-hurt), each with the outcome that followed.
"""
import contextlib
import io
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "python"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from battle_city_bench.llm.prompt import STILL_LIMIT_FRAMES  # noqa: E402
from battle_city_bench.llm.run import main, run_episode  # noqa: E402
from play_rules import Scripted  # noqa: E402

out = HERE / "prompts"
out.mkdir(exist_ok=True)
for version in ("1.2-still", "1.2-hurt"):
    config = out / f"{version}.toml"
    config.write_text(f'[run]\nprompt_version = "{version}"\nstage = "1"\nseed = 6\ndecision_ticks = 30\nmax_seconds = 180\n\n'
                      '[p1]\nprovider = "anthropic"\n')
    with contextlib.redirect_stdout(io.StringIO()) as text:
        assert main(["--config", str(config), "--print-prompt"]) == 0
    (out / f"print-prompt-{version}.txt").write_text(text.getvalue())


class Watching(Scripted):
    """A script that keeps the first turn text matching `wanted`, and the outcome of its answer."""

    def __init__(self, name, wanted):
        super().__init__(name)
        self.wanted, self.seen, self.turn = wanted, None, 0

    def decide(self, system, user):
        self.turn += 1
        if self.seen is None and self.wanted(user):
            self.seen = (self.turn, user)
        return super().decide(system, user)


parts = []
for title, name, kw, wanted in (
    ("Prompt 1.2-still, the careful hint follower one answer before standing still destroys it", "hint-safe",
     {"still_limit": STILL_LIMIT_FRAMES}, lambda u: "it is destroyed in 30 frames" in u),
    ("Prompt 1.2-hurt, the chaser's first turn with a power-up on the map", "chaser", {"powerups_hurt": True},
     lambda u: "POWER-UPS (touching one destroys your tank):" in u),
):
    player = Watching(name, wanted)
    log = out / "example.jsonl"
    run_episode(player, stage="1", seed=6, decision_ticks=30, max_seconds=180, log_path=log, log_prompts=False,
                progress_every=0, **kw)
    turn, text = player.seen
    record = next(r for r in map(json.loads, log.read_text().splitlines()) if r.get("turn") == turn)
    log.unlink()
    d = record["decision"]
    parts += [f"===== {title} (turn {turn}) =====", text, "",
              f"----- The answer: {d['move']}{' ' + str(d['cells']) + ' cells' if d['cells'] else ''}"
              f"{', then face ' + d['then_face'] if d['then_face'] else ''}{' + fire' if d['fire'] else ''}. "
              f"The outcome the next turn shows: {record['outcome']}", "", ""]
(out / "example-turns.txt").write_text("\n".join(parts))
print("wrote", ", ".join(sorted(p.name for p in out.iterdir())))
