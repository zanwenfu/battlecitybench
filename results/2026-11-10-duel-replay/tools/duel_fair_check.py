"""The eagle duel's power-up asymmetry, checked by exact replay (free: no model, no key; asked by the second round-2
outside review of 10 Nov 2026, which found the paper's check a heuristic scan of the logs over 43 games).

    python3 results/2026-11-10-duel-replay/tools/duel_fair_check.py [WORKERS] [LIMIT]      # from the repo root

The 1,470 model duels of the paper (the games of results/paper/make_versus_tables.py's Table V1c: the same sweeps, the
same rule for a finished game) were played with the engine's original order for power-ups: when both tanks touch a
power-up in the same frame, the first player is served first. The engine's `fair_pickups` setting, added afterwards,
gives such a power-up to the tank on whose side of the map it lies. A game can differ under it only through such a
frame. Each duel is replayed twice from its logged answers:
- as played (fair_pickups off): every turn must match the checkpoint in its log;
- with fair_pickups on: every step's whole observation is compared with the first replay's.
A game whose two replays never differ had no frame in which the correction changes anything, so its result stands
exactly. For a game that differs, the first differing step is recorded, and the result of the second replay (the logged
answers played on after the difference, so only an indication). Writes outputs/duel_fair_check.txt, .csv and .json.
"""
import collections
import csv
import hashlib
import json
import sys
import tarfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
R = ROOT / "results"
OUT = Path(__file__).resolve().parents[1] / "outputs"
sys.path.insert(0, str(ROOT / "python"))

# Table V1c's games: results/paper/make_versus_tables.py, section 1 and 1c.
LABELS = ["v4m-hl", "v4m-lj", "v4m-hj", "d35-hl", "d35-lj", "d35-hj", "top-oh-t", "top-ol-t", "top-oj-t", "top-sh-t",
          "top-sl-t", "top-sj-t", "top-os-t", "top-oh", "top-ol", "top-oj", "top-sh", "top-sl", "top-sj", "top-os",
          "top-sl-r", "jev-r1", "jev-r2", "cut8-r1", "cut8-r2"]
FINISHED = {"p1", "p2", "draw", "timeout"}


def select():
    manifests = {p.stem: json.loads(p.read_text()) for p in sorted(R.glob("*/sweeps/*.json"))}
    new = sorted(k for k, m in manifests.items() if k.startswith(("f-samples-", "f-half1-", "f-half2-")) and m["games"] and "p1" in m["games"][0])
    wanted = {}
    for label in LABELS + new:
        for g in manifests[label]["games"]:
            wanted[g["log"]] = (label, g["p1"]["name"], g["p2"]["name"])
    logs = {}
    for archive in sorted(R.glob("*/logs/*.tar.xz")):
        with tarfile.open(archive) as tar:
            for member in tar:
                if member.isfile() and member.name in wanted and not Path(member.name).name.startswith("._"):
                    logs[member.name] = tar.extractfile(member).read().decode()
    games = []
    for log, (label, p1, p2) in wanted.items():
        recs = [json.loads(x) for x in logs[log].splitlines() if x.strip()]
        s = recs[-1]
        if s["type"] != "summary" or s.get("api_error") or s["result"] not in FINISHED or p1 == p2:
            continue
        games.append({"log": log, "label": label, "p1": p1, "p2": p2, "result": s["result"], "recs": recs})
    return games


def signature(obs):
    return hashlib.sha256(json.dumps(obs, sort_keys=True, default=str).encode()).hexdigest()


def check(game, mutate=False):
    from battle_city_bench.env import BattleCityEnv
    from battle_city_bench.llm.replay import _reset
    from battle_city_bench.llm.seats import same_state, state_of
    recs = game["recs"]
    config = next(r for r in recs if r["type"] == "config")
    assert config.get("versus") and config.get("mirrored") and not config.get("fair_pickups"), game["log"]
    turns = [r for r in recs if r["type"] == "turn"]
    out = {"log": game["log"], "label": game["label"], "p1": game["p1"], "p2": game["p2"], "stage": config["stage"],
           "logged_result": game["result"]}
    with BattleCityEnv() as env:
        runs = []
        for fair in (False, True):
            _reset(env, {**config, "fair_pickups": fair}, config.get("decision_ticks", 12))
            sigs, mismatches, result, steps = [], 0, None, 0
            for i, turn in enumerate(turns):
                actions = turn.get("actions") or [turn["action"]]
                if mutate and fair and i == len(turns) // 2:
                    # Broken on purpose: player 1's answer at mid-game changed in the second replay only.
                    a0 = dict(actions[0])
                    a0["move"], a0["fire"] = ("left" if a0.get("move") != "left" else "right"), not a0.get("fire")
                    actions = [a0] + list(actions[1:])
                obs, _, terminated, truncated, info = env.step(actions)
                steps += 1
                sigs.append(signature(obs))
                if not fair and turn.get("after") is not None and not same_state(turn["after"], state_of(obs)):
                    mismatches += 1
                if terminated or truncated:
                    result = info.get("result", obs.get("result"))
                    break
            runs.append((sigs, mismatches, result, steps))
    (a, mis, res_a, n_a), (b, _, res_b, n_b) = runs
    first = next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), None if n_a == n_b else min(n_a, n_b))
    out.update(turns=len(turns), checkpoint_mismatches=mis, replay_result=res_a, differs=first is not None,
               first_diff_turn=None if first is None else first + 1, fair_result=res_b)
    return out


def main():
    workers = int(sys.argv[1]) if len(sys.argv) > 1 else 2
    limit = int(sys.argv[2]) if len(sys.argv) > 2 else None
    games = select()
    print(f"selected {len(games)} finished duels between different players", flush=True)
    # The comparison must see a difference when there is one: three games with one answer changed in the second replay.
    broken = [check(g, mutate=True)["differs"] for g in games[:3]]
    assert all(broken), broken
    print("broken on purpose: a changed answer is seen in 3 of 3 games", flush=True)
    # And it must see the asymmetry itself where it is known to occur: the engine test's scripted tank playing itself on
    # maps 15 and 11, variation 6 (python/tests/test_versus.py, FairPickupsTest), played with fair pickups off.
    sys.path.insert(0, str(ROOT / "python" / "tests"))
    import tempfile
    from battle_city_bench.llm.run import run_episode
    from test_versus import HintFollower
    with tempfile.TemporaryDirectory() as d:
        for stage in ("15", "11"):
            log = Path(d) / f"control-{stage}.jsonl"
            run_episode(HintFollower(), p2=HintFollower(), stage=stage, seed=6, versus=True, versus_prompt="versus-4",
                        decision_ticks=30, max_seconds=95, log_path=log, progress_every=0, fair_pickups=False, mirrored=True)
            recs = [json.loads(x) for x in log.read_text().splitlines() if x.strip()]
            r = check({"log": log.name, "label": "control", "p1": "script", "p2": "script", "result": recs[-1]["result"], "recs": recs})
            assert r["differs"] and r["checkpoint_mismatches"] == 0, r
            print(f"control: the scripted self-play on map {stage} differs under fair pickups from turn {r['first_diff_turn']}", flush=True)
    if limit:
        games = games[:limit]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        rows = list(pool.map(check, games, chunksize=8))
    lines = []

    def say(text=""):
        lines.append(text)
        print(text, flush=True)

    say(f"The eagle duels replayed with the engine's original power-up order and with fair pickups ({len(rows)} games).")
    say(f"Replays as played that match every logged checkpoint: {sum(r['checkpoint_mismatches'] == 0 for r in rows)} of {len(rows)}; "
        f"replays whose result equals the logged result: {sum(r['replay_result'] == r['logged_result'] for r in rows)} of {len(rows)}.")
    diff = [r for r in rows if r["differs"]]
    say(f"Games in which fair pickups change anything at all: {len(diff)} of {len(rows)}.")
    if diff:
        changed = [r for r in diff if r["fair_result"] != r["replay_result"]]
        say(f"  Of these, the logged answers played on under fair pickups end with another result in {len(changed)} "
            f"(an indication only: after the first difference the answers no longer fit the game).")
        say(f"  First differing turn: median {sorted(r['first_diff_turn'] for r in diff)[len(diff) // 2]}, "
            f"range {min(r['first_diff_turn'] for r in diff)} to {max(r['first_diff_turn'] for r in diff)}.")
        by_pair = collections.Counter(" vs ".join(sorted((r["p1"], r["p2"]))) for r in diff)
        say("  By pair: " + "; ".join(f"{k} {v}" for k, v in sorted(by_pair.items())))
        wins = collections.Counter(r["logged_result"] for r in changed)
        say(f"  Logged results of the games whose result changed: {dict(wins)}")
    OUT.mkdir(exist_ok=True)
    suffix = "" if not limit else f"_first{limit}"
    (OUT / f"duel_fair_check{suffix}.txt").write_text("\n".join(lines) + "\n")
    with open(OUT / f"duel_fair_check{suffix}.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    (OUT / f"duel_fair_check{suffix}.json").write_text(json.dumps({"games": len(rows), "differ": len(diff),
                                                                    "checkpoint_ok": sum(r["checkpoint_mismatches"] == 0 for r in rows)}, indent=1) + "\n")


if __name__ == "__main__":
    main()
