"""Read paid limited-bullets games next to the same model's normal game on the same map and variation (no model, no key).

    python read_paid.py LOG.jsonl [LOG.jsonl ...]     # from the repo root

For each game: the result, kills, bullets fired (the engine's count), kills a bullet, how often the model asked to fire,
and the plans that mention bullets; for its Table 1 game, the same counts (bullets from the outcome lines, a little low).
"""
import json
import re
import sys
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
TABLE1 = {"claude-haiku-5-5": "haiku-v1.2-125", "global.openai.gpt-6-luna": "luna-v1.2-125", "global.openai.gpt-6.1-sol": "sol-v1.2-105",
          "claude-sonnet-5-5": "sonnet-v1.2-125", "claude-opus-5-5": "opus-v1.2",
          "zai.glm-5": "glm5-v1.2", "jev-1.14.0": "jev-v1.2"}
FIRED = re.compile(r"^fired(?: (\d+) times)?$")


def records(text):
    return [json.loads(line) for line in text.splitlines() if line.strip()]


def normal_game(model, stage, seed):
    label = TABLE1[model]
    manifest = json.loads(next((ROOT / "results").glob(f"*/sweeps/{label}.json")).read_text())
    log = next(g["log"] for g in manifest["games"] if int(g["stage"]) == stage and int(g["seed"]) == seed)
    for archive in (ROOT / "results").glob("*/logs/*.tar.xz"):
        with tarfile.open(archive) as tar:
            for member in tar:
                if member.name == log:
                    return records(tar.extractfile(member).read().decode())
    raise SystemExit(f"{log} not found")


def describe(rows, shots=None):
    turns = [r for r in rows if r.get("type") == "turn"]
    s = rows[-1]
    if shots is None:
        shots = sum(int(m.group(1) or 1) for r in turns for part in (r.get("outcome") or "").split("; ")
                    for m in [FIRED.match(part.strip().rstrip("."))] if m)
    kills = sum(s["kills"].values())
    asked = sum(bool(r["action"].get("fire")) for r in turns)
    return (f"{s['result']}, {kills} kills, lost {s['deaths']}, {s['game_seconds']} s, {len(turns)} answers, "
            f"fire asked on {asked} ({asked / max(1, len(turns)):.0%}), {shots} bullets fired, {kills / max(1, shots):.2f} kills a bullet, "
            f"${s.get('total_cost_usd') or 0:.3f}")


for path in sys.argv[1:] if __name__ == "__main__" else []:
    rows = records(Path(path).read_text())
    c, s = rows[0], rows[-1]
    print(f"== {Path(path).name}")
    print(f"  with 30 bullets: {describe(rows, s['ammo'] - s['bullets_left'])}")
    print(f"  normal game:     {describe(normal_game(c['model'], int(c['stage']), int(c['seed'])))}")
    turns = [r for r in rows if r.get("type") == "turn"]
    plans = [(r["turn"], r["decision"].get("plan") or "") for r in turns]
    about = [(t, p) for t, p in plans if re.search(r"bullet|ammo|conserv|save|waste|wisely", p, re.I)]
    print(f"  plans that mention bullets or saving: {len(about)} of {len(plans)}")
    for t, p in about[:6] + (about[-3:] if len(about) > 9 else []):
        print(f"    turn {t}: {p[:220]}")
    left = [int(m.group(1)) for r in turns for m in [re.search(r"Bullets left: (\d+)\.", r.get("prompt") or "")] if m]
    print(f"  bullets left at turns 1, 25, 50, 75, 100: {[left[i] for i in (0, 24, 49, 74, 99) if i < len(left)]}")
    print(f"  last 3 outcomes: {[r.get('outcome') for r in turns[-3:]]}")
