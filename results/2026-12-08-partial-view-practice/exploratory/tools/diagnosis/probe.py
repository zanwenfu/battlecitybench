import json, sys
sys.path.insert(0, "${BCB_REPO}/python")
sys.dont_write_bytecode = True
from battle_city_bench.env import BattleCityEnv
from battle_city_bench.llm.replay import _reset
from battle_city_bench.llm.seats import same_state, state_of
log = sys.argv[1]
recs = [json.loads(l) for l in open(log) if l.strip()]
config = recs[0]; turns = [r for r in recs if r["type"] == "turn"]
with BattleCityEnv(server_path=sys.argv[2]) as env:
    obs = _reset(env, config, config["decision_ticks"])
    for i, r in enumerate(turns):
        if i == 30:
            print("obs keys", list(obs.keys()))
            print("tank sample", obs["tanks"][:2])
            print("bullets", obs["bullets"][:2])
            print("players", [{k: p.get(k) for k in ("lives", "tankId", "state")} for p in obs["players"]])
            print("view keys", list(obs["views"][0].keys()))
            print("view bullets", obs["views"][0]["bullets"][:3])
            print("view info", obs["views"][0]["view"])
        obs, rew, term, trunc, info = env.step(r["actions"])
        assert same_state(r["after"], state_of(obs)), r["turn"]
        if info.get("diag"):
            print("turn", r["turn"], info["diag"], "killed", info.get("killed"))
    print("result", info.get("result"), recs[-1]["result"])
