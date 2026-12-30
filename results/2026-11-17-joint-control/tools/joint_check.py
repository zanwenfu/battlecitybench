"""Check every game of a one-Haiku batch (prompt 1.2-joint) on the cluster: replay, the rules as built, the model,
errors and retries, unusable answers, each tank's action against its own order in the answer, the logged text against
the two tanks' turn texts, usage (17 Nov 2026; free). Copy it into the cluster workspace's python/ folder and run it on a
compute node (it replays every game with the engine):

    srun -p PARTITION -c 2 --mem 4G -t 25 $PY joint_check.py joint-a < /dev/null      # joint-a = the batch's folder under runs/
"""
import collections
import glob
import json
import statistics
import sys

from battle_city_bench.llm.claude import parse_joint_reply
from battle_city_bench.llm.prompt import JOINT_PART_HEADS, JOINT_TURN_END, PLAN_LINE, build_rules_joint, to_env_action
from battle_city_bench.llm.replay import verify_log

batch = sys.argv[1]
total = collections.Counter()
for f in sorted(glob.glob(f"../runs/{batch}/*.jsonl"), key=lambda p: (int(p.split("seed")[1].split(".")[0]),
                                                                      int(p.split("stage")[1].split("_")[0]))):
    records = [json.loads(line) for line in open(f)]
    config, turns = records[0], [r for r in records if r["type"] == "turn"]
    summary = next(r for r in records if r["type"] == "summary")
    problems = verify_log(f)
    rules_ok = config.get("system") == build_rules_joint(30) and "p2_system" not in config
    decisions = [t["decision"] for t in turns]
    models = sorted({d.get("model") for d in decisions})
    unusable = sum(1 for d in decisions if d.get("error"))
    retries = sum(d.get("retries", 0) or 0 for d in decisions)
    # each tank's action is its own order in the answer; P2's part repeats the answer and adds no usage of its own
    mismatched = text_bad = p2_extra = 0
    plans = []
    for t in turns:
        p2 = t["p2"]
        p2_extra += ("prompt" in p2) or bool(p2["decision"].get("usage")) or p2["decision"]["raw"] != t["decision"]["raw"]
        text = t.get("prompt") or ""
        text_bad += not (text.startswith(JOINT_PART_HEADS[0] + "\n") and text.count("\n\n" + JOINT_PART_HEADS[1] + "\n") == 1
                         and text.count(PLAN_LINE) == 1 and text.endswith(JOINT_TURN_END)
                         and text.count("YOU (P1):") == 1 and text.count("YOU (P2):") == 1)
        if t["decision"].get("error"):
            mismatched += t["actions"] != [{"move": "stop", "fire": False}, {"move": "stop", "fire": False}]
            continue
        plan, o1, o2 = parse_joint_reply(t["decision"]["raw"])
        plans.append(plan)
        mismatched += t["actions"] != [to_env_action(*o1), to_env_action(*o2)]
    use = [d.get("usage") or {} for d in decisions]
    read = [u.get("input_tokens", 0) + u.get("cache_read_input_tokens", 0) + u.get("cache_creation_input_tokens", 0) for u in use]
    cached = sum(u.get("cache_read_input_tokens", 0) for u in use)
    written = [u.get("output_tokens", 0) for u in use]
    mate = summary.get("p2") or {}
    print(f"map {int(config['stage']):>2} var {config['seed']} | ver {config.get('prompt_version')} joint {config.get('joint')} "
          f"| prov {config.get('provider')} | rules ok {rules_ok} | replay problems {len(problems)} | turns {len(turns)} "
          f"| models {models} | unusable {unusable} | retries {retries} | orders mismatched {mismatched} | text bad {text_bad} "
          f"| P2 part extra {p2_extra}")
    print(f"     result {summary['result']} | kills P1 {sum(summary['kills'].values())} P2 {sum((mate.get('kills') or {}).values())} "
          f"| deaths {summary['deaths']}+{mate.get('deaths')} | calls {summary['turns']} (P2 {mate.get('turns')}) "
          f"| read med {statistics.median(read) if read else 0:.0f} cached {100 * cached / max(1, sum(read)):.0f}% "
          f"| written med {statistics.median(written) if written else 0:.0f} max {max(written) if written else 0} "
          f"| plan len med {statistics.median(map(len, plans)) if plans else 0:.0f}")
    if problems:
        print("     PROBLEMS:", problems[:3])
    total["games"] += 1
    for key, value in (("replay_problems", len(problems)), ("rules_bad", not rules_ok), ("unusable", unusable),
                       ("calls", len(turns)), ("retries", retries), ("orders_mismatched", mismatched),
                       ("text_bad", text_bad), ("p2_extra", p2_extra), ("other_model", models != ["claude-haiku-5-5"])):
        total[key] += value
print(dict(total))
