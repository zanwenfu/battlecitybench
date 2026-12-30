"""Part C(b) of research_notes/group_additions_plan_2026-11-14.md: every friendly-fire freeze in the team games,
traced to the answer that fired the bullet (free; no model; exact replay, one frame at a time).

    python -I results/2026-11-14-group-additions/tools/ff_trace.py OUT_JSONL WORKERS SCRIPT_TEAM_LOGS_DIR   # repo root

Games: Haiku x2 and Jev x2 (runs/), and the careful-script pair (SCRIPT_TEAM_LOGS_DIR); 35 each. Each game is replayed
from its log; the replay is checked against the logged state after every answer. A freeze is a player tank whose
frozen counter rises (only a teammate's bullet freezes a player tank). Its bullet: the teammate's bullet ('player'
side, fired by the teammate's tank) that vanished in that frame nearest the frozen tank. The bullet's first frame on
the field gives the answer that fired it; what the shooter's LINES OF FIRE said that way at the start of that answer:
  warned        the first hit that way is YOUR TEAMMATE;
  behind brick  brick first, and behind it YOUR TEAMMATE;
  not named     anything else (the teammate drove into the line later, or was elsewhere).
One JSON line per freeze, and one per game with its freeze count and the replay check.
"""
import glob
import json
import re
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "python"))
LOF_LINE = re.compile(r"^\s+(up|down|left|right)\s+-> (.*)$")


def lof(text):
    i = (text or "").find("\nLINES OF FIRE")
    out = {}
    if i >= 0:
        for line in text[i + 1:].split("\n\n")[0].split("\n")[1:]:
            if m := LOF_LINE.match(line):
                out[m.group(1)] = m.group(2)
    return out


def kind(text):
    if text.startswith("YOUR TEAMMATE"):
        return "warned"
    if "behind it YOUR TEAMMATE" in text:
        return "behind brick"
    return "not named"


def job(args):
    label, path = args
    from battle_city_bench import BattleCityEnv
    from battle_city_bench.llm.replay import _reset
    from battle_city_bench.llm.seats import same_state, state_of
    recs = [json.loads(x) for x in open(path)]
    cfg, turns = recs[0], [r for r in recs if r["type"] == "turn"]
    ticks = cfg["decision_ticks"]
    first_seen = {}   # bullet id -> (answer index, shooter player index)
    events, ok = [], True
    with BattleCityEnv() as env:
        obs = _reset(env, cfg, ticks)
        players = lambda o: {t["id"]: t for t in o["tanks"] if t["side"] == "player"}  # noqa: E731
        for i, t in enumerate(turns):
            for f in range(ticks):
                before = obs
                obs, _, term, trunc, info = env.step(t["actions"] if f == 0 else [None, None], ticks=1)
                pb = players(before)
                for b in obs["bullets"]:
                    if b["side"] == "player" and b["id"] not in first_seen:
                        owner = players(obs).get(b["tankId"]) or pb.get(b["tankId"])
                        first_seen[b["id"]] = (i, owner.get("player") if owner else None)
                pa = players(obs)
                for tid, tank in pa.items():
                    prev = pb.get(tid)
                    if tank["frozen"] > 0 and (prev is None or tank["frozen"] > prev["frozen"]):
                        me = tank["player"]
                        now = {b["id"] for b in obs["bullets"]}
                        cands = [b for b in before["bullets"] if b["side"] == "player" and b["id"] not in now
                                 and first_seen.get(b["id"], (None, None))[1] == 1 - me]
                        cands.sort(key=lambda b: abs(b["x"] - tank["x"]) + abs(b["y"] - tank["y"]))
                        ev = {"label": label, "map": int(cfg["stage"]), "turn": t["turn"], "frozen": me, "found": bool(cands)}
                        if cands:
                            b = cands[0]
                            j, shooter = first_seen[b["id"]]
                            st = turns[j] if shooter == 0 else turns[j]["p2"]
                            text = lof(st.get("prompt")).get(b["direction"], "")
                            d = st.get("decision") or {}
                            ev.update(shot_turn=turns[j]["turn"], answers_before=i - j, direction=b["direction"],
                                      said=text[:120], kind=kind(text), move=d.get("move"), fire=d.get("fire"))
                        events.append(ev)
                if term or trunc:
                    break
            if "after" in t and not same_state(t["after"], {k: v for k, v in state_of(obs).items() if k in t["after"]}):
                ok = False
    return label, int(cfg["stage"]), ok, events


def main(out, workers, script_dir):
    sets = {"Haiku x2": sorted(glob.glob(str(ROOT / "runs/*_team-haiku_anthropic-claude-haiku-5-5_turn_stage*_seed6.jsonl"))),
            "Jev x2": sorted(glob.glob(str(ROOT / "runs/*_team-jev_typesafe-jev-1.14.0_turn_stage*_seed6.jsonl"))),
            "script x2": sorted(glob.glob(str(Path(script_dir) / "team-script_none_turn_stage*_seed6.jsonl")))}
    jobs = [(label, f) for label, fs in sets.items() for f in fs]
    with ProcessPoolExecutor(max_workers=workers) as pool:
        results = list(pool.map(job, jobs))
    with open(out, "w") as fo:
        for label, stage, ok, events in results:
            fo.write(json.dumps({"label": label, "map": stage, "game": True, "replay_ok": ok, "freezes": len(events)}) + "\n")
            for e in events:
                fo.write(json.dumps(e) + "\n")
    for label in sets:
        rs = [r for r in results if r[0] == label]
        ev = [e for r in rs for e in r[3]]
        found = [e for e in ev if e["found"]]
        k = {x: sum(e["kind"] == x for e in found) for x in ("warned", "behind brick", "not named")}
        print(f"{label}: {len(rs)} games, replay ok {sum(r[2] for r in rs)}; freezes {len(ev)} ({len(ev) / len(rs):.2f} a game), "
              f"bullet found {len(found)}; warned {k['warned']}, behind brick {k['behind brick']}, not named {k['not named']}", flush=True)


if __name__ == "__main__":
    main(sys.argv[1], int(sys.argv[2]), sys.argv[3])
