"""The free-for-all and one-against-two games traced like the base games: every kill to the shot that made it, every
lost life to what the turn text had said, every answer to what the text showed (free; no model; 12 Nov 2026).

    python3 -I results/2026-11-12-heldout/tools/arena_trace.py OUTFILE                 # the 35 + 54 counted games
    python3 -I results/2026-11-12-heldout/tools/arena_trace.py OUTFILE --dir DIR       # every *.jsonl in DIR (practice)

The counted games are those of results/2026-11-06-new-rules/tools/tables.py: prompt arena-1, 0.5 s a turn (30 frames).
Each game is replayed exactly from its log (every step checked against the logged state after it). The steps in which
a tank is destroyed, and the four before each (a bullet crosses the whole map in under four), are run one frame at a
time. In those frames: every bullet as it first appears (its owner, the step and frame, its direction, and where
every other tank was, in its path or not), and every tank destroyed (the engine's per-frame events give the victim and
the killer; the killing bullet is the killer's bullet that vanished nearest the victim, within 28 px).

Sorting, fixed before any counted game was traced (research_notes/heldout_plan_2026-11-12.md). It is section 15's of
results/2026-11-10-moments, with tank numbers in place of enemy letters.
A kill, set against the killer's turn text at the start of the answer that fired the bullet:
  shown      the victim was in the bullet's path when it was fired, and LINES OF FIRE named that tank as the first hit
             that way;
  offered    in the path when fired, and the answer drove to the spot WHERE TO SHOOT FROM listed for that tank (the same
             way, within half a cell) and the listed facing is the way the bullet flew;
  own line   in the path when fired, neither shown nor offered;
  led        on the field but not in the path when fired (it drove into the bullet);
  appeared   not on the field when the bullet was fired (it reappeared into the path);
  no shot    no bullet found, or the bullet was fired more than four steps earlier; no text: the killer was not asked
             for the answer that fired (it reappeared during that turn).
  hinted = shown + offered; other = own line + led + appeared.
A lost life, set against the victim's turn text at the start of the answer during which it was destroyed:
  warned      DANGER named the killer (facing you with a clear shot, or its bullet coming at you);
  named line  not warned, and DRIVING named the killer's line: 'you are IN enemy K's line of fire now', or 'DANGER
              after X cells: enemy K's line' on the way the answer drove, and the answer drove at least X cells;
  not flagged neither (the killer turned, drove or appeared after the text); no text: the victim was not asked.
  flagged = warned + named line.
An answer: 'shown' if LINES OF FIRE names an enemy as the first hit in any direction; an 'empty-line shot' if it fires
in place (stop, or face_X) along a line whose first hit LINES OF FIRE gives as the map edge or steel.
Writes one JSON line per game: names, teams, per-player answer counts, kills, lost lives, and the check of the traced
counts against the game's own summary.

First run (the code as committed with the plan): 17 of the 1,010 kills had no killer, all of them two tanks destroying
each other at point blank in the same frame; outputs/arena_trace_first_run.jsonl and arena_report_first_run.txt keep
that run. The killer of such a kill is now found (see game loop); nothing in the sorting changed.
"""
import json
import re
import sys
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "python"))
R = ROOT / "results"
NEAR_PX, BACK = 28, 4
DIRS = ("up", "down", "left", "right")
LOF = re.compile(r"^\s+(up|down|left|right)\s+-> (.*)$")
SPOT = re.compile(r"^\s+Enemy (\d+) \(.*?\): drive (up|down|left|right) ([0-9.]+) cells to (?:row|col) [0-9.]+, "
                  r"then face (up|down|left|right)")
DRV = re.compile(r"^\s+(up|down|left|right)\s+-> (?:blocked right in front of you|([0-9.]+) cells free)(.*)$")
YOU = re.compile(r"^YOU \(tank \d+\): row [0-9.]+, col [0-9.]+, facing (\w+)", re.M)


def sources(directory=None):
    """(name, text) of every counted arena log, or of every log in a practice directory."""
    if directory:
        for p in sorted(Path(directory).glob("*.jsonl")):
            yield p.name, p.read_text()
        return
    for p in sorted((R / "2026-11-06-new-rules/logs-paid-sample").glob("*.jsonl")):
        yield p.name, p.read_text()
    with tarfile.open(R / "2026-11-09-full-package/logs/full-results.tar.xz") as tar:
        for m in sorted(tar.getmembers(), key=lambda m: m.name):
            if m.name.endswith(".jsonl") and ("-ffa_" in m.name or "-r1_" in m.name):
                yield m.name.rsplit("/", 1)[-1], tar.extractfile(m).read().decode()


def block(p, head):
    if head not in p:
        return []
    return [ln for ln in p.split(head, 1)[1].split("\n\n", 1)[0].split("\n")[1:] if ln.strip()]


def parse(p):
    """What the sorting needs from a turn text."""
    lof = {}
    for ln in block(p, "\nLINES OF FIRE ("):
        m = LOF.match(ln)
        if m:
            what = m[2]
            e = re.match(r"enemy (\d+)", what)
            kind = "enemy" if e else re.split(r" at | \(", what)[0].replace("the ", "").strip()
            lof[m[1]] = [kind, int(e[1]) if e else None]
    spots = [[int(m[1]), m[2], float(m[3]), m[4]] for m in (SPOT.match(ln) for ln in block(p, "\nWHERE TO SHOOT FROM (")) if m]
    drv = {}
    for ln in block(p, "\nDRIVING ("):
        m = DRV.match(ln)
        if m:
            rest = m[3] or ""
            drv[m[1]] = {"free": float(m[2]) if m[2] else 0.0,
                         "in": [int(x) for x in re.findall(r"you are IN enemy (\d+)'s line of fire now", rest)],
                         "after": [(float(a), int(b)) for a, b in re.findall(r"DANGER after ([0-9.]+) cells: enemy (\d+)'s line", rest)]
                         + [(float(a), int(b)) for b, a in re.findall(r"then enemy (\d+)'s after ([0-9.]+) cells", rest)]}
    dng = [int(x) for ln in block(p, "\nDANGER:")
           for x in re.findall(r"Enemy (\d+)(?: is facing you with a clear shot|'s bullet is coming at you)", ln)]
    y = YOU.search(p)
    return {"lof": lof, "spots": spots, "drv": drv, "dng": dng, "face": y[1] if y else None}


def in_path(b, t):
    bx, by, d = b["x"] + 1.5, b["y"] + 1.5, b["direction"]
    if d in ("up", "down"):
        if not (t["x"] - 1.5 < bx < t["x"] + 16 + 1.5):
            return False
        return t["y"] < by if d == "up" else t["y"] + 16 > by
    if not (t["y"] - 1.5 < by < t["y"] + 16 + 1.5):
        return False
    return t["x"] < bx if d == "left" else t["x"] + 16 > bx


def kill_kind(k, text, decision):
    if k.get("fired") != "found":
        return "no shot"
    if text is None:
        return "no text"
    if not k["on_field_at_fire"]:
        return "appeared"
    if not k["in_path_at_fire"]:
        return "led"
    n = k["victim"] + 1
    lof = text["lof"].get(k["dir"])
    if lof and lof[0] == "enemy" and lof[1] == n:
        return "shown"
    mv, cells = decision.get("move"), decision.get("cells")
    for num, way, dist, face in text["spots"]:
        if num == n and face == k["dir"] and way == mv and cells is not None and abs(cells - dist) <= 0.5:
            return "offered"
    return "own line"


def death_kind(d, text, decision):
    if text is None:
        return "no text"
    if d["killer"] is None:
        return "not flagged"
    n = d["killer"] + 1
    if n in text["dng"]:
        return "warned"
    if any(n in v["in"] for v in text["drv"].values()):
        return "named line"
    mv, cells = decision.get("move"), decision.get("cells")
    v = text["drv"].get(mv)
    if v:
        gone = min(cells if cells is not None else 2.8, 2.8, v["free"])
        if any(num == n and gone >= x - 0.05 for x, num in v["after"]):
            return "named line"
    return "not flagged"


def in_place_dir(text, decision):
    mv = decision.get("move") or ""
    if mv == "stop":
        return text["face"]
    return mv[5:] if mv.startswith("face_") else None


def trace(name, raw):
    from battle_city_bench import BattleCityEnv
    from battle_city_bench.llm.replay import _reset
    from battle_city_bench.llm.seats import same_state, state_of
    recs = [json.loads(line) for line in raw.splitlines() if line.strip()]
    cfg, summ = recs[0], recs[-1]
    steps = [r for r in recs if r["type"] == "step"]
    asked = {(r["player"], r["turn"]): r for r in recs if r["type"] == "turn"}
    n = len(cfg["seats"])
    kills_after = [s["after"]["kills"] for s in steps]
    kill_step = [i for i, k in enumerate(kills_after) if sum(k) > sum(kills_after[i - 1] if i else [0] * n)]
    need = {j for i in kill_step for j in range(max(0, i - BACK), i + 1)}
    slot_of, born, kills, deaths = {}, {}, [], []
    with BattleCityEnv() as env:
        obs = _reset(env, cfg, cfg["decision_ticks"])
        over = False
        for j, s in enumerate(steps):
            if over:
                raise RuntimeError(f"{name}: the game ended before step {s['turn']}")
            if j in need:
                prev2 = prev = obs
                for f in range(1, cfg["decision_ticks"] + 1):
                    obs, _, term, trunc, info = env.step(s["actions"] if f == 1 else [None] * n, ticks=1)
                    for t in obs["tanks"]:
                        slot_of[t["id"]] = t["player"]
                    for t in prev["tanks"]:
                        slot_of[t["id"]] = t["player"]
                    old = {b["id"] for b in prev["bullets"]}
                    for b in obs["bullets"]:
                        if b["id"] not in old and b["id"] not in born:
                            owner = slot_of.get(b["tankId"])
                            born[b["id"]] = {"j": j, "f": f, "dir": b["direction"], "owner": owner,
                                             "others": {t["player"]: in_path(b, t) for t in obs["tanks"] if t["player"] != owner}}
                    now_b = {b["id"] for b in obs["bullets"]}
                    seen = {b["id"]: b for b in prev2["bullets"]}
                    seen.update({b["id"]: b for b in prev["bullets"]})
                    gone = [b for b in seen.values() if b["id"] not in now_b]
                    ev = info["events"]
                    victims = [v for v in range(n) if ev[v]["deaths"] > 0]
                    killers = [q for q in range(n) if sum(ev[q]["kills"].values()) > 0]
                    for v in victims:
                        vt = next((t for st in (prev, prev2) for t in st["tanks"] if t["player"] == v), None)
                        b = None
                        if vt:
                            cx, cy = vt["x"] + 8, vt["y"] + 8
                            near = [x for x in gone if slot_of.get(x["tankId"]) != v
                                    and abs(x["x"] + 1.5 - cx) + abs(x["y"] + 1.5 - cy) <= NEAR_PX]
                            # Prefer a bullet of a tank the engine credits with a kill in this frame (after the
                            # second run, where 1 of 1,010 kills went to the owner of a nearer bullet that had
                            # hit something else).
                            near = [x for x in near if slot_of.get(x["tankId"]) in killers] or near
                            if near:
                                b = min(near, key=lambda x: abs(x["x"] + 1.5 - cx) + abs(x["y"] + 1.5 - cy))
                        if b:
                            killer = slot_of.get(b["tankId"])
                        elif len(killers) == 1:
                            killer = killers[0]
                        else:
                            # Two tanks destroying each other at point blank in one frame: the killer is the other
                            # tank that scored in this frame and stands next to the victim (added after the first
                            # run, which left 17 of 1,010 kills without a killer; who killed whom is the engine's
                            # fact, the sorting is unchanged).
                            def next_to(q):
                                qt = next((t for st in (obs, prev, prev2) for t in st["tanks"] if t["player"] == q), None)
                                return bool(qt and vt and abs(qt["x"] - vt["x"]) + abs(qt["y"] - vt["y"]) <= 32)
                            cands = [q for q in killers if q != v and next_to(q)]
                            killer = cands[0] if len(cands) == 1 else None
                        k = {"killer": killer, "victim": v, "turn": s["turn"], "f": f, "fired": "none"}
                        bi = born.get(b["id"]) if b else None
                        if b and bi is None:
                            k["fired"] = "earlier"
                        elif bi:
                            k.update(fired="found", fired_turn=steps[bi["j"]]["turn"], dir=bi["dir"],
                                     on_field_at_fire=v in bi["others"], in_path_at_fire=bool(bi["others"].get(v)),
                                     frames_to_kill=(j - bi["j"]) * cfg["decision_ticks"] + f - bi["f"])
                        elif killer is not None:
                            kt = next((t for st in (obs, prev) for t in st["tanks"] if t["player"] == killer), None)
                            if kt and vt and abs(kt["x"] - vt["x"]) + abs(kt["y"] - vt["y"]) <= 32:
                                # Point blank: a bullet fired and hit within one frame never shows in a state.
                                k.update(fired="found", fired_turn=s["turn"], dir=kt["direction"], on_field_at_fire=True,
                                         in_path_at_fire=True, frames_to_kill=0, point_blank=True)
                        kills.append(k)
                    prev2, prev = prev, obs
                    if term or trunc:
                        break
            else:
                obs, _, term, trunc, info = env.step(s["actions"])
            over = term or trunc
            if not same_state(s["after"], state_of(obs)):
                raise RuntimeError(f"{name} step {s['turn']}: replay out of step with the log")
    names, teams = cfg["names"], cfg["arena"]["teams"]
    texts = {}

    def text_of(slot, turn):
        if (slot, turn) not in texts:
            r = asked.get((slot, turn))
            texts[(slot, turn)] = (parse(r["prompt"]), r["decision"]) if r and r.get("prompt") else (None, {})
        return texts[(slot, turn)]

    out_k, out_d = [], []
    for k in kills:
        if k["killer"] is not None and teams[k["killer"]] != teams[k["victim"]]:
            text, dec = text_of(k["killer"], k.get("fired_turn", k["turn"]))
            out_k.append({**k, "kind": kill_kind(k, text, dec), "plan": (dec.get("plan") or "")[:300]})
        text, dec = text_of(k["victim"], k["turn"])
        out_d.append({"victim": k["victim"], "killer": k["killer"], "turn": k["turn"], "kind": death_kind(k, text, dec)})
    by_shot = {}
    for k in out_k:
        by_shot.setdefault((k["killer"], k.get("fired_turn")), []).append(k["kind"])
    answers = [dict(answers=0, fires=0, shown=0, shown_kill=0, empty=0, empty_hit=0, stays=0) for _ in range(n)]
    for (slot, turn), r in asked.items():
        if not r.get("prompt"):
            continue
        text, dec = text_of(slot, turn)
        if text["face"] is None or dec.get("error"):
            continue
        a = answers[slot]
        a["answers"] += 1
        fire = bool(dec.get("fire"))
        a["fires"] += fire
        a["stays"] += (dec.get("move") or "stop") == "stop" or (dec.get("move") or "").startswith("face_")
        kinds = by_shot.get((slot, turn), [])
        if any(v[0] == "enemy" for v in text["lof"].values()):
            a["shown"] += 1
            a["shown_kill"] += "shown" in kinds
        d = in_place_dir(text, dec)
        if fire and d and text["lof"].get(d, [None])[0] in ("map edge", "steel"):
            a["empty"] += 1
            a["empty_hit"] += any(x in ("own line", "led", "appeared") for x in kinds)
    seats = summ["seats"]
    check = {"kills": [sum(1 for k in kills if k["killer"] == i) for i in range(n)] == [s["kills_total"] for s in seats],
             "deaths": [sum(1 for k in kills if k["victim"] == i) for i in range(n)] == [s["deaths_total"] for s in seats]}
    return {"game": name, "rule": cfg["arena_game"], "map": int(cfg["stage"]), "seed": cfg["seed"], "names": names,
            "teams": teams, "seconds": summ.get("game_seconds"), "result": summ.get("result"), "answers": answers,
            "kills": out_k, "deaths": out_d, "check": check,
            "summary_kills": [s["kills_total"] for s in seats], "summary_deaths": [s["deaths_total"] for s in seats]}


def main(outfile, directory=None):
    bad = 0
    with open(outfile, "w") as out:
        for name, raw in sources(directory):
            cfg = json.loads(raw.split("\n", 1)[0])
            if cfg.get("arena_game") not in ("free-for-all", "one-against-two") or cfg.get("decision_ticks") != 30:
                continue
            g = trace(name, raw)
            bad += not (g["check"]["kills"] and g["check"]["deaths"])
            out.write(json.dumps(g) + "\n")
            print(g["rule"], g["map"], name[:44], "kills", sum(g["summary_kills"]), "traced", len(g["kills"]),
                  "lives", sum(g["summary_deaths"]), "traced", len(g["deaths"]), g["check"], flush=True)
    print("games whose traced counts differ from their summary:", bad)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[3] if len(sys.argv) > 3 and sys.argv[2] == "--dir" else None)
