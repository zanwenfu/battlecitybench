"""Each duel of the sweeps named on the command line (after the output file): who won and how; for an eagle hit, whose bullet hit it (own goal?); deaths; and how many turns the two
tanks faced each other with clear shots (a standoff), overall and in the last minute."""
import glob, json, sys
from collections import Counter
from battle_city_bench import BattleCityEnv
from battle_city_bench.llm.prompt import my_tank
from battle_city_bench.llm.replay import _reset

def facing(view):
    me, them = my_tank(view, 0), my_tank(view, 1)
    if me is None or them is None:
        return False
    mine = me["sight"][me["direction"]]
    return mine["kind"] == "bot" and mine["bricks"] == 0 and them["aim"]["kind"] == "bot" and them["aim"]["bricks"] == 0

rows = []
paths = [(label, p) for label in sys.argv[2:] for p in sorted(glob.glob(f"../runs/*_{label}_*_vs_*.jsonl"))]
for run, path in paths:
    recs = [json.loads(l) for l in open(path)]
    cfg, summ = recs[0], recs[-1]
    turns = [r for r in recs if r["type"] == "turn"]
    label = "self" if "-self" in run else "cross"
    p1, p2 = path.split(f"_{run}_")[1].split("_stage")[0].split("_vs_")
    stage = path.split("_stage")[1].split("_")[0]
    face = []
    how = "timeout"
    with BattleCityEnv() as env:
        obs = _reset(env, cfg, cfg["decision_ticks"])
        for t in turns[:-1]:
            face.append(facing(obs["views"][0]))
            obs, *_ = env.step(t["actions"])
        face.append(facing(obs["views"][0]))
        for f in range(cfg["decision_ticks"]):
            before = obs
            obs, _, term, trunc, info = env.step(turns[-1]["actions"] if f == 0 else [None, None], ticks=1)
            if term or trunc:
                if info["result"] in ("p1", "p2", "draw"):
                    gone = {b["id"]: b for b in before["views"][0]["bullets"]}
                    for b in obs["views"][0]["bullets"]:
                        gone.pop(b["id"], None)
                    hit = [s for s, e in (("P1", obs["eagle"]), ("P2", obs["topEagle"])) if e["broken"]]
                    owners = sorted({"P1" if b["owner"] == 0 else "P2" for b in gone.values()})
                    if not hit:
                        how = "lives"
                    elif len(owners) == 1 and owners[0] in hit:
                        how = f"OWN GOAL by {owners[0]}"
                    elif len(owners) == 1:
                        how = f"{owners[0]} hit {hit[0]}'s eagle"
                    else:
                        how = f"eagle {hit} with bullets of {owners}"
                break
    last = face[-120:]
    rows.append(dict(run=run, label=label, stage=stage, p1=p1, p2=p2, result=summ["result"], how=how, secs=summ["game_seconds"],
                     deaths=(summ["deaths"], summ["p2"]["deaths"]), face=sum(face), turns=len(face),
                     face_last=sum(last), last=len(last)))
    r = rows[-1]
    print(f"{label:5} map {stage:>2} {p1:>5} v {p2:<5} {r['result']:7} {how:22} {r['secs']:6.1f}s deaths {r['deaths']} "
          f"face-to-face {r['face']}/{r['turns']} turns (last minute {r['face_last']}/{r['last']})", flush=True)
print(Counter(r["how"].split(" by ")[0] if r["how"].startswith("OWN") else ("eagle" if "eagle" in r["how"] else r["how"]) for r in rows))
json.dump(rows, open(sys.argv[1], "w"), indent=1)
