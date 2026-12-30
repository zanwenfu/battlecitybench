"""Every answer a model gave that the help-only script would not have given, replayed both ways (free; no model;
14 Nov 2026; plan: research_notes/model_vs_script_plan_2026-11-14.md).

    python -I results/2026-11-14-model-vs-script/tools/branch_run.py WORKERS OUTDIR PLAYER [PLAYER ...]   # repo root
    python -I results/2026-11-14-model-vs-script/tools/branch_run.py WORKERS OUTDIR PLAYER --games 2 --limit 4  # a test
    python -I results/2026-11-14-model-vs-script/tools/branch_run.py WORKERS OUTDIR PLAYER --maps 1-7            # a chunk
(--maps was added after the plan's commit, only to split the run into small cluster jobs; a chunk writes
games_<PLAYER>_m<a>-<b>.jsonl and branch_<PLAYER>_m<a>-<b>.jsonl, which branch_report.py reads together.)

For each base game of PLAYER (maps 1-35, variations 6-8, prompt v1.2, the game waits), every logged answer is set
against the answer the help-only script ("hint-safe", results/2026-11-04-baselines) gives on the same logged turn
text. The two are the same when they drive the same way (or, for a turn in place, end facing the same way) and fire the
same (results/2026-11-09-adaptation/tools/hint_agreement.py's rule; the distance is not compared).

At every answer where they differ, the game is replayed exactly from its log to the start of that answer (each
replayed turn checked against the logged state after it), twice:
  M   the model's logged answer, then CONT answers chosen by the script;
  S   the script's answer, then CONT answers chosen by the script.
The two branches differ only in that one answer, and both go on the same way (the script reading the turn text the
engine renders for the branch), so M - S is what the model's departure was worth if play had then gone on like the
script. Recorded after every answer of each branch: the player's kills since the branch began, its lives lost, and the
game's result if it ended. The enemies draw from one seeded random stream, so a changed answer can change later draws:
each branch is one draw; only totals over many answers mean anything.

Checks (each recorded per game and reported):
  replay   every replayed turn matches the logged state after it (else the game is dropped and named);
  render   at each differing answer, the script's answer on the turn text rendered for the branch (fresh enemy letters
           and an empty memory) is the same as on the logged text; a mismatch means the branch's continuation reads a
           slightly different text than a real game would;
  null     at up to two answers per game where the model's engine action equals the script's exactly, both branches
           are run and must give identical outcomes (determinism).
Writes OUTDIR/branch_<PLAYER>.jsonl (one row per differing answer) and OUTDIR/games_<PLAYER>.jsonl (one row per game).
"""
import importlib.util
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "python"))

LABELS = {"Opus": "opus-v1.2", "Sol": "sol-v1.2-105", "Sonnet": "sonnet-v1.2-125", "Haiku": "haiku-v1.2-125",
          "Luna": "luna-v1.2-125", "GLM": "glm5-v1.2"}
KIND = {"Dodge.": "dodge", "Right now.": "right now", "Clear shot.": "clear shot", "Firing spot.": "firing spot",
        "Power-up.": "power-up", "Turret.": "nothing to follow"}
CONT = 12  # answers after the branched one (6 s of game time); the plan's main window is the first 5 (3 s in all)


def load_script():
    spec = importlib.util.spec_from_file_location("play_baselines", ROOT / "results/2026-11-04-baselines/tools/play_baselines.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod.make_policy("hint-safe")


def same_way(mine, theirs):
    """hint_agreement.py's rule: the same drive direction, or for a turn in place the same final facing; same fire."""
    if bool(mine.get("fire")) != bool(theirs.get("fire")):
        return False
    if theirs["move"] == "stop":
        return mine.get("move") == "stop" and mine.get("face") == theirs.get("face")
    return mine.get("move") == theirs["move"]


def kills_of(obs):
    return sum(obs["players"][0]["kills"].values())


def branch(env, cfg, turns, i, first, script, deaths_before):
    """Replay to answer i, play `first`, then CONT script answers. Returns per-answer [kills, lives lost, result]."""
    from battle_city_bench.llm.prompt import Labels, Memory, render_turn, to_env_action
    from battle_city_bench.llm.replay import _reset
    from battle_city_bench.llm.seats import same_state, state_of
    obs = _reset(env, cfg, cfg["decision_ticks"])
    for t in turns[:i]:
        obs, *_ = env.step(t["action"])
    if i and not same_state(turns[i - 1]["after"], state_of(obs)):
        raise RuntimeError(f"turn {turns[i]['turn']}: replay out of step with the log")
    k0, lost, out = kills_of(obs), 0, []
    labels, memory = Labels(), Memory()
    render_first = None
    action = first
    for step in range(CONT + 1):
        if step > 0:
            text = render_turn(obs, turns[i]["turn"] + step, memory, labels, cfg["decision_ticks"], cfg["max_seconds"],
                               cfg.get("assist", True), deaths=deaths_before + lost)
            d = script(text)
            action = to_env_action(d.move or "stop", bool(d.fire), d.cells, d.then_face)
        obs, _, term, trunc, info = env.step(action)
        lost += info["events"][0]["deaths"]
        out.append([kills_of(obs) - k0, lost, info["result"] if (term or trunc) else None])
        if term or trunc:
            break
    return out


def rendered_script_answer(env, cfg, turns, i, script, deaths_before):
    """The script's answer at answer i on the text rendered the branch's way (fresh letters, empty memory)."""
    from battle_city_bench.llm.prompt import Labels, Memory, render_turn, to_env_action
    from battle_city_bench.llm.replay import _reset
    obs = _reset(env, cfg, cfg["decision_ticks"])
    for t in turns[:i]:
        obs, *_ = env.step(t["action"])
    d = script(render_turn(obs, turns[i]["turn"], Memory(), Labels(), cfg["decision_ticks"], cfg["max_seconds"],
                           cfg.get("assist", True), deaths=deaths_before))
    return to_env_action(d.move or "stop", bool(d.fire), d.cells, d.then_face)


def game_job(args):
    player, log, stage, seed, limit = args
    from battle_city_bench import BattleCityEnv
    from battle_city_bench.llm.prompt import to_env_action
    script = load_script()
    recs = [json.loads(line) for line in open(ROOT / "runs" / log)]
    cfg, turns = recs[0], [r for r in recs if r["type"] == "turn"]
    rows, info = [], {"player": player, "map": stage, "variation": seed, "log": log, "answers": len(turns),
                      "same": 0, "differ": 0, "by_kind": {}, "render_mismatch": 0, "null_checks": 0, "null_fail": 0,
                      "error": None}
    deaths = 0
    plan = []
    for i, t in enumerate(turns):
        d = script(t["prompt"])
        sa = to_env_action(d.move or "stop", bool(d.fire), d.cells, d.then_face)
        kind = KIND.get(d.plan, "other")
        same = same_way(t["action"], sa)
        k = info["by_kind"].setdefault(kind, [0, 0])
        k[0] += 1
        k[1] += same
        info["same" if same else "differ"] += 1
        plan.append((i, t, sa, kind, same, deaths))
        deaths += ("YOU WERE DESTROYED" in (t.get("outcome") or "")) if t.get("outcome") else 0
    try:
        with BattleCityEnv() as env:
            nulls = [p for p in plan if p[4] and p[1]["action"] == p[2]][:2]
            for i, t, sa, kind, same, dead in nulls:
                a = branch(env, cfg, turns, i, t["action"], script, dead)
                b = branch(env, cfg, turns, i, sa, script, dead)
                info["null_checks"] += 1
                info["null_fail"] += a != b
            todo = [p for p in plan if not p[4]]
            if limit:
                todo = todo[:limit]
            for i, t, sa, kind, same, dead in todo:
                m = branch(env, cfg, turns, i, t["action"], script, dead)
                s = branch(env, cfg, turns, i, sa, script, dead)
                ra = rendered_script_answer(env, cfg, turns, i, script, dead)
                info["render_mismatch"] += not same_way(ra, sa)
                rows.append({"player": player, "map": stage, "variation": seed, "turn": t["turn"], "kind": kind,
                             "model_action": t["action"], "script_action": sa, "M": m, "S": s,
                             "render_same": same_way(ra, sa)})
    except Exception as e:  # noqa: BLE001 - recorded and reported, never hidden
        info["error"] = f"{type(e).__name__}: {e}"
    return info, rows


def main():
    args = sys.argv[1:]
    games = limit = None
    maps = range(1, 36)
    suffix = ""
    if "--maps" in args:
        j = args.index("--maps"); a, b = map(int, args[j + 1].split("-")); del args[j:j + 2]
        maps, suffix = range(a, b + 1), f"_m{a}-{b}"
    if "--games" in args:
        j = args.index("--games"); games = int(args[j + 1]); del args[j:j + 2]
    if "--limit" in args:
        j = args.index("--limit"); limit = int(args[j + 1]); del args[j:j + 2]
    workers, outdir, players = int(args[0]), Path(args[1]), args[2:]
    outdir.mkdir(parents=True, exist_ok=True)
    for player in players:
        manifest = json.loads(next((ROOT / "results").glob(f"*/sweeps/{LABELS[player]}.json")).read_text())
        logs = {(int(g["stage"]), int(g["seed"])): g["log"] for g in manifest["games"]}
        keys = [(m, v) for m in range(1, 36) for v in (6, 7, 8)]
        missing = [k for k in keys if k not in logs]
        keys = [k for k in keys if k[0] in maps]
        assert not missing, f"{player}: base games missing {missing}"
        jobs = [(player, logs[k], k[0], k[1], limit) for k in keys][:games]
        with ProcessPoolExecutor(max_workers=workers) as pool:
            results = list(pool.map(game_job, jobs))
        with open(outdir / f"games_{player}{suffix}.jsonl", "w") as fg, open(outdir / f"branch_{player}{suffix}.jsonl", "w") as fb:
            for info, rows in results:
                fg.write(json.dumps(info) + "\n")
                for r in rows:
                    fb.write(json.dumps(r) + "\n")
        errors = [r[0] for r in results if r[0]["error"]]
        print(player, len(results), "games;", sum(len(r[1]) for r in results), "branched answers;",
              len(errors), "games with errors;",
              "render mismatches", sum(r[0]["render_mismatch"] for r in results),
              "null checks", sum(r[0]["null_checks"] for r in results), "failed", sum(r[0]["null_fail"] for r in results),
              flush=True)
        for e in errors:
            print("  ERROR", e["map"], e["variation"], e["error"], flush=True)


if __name__ == "__main__":
    main()
