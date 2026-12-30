"""How the frontier models' play changes without hints: all answers of the same games with prompt v1.2 (the archived
Table 1 logs, only the games also played without hints) and with 1.2-nohints: how often each stands still, how long its
answers are, how long they take. The same measures as results/2026-11-04-hints-off/tools/behaviour.py.

Run from the repo root: python results/2026-11-05-hints-off-frontier/tools/behaviour.py [OUT.md]"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "results/2026-11-04-hints-off/tools"))
from behaviour import NAME, games, row  # noqa: E402

V12 = {"Claude Opus 5.5": "results/2026-11-02-opus/logs/opus-v1.2.tar.xz",
       "gpt-6.1-sol": "results/2026-11-02-sol/logs/sol-v1.2-105.tar.xz"}
NOHINTS = "results/2026-11-05-hints-off-frontier/logs/hints-off-frontier.tar.xz"
PER_GAME = ROOT / "results/2026-11-05-hints-off-frontier/per-game/hints-off-frontier.jsonl"


def main() -> None:
    played = [json.loads(line) for line in PER_GAME.read_text().splitlines() if line.strip()]
    lines = ["| Player | Games | Answers | Standing still | Standing still, not firing | Output tokens an answer | Seconds an answer |",
             "|---|---|---|---|---|---|---|"]
    for (name, archive), (model, want) in zip(V12.items(), (("opus", "claude-opus"), ("sol", "gpt-6.1-sol"))):
        keys = {(r["stage"], r["seed"]) for r in played if r["model"] == model}
        same = (g for g in games(archive) if (int(g[0]["stage"]), g[0]["seed"]) in keys)
        lines.append(row(f"{name}, with hints", same))
        lines.append(row(f"{name}, without hints", games(NOHINTS, want)))
    text = "\n".join(lines) + "\n"
    if len(sys.argv) > 1:
        Path(sys.argv[1]).write_text(text)
    print(text)


if __name__ == "__main__":
    main()
