"""Every lost life in the rule-change games, replayed as death_whatif.py does, with the rules' own causes kept apart (free;
no model; exploratory, 11 Nov 2026).

    python -I results/2026-11-10-moments/tools/rules_deaths.py WORKERS OUTDIR NAME=LOGDIR [NAME=LOGDIR ...]   # repo root

death_whatif.py's replays and records (real / stay / stay_prev, the killing bullet, its owner, where it was), with
death_whatif's own killer() and died_in(), for games played under a rule (rules_prepare.py writes them to LOGDIR). Each
replay passes the log's rule settings to the engine (replay._reset), so the stand-ins play under the same rule. Added:
  rule_f       in each replay, the frame in which the standing-still rule destroyed the tank (step events 'stillDeaths'),
               or None; 'by_rule' when that is the frame the tank was lost. Under that rule a stand-in that stands still
               can itself be destroyed by it, which says nothing about the bullets: rules_compare.py keeps those apart.
  still0       the frames the tank had stood still when the fatal answer began (observation 'stillFrames'), and before
               the answer before it ('still_prev0').
  bullets0     bullets left when the fatal answer began (limited bullets).
Writes OUTDIR/death_whatif_<NAME>.jsonl (death_report.classify reads the same fields).
"""
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "python"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from attack_frames import trim  # noqa: E402
from death_whatif import DEAD, STAY, died_in, killer, me_of  # noqa: E402


def run(env, cfg, turns, i, actions):
    """duel_whatif.run, also returning the frame the standing-still rule destroyed the tank (or None) and the player's
    standing-still count and bullets left at the start."""
    from battle_city_bench.llm.replay import _reset
    from battle_city_bench.llm.seats import same_state, state_of
    obs = _reset(env, cfg, cfg["decision_ticks"])
    for t in turns[:i]:
        obs, *_ = env.step(t["action"])
    if i and "after" in turns[i - 1] and not same_state(turns[i - 1]["after"], state_of(obs)):
        raise RuntimeError(f"turn {turns[i]['turn']}: replay out of step with the log")
    start = trim(obs)
    p0 = obs["players"][0]
    frames, rule_f, n = [], None, 0
    for action in actions:
        ended = False
        for f in range(1, cfg["decision_ticks"] + 1):
            obs, _, term, trunc, info = env.step(action if f == 1 else None, ticks=1)
            frames.append(trim(obs))
            n += 1
            if rule_f is None and info["events"][0].get("stillDeaths", 0):
                rule_f = n
            if term or trunc:
                ended = True
                break
        if ended:
            break
    return start, frames, rule_f, p0.get("stillFrames"), p0.get("bulletsLeft")


def game_job(args):
    player, path = args
    from battle_city_bench import BattleCityEnv
    recs = [json.loads(line) for line in open(path)]
    cfg, turns = recs[0], [r for r in recs if r["type"] == "turn"]
    deaths = [i for i, t in enumerate(turns) if DEAD in (t.get("outcome") or "")]
    rows = []
    if not deaths:
        return rows
    with BattleCityEnv() as env:
        for i in deaths:
            row = {"player": player, "map": int(cfg["stage"]), "variation": int(cfg["seed"]), "turn": turns[i]["turn"],
                   "i": i, "action": turns[i]["action"], "prev_action": turns[i - 1]["action"] if i else None,
                   "prompt_version": cfg.get("prompt_version"), "outcome": (turns[i].get("outcome") or "")[:200]}
            start, frames, rule_f, still0, bullets0 = run(env, cfg, turns, i, [turns[i]["action"]])
            row["real"] = killer(start, frames)
            row["real"]["rule_f"] = rule_f
            row["real"]["by_rule"] = rule_f is not None and rule_f == row["real"]["died_f"]
            row["still0"], row["bullets0"] = still0, bullets0
            row["check"] = row["real"]["died_f"] is not None
            start, frames, rule_f, _, _ = run(env, cfg, turns, i, [STAY, STAY])
            f = died_in(start, frames)
            row["stay"] = {"died_f": f, "died_now": f is not None and f <= cfg["decision_ticks"], "died_1s": f is not None,
                           "rule_f": rule_f, "by_rule": rule_f is not None and rule_f == f}
            if i:
                start, frames, rule_f, still_prev0, _ = run(env, cfg, turns, i - 1, [STAY, STAY])
                f = died_in(start, frames)
                row["stay_prev"] = {"died_f": f, "died": f is not None, "on_field": me_of(start) is not None,
                                    "rule_f": rule_f, "by_rule": rule_f is not None and rule_f == f}
                row["still_prev0"] = still_prev0
            rows.append(row)
    return rows


def main(workers, outdir, specs):
    Path(outdir).mkdir(parents=True, exist_ok=True)
    for spec in specs:
        player, logdir = spec.split("=", 1)
        paths = sorted(Path(logdir).glob("*.jsonl"))
        with ProcessPoolExecutor(max_workers=workers) as pool:
            results = list(pool.map(game_job, [(player, p) for p in paths]))
        rows = [r for rs in results for r in rs]
        with open(Path(outdir) / f"death_whatif_{player}.jsonl", "w") as f:
            for r in rows:
                f.write(json.dumps(r) + "\n")
        print(player, len(paths), "games,", len(rows), "lives lost;", sum(not r["check"] for r in rows),
              "failed the check;", sum(r["real"]["by_rule"] for r in rows), "lost to the standing-still rule;",
              sum(r["stay"]["by_rule"] or bool(r.get("stay_prev", {}).get("by_rule")) for r in rows),
              "stand-ins lost to it", flush=True)


if __name__ == "__main__":
    main(int(sys.argv[1]), sys.argv[2], sys.argv[3:])
