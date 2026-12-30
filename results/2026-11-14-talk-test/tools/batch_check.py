"""Check every game of a talk-test batch on the cluster: replay, the rules as built, the model, errors, retries,
    messages and TEAM TALK, usage (15 Nov 2026; free). Copy it into the cluster workspace's python/ folder and run it there
on a compute node (it replays every game with the engine):

    srun -p PARTITION -c 2 --mem 4G -t 25 $PY batch_check.py b1 < /dev/null      # b1 = the batch's folder under runs/
"""
import collections, glob, json, statistics, sys
from battle_city_bench.llm.replay import verify_log
from battle_city_bench.llm.prompt import build_rules, build_rules_talk, TALK_MAX_CHARS

batch = sys.argv[1]
tot = collections.Counter()
for f in sorted(glob.glob(f"../runs/{batch}/*.jsonl"), key=lambda p: ("talk-" in p.split("_")[1], int(p.split("stage")[1].split("_")[0]))):
    recs = [json.loads(l) for l in open(f)]
    c = recs[0]; turns = [r for r in recs if r["type"] == "turn"]; s = next(r for r in recs if r["type"] == "summary")
    talk = bool(c.get("talk"))
    want = (build_rules_talk(30, 0), build_rules_talk(30, 1)) if talk else (build_rules(30, two_players=True, slot=0), build_rules(30, two_players=True, slot=1))
    parts = [t for t in turns] + [t["p2"] for t in turns]
    decs = [p.get("decision") or {} for p in parts]
    msgs = [p.get("message") for p in parts if p.get("message")]
    tt = sum("TEAM TALK" in (t.get("prompt") or "") for t in turns) + sum("TEAM TALK" in (t["p2"].get("prompt") or "") for t in turns)
    use = [d.get("usage") or {} for d in decs]
    inp = [u.get("input_tokens", 0) + u.get("cache_read_input_tokens", 0) + u.get("cache_creation_input_tokens", 0) for u in use]
    cached = sum(u.get("cache_read_input_tokens", 0) for u in use)
    outt = [u.get("output_tokens", 0) for u in use]
    probs = verify_log(f)
    mate = s.get("p2") or {}
    print(f"{'TALK   ' if talk else 'NO TALK'} map {int(c['stage']):>2} | ver {c.get('prompt_version')} | prov {c.get('provider')}/{(c.get('p2') or {}).get('provider')} "
          f"| rules ok {(c.get('system'), c.get('p2_system')) == want} | replay problems {len(probs)} | turns {len(turns)} "
          f"| models {sorted({d.get('model') for d in decs})} | errors {sum(1 for d in decs if d.get('error'))} | retries {sum(d.get('retries', 0) or 0 for d in decs)}")
    print(f"     result {s['result']} | kills P1 {sum(s['kills'].values())} P2 {sum((mate.get('kills') or {}).values())} | deaths {s['deaths']}+{mate.get('deaths')} "
          f"| msgs {len(msgs)}/{len(parts)} TEAM-TALK prompts {tt} | msg len med {statistics.median(map(len, msgs)) if msgs else 0} max {max(map(len, msgs)) if msgs else 0} "
          f"at cap {sum(len(m) >= TALK_MAX_CHARS for m in msgs)} | in tok med {statistics.median(inp):.0f} cached {100*cached/max(1,sum(inp)):.0f}% | out tok med {statistics.median(outt):.0f} max {max(outt)}")
    if probs:
        print("     PROBLEMS:", probs[:3])
    tot["games"] += 1; tot["probs"] += len(probs); tot["errors"] += sum(1 for d in decs if d.get("error")); tot["retries"] += sum(d.get("retries", 0) or 0 for d in decs)
    tot["rules_bad"] += (c.get("system"), c.get("p2_system")) != want
    tot["talk_mismatch"] += (bool(msgs) != talk) or ((tt > 0) != talk)
print(dict(tot))
