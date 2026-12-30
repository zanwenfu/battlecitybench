"""Does the new code with turn_lookahead off render exactly the prompts the locked v1.2 code logged?
For each v1.2 game: the rules must equal the logged system prompt, and every turn's prompt, up to the AI's own
memory of past turns, must equal the logged prompt. Usage: identity_check.py CODE_PYTHON RUNS LABEL..."""
import json, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path


def cut(text):
    for marker in ("\nYOUR LAST TURNS:", "\nYOUR PLAN FROM LAST TURN:", "\nChoose your action"):
        if marker in text:
            return text.split(marker)[0]
    return text


def check(args):
    code, runs, log = args
    sys.path.insert(0, code)
    from battle_city_bench import BattleCityEnv
    from battle_city_bench.llm.prompt import Labels, Memory, build_rules, render_turn
    from battle_city_bench.llm.replay import _reset
    recs = [json.loads(l) for l in open(Path(runs) / log)]
    cfg = recs[0]
    turns = [r for r in recs if r["type"] == "turn"]
    problems = []
    if build_rules(cfg["decision_ticks"], turn_lookahead=False) != cfg["system"]:
        problems.append("rules differ")
    labels, same, deaths = Labels(), 0, 0
    with BattleCityEnv() as env:
        obs = _reset(env, cfg, cfg["decision_ticks"])
        for t in turns:
            # As run.py does: deaths so far, from the outcomes of the turns before this one.
            text = render_turn(obs, t["turn"], Memory(), labels, cfg["decision_ticks"], cfg.get("max_seconds", 180),
                               cfg.get("assist", True), deaths=deaths, turn_lookahead=False)
            deaths += "YOU WERE DESTROYED" in (t.get("outcome") or "")
            if cut(text) != cut(t["prompt"]):
                problems.append(f"turn {t['turn']} differs")
            else:
                same += 1
            obs, _, term, trunc, _ = env.step(t["action"])
            if term or trunc:
                break
    return log, same, problems[:3]


if __name__ == "__main__":
    code, runs = sys.argv[1], sys.argv[2]
    logs = [g["log"] for label in sys.argv[3:] for g in json.load(open(Path(runs) / "sweeps" / f"{label}.json"))["games"]]
    with ProcessPoolExecutor(max_workers=24) as pool:
        results = list(pool.map(check, [(code, runs, l) for l in logs]))
    bad = [r for r in results if r[2]]
    print(f"{len(results)} games, {sum(r[1] for r in results)} turns identical, {len(bad)} games with differences")
    for r in bad[:5]:
        print("  ", r[0], r[2])
