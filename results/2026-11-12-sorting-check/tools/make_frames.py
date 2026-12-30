"""Pictures for the 30-kill check (13 Nov 2026): each kill's game replayed exactly to the start of the answer that fired
the killing bullet, then frame by frame until the kill, so the page can draw the map and play the moment.

    python3 -I results/2026-11-12-sorting-check/tools/make_frames.py       # repo root; writes sample/frames.json

Every full turn replayed before the moment is checked against the logged state after it; the recorded kill must happen
to the logged target, by the logged bullet, in the logged turn, or the tool stops. Free: no model.
"""
import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "python"))
sys.path.insert(0, str(HERE))
import make_sample as MS  # noqa: E402

OUT = MS.OUT
ENEMY = re.compile(r"^\s+([A-Z]): (\w+), (\d+) hp, row ([0-9.]+), col ([0-9.]+), facing (\w+)")


def snap(obs):
    return {"t": [[x["id"], x["side"], x["x"], x["y"], x["direction"], x.get("level"), x.get("hp"), 1 if (x.get("helmet") or 0) > 0 else 0]
                  for x in obs["tanks"]],
            "b": [[b["id"], b["side"], b.get("tankId"), b["x"], b["y"], b["direction"]] for b in obs["bullets"]],
            "s": [[s["x"], s["y"]] for s in obs.get("spawning", [])]}


def main():
    from battle_city_bench import BattleCityEnv
    from battle_city_bench.llm.replay import _reset
    from battle_city_bench.llm.seats import same_state, state_of
    key = json.loads((OUT / "key.json").read_text())
    kf = {}
    for player in MS.LABELS:
        for k in map(json.loads, open(MS.MOMENTS / "outputs" / f"kill_frames_{player}.jsonl")):
            kf[(player, k["map"], k["variation"], k["i"], k.get("fired_turn"))] = k
    out = {}
    with BattleCityEnv() as env:
        for n in sorted(key, key=int):
            c = key[n]
            k = kf[(c["player"], c["map"], c["variation"], c["kill_index"], c["turn"])]
            man = json.loads(next((ROOT / "results").glob(f"*/sweeps/{MS.LABELS[c['player']]}.json")).read_text())
            g = next(x for x in man["games"] if int(x["stage"]) == c["map"] and int(x["seed"]) == c["variation"])
            recs = [json.loads(l) for l in open(ROOT / "runs" / g["log"])]
            cfg, turns = recs[0], [r for r in recs if r["type"] == "turn"]
            obs = _reset(env, cfg, cfg["decision_ticks"])
            for j in range(k["fired_i"]):
                obs, *_ = env.step(turns[j]["action"])
                if "after" in turns[j] and not same_state(turns[j]["after"], state_of(obs)):
                    raise RuntimeError(f"kill {n}: replay out of step at turn {turns[j]['turn']}")
            prompt = turns[k["fired_i"]]["prompt"]
            letters = {}
            for line in prompt.split("\n"):
                if m := ENEMY.match(line):
                    r, col = float(m.group(4)), float(m.group(5))
                    best = min((x for x in obs["tanks"] if x["side"] == "bot"), default=None,
                               key=lambda x: abs(x["y"] / 8 - r) + abs(x["x"] / 8 - col))
                    if best is not None and abs(best["y"] / 8 - r) + abs(best["x"] / 8 - col) <= 0.3:
                        letters[best["id"]] = m.group(1)
            frames, terrain0, kill_f, fire_f = [snap(obs)], obs["terrain"], None, None
            eagle = obs.get("eagle")
            done = False
            for j in range(k["fired_i"], k["i"] + 1):
                for f in range(1, cfg["decision_ticks"] + 1):
                    obs, _, term, trunc, _ = env.step(turns[j]["action"] if f == 1 else None, ticks=1)
                    frames.append(snap(obs))
                    idx = len(frames) - 1
                    if fire_f is None and j == k["fired_i"] and f == k["fired_f"]:
                        fire_f = idx
                    if kill_f is None and all(x["id"] != k["tank"] for x in obs["tanks"]) and any(t[0] == k["tank"] for t in frames[-2]["t"]):
                        kill_f = idx
                    if term or trunc:
                        done = True
                        break
                    if kill_f is not None and idx >= kill_f + 8:
                        done = True
                        break
                if done:
                    break
            if kill_f is None or fire_f is None:
                raise RuntimeError(f"kill {n}: the kill or the shot was not found in the replay (kill {kill_f}, shot {fire_f})")
            out[n] = {"terrain": terrain0, "terrain_end": obs["terrain"], "eagle": eagle, "frames": frames, "fire": fire_f,
                      "kill": kill_f, "target": k["tank"], "bullet": k["bullet"], "letters": {str(i): l for i, l in letters.items()},
                      "ticks": cfg["decision_ticks"]}
            print(f"kill {n}: {len(frames)} frames, shot at frame {fire_f}, hit at frame {kill_f}, {len(letters)} letters", flush=True)
    (OUT / "frames.json").write_text(json.dumps(out, separators=(",", ":")))
    print("written", (OUT / "frames.json").stat().st_size, "bytes")


if __name__ == "__main__":
    main()
