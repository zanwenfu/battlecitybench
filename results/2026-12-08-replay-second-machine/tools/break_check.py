"""Broken on purpose (plan section 5.4, with Amendment 2), for the games of ONE code: each item is the first log of
one family-kind pair, and, when that log has no turn, the pair's first log with a turn (plan_pass.py breaks).
Adapted from results/2026-11-08-replay-newer/tools/break_check.py.

For each log: replay it twice as logged (the two whole-state hashes must agree), then break it:
- bullet: one bullet more at the start, for logs with a bullet limit (always judged);
- then the first change in this order that changes the game (the chain):
  1. fire: turn off the fire press of the latest answer that fired before the last answer, P1's, going back one answer
     at a time, 20 presses at most;
  2. (Amendment 2) the same for each other player in slot order (P2, P3, ...), when no press of P1 changed the game:
     an arena game's P1 may never fire (seen in a one-against-two game of the full package);
  3. variation: the variation moved by one in the config;
  4. (Amendment 2) map: the map moved by one (map 35 to 34). A game with no turn is only its opening state, which does
     not depend on the variation, and an arena game without enemies does not use it (both seen in the laptop dry run
     of 8 Dec: the variation move left the hash the same and the checkpoint check passed).
  A change "did nothing" when the hash stays the same AND the checkpoint check finds no difference AND the replay has no
  error; it is listed and the next change is tried. A change after which the hash stays the same while the checkpoint
  check or the replay does find a difference is a miss of the hash: it is judged, not caught, and fails criterion 6.
A break is caught when the whole-state hash differs from the plain one. Each row also says whether the checkpoint check
alone caught it, and the first step where the game differs. Each log's row says where the chain ended (chain_end),
how many answers fired and how many fire presses were tried; a chain that ended at the variation or the map is "no
effective fire found" (plan 5.4), which break.md and compare.md report.

    A2_CODE_PY=... BATTLE_CITY_SERVER=... python3 -I break_check.py ITEMS.jsonl OUT.jsonl TMPDIR RUN
Free: no model, no key.
"""
import json, os, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import a2common as A  # noqa: E402
from full_state import Hashing, replay_one  # noqa: E402

MAX_PRESSES = 20
N_MAPS = 35   # the game's maps are "1" to "35" (battle-city/src/stages)
Hashing.each = True


def action_of(rec, slot):
    acts = rec.get("actions")
    if acts:
        return acts[slot] if slot < len(acts) else None
    return rec.get("action") if slot == 0 else None


def answers(recs, slot=0):
    """One player's answers in log order, as (record, its action dict or None, description)."""
    cfg = recs[0]
    if cfg.get("mode") == "realtime":
        return [(r, r.get("action"), f"key change at frame {r['tick']}") for r in recs
                if r.get("type") == "input" and r.get("player", 0) == slot]
    kind = "step" if cfg.get("arena") else "turn"
    return [(r, action_of(r, slot), f"turn {r.get('turn')}") for r in recs if r.get("type") == kind]


def n_slots(cfg):
    return max(1, len(cfg.get("players") or []))


def run(recs, tmp):
    p = os.path.join(tmp, "changed.jsonl")
    Path(p).write_text("".join(json.dumps(r) + "\n" for r in recs), encoding="utf-8")
    try:
        return replay_one(p)
    finally:
        os.unlink(p)


def first_diff(a, b):
    for i, (x, y) in enumerate(zip(a, b)):
        if x != y:
            return i + 1
    return None if len(a) == len(b) else min(len(a), len(b)) + 1


def judged(kind, what, plain, broken, **extra):
    return {"break": kind, "change": what, "caught": "digest" in broken and broken["digest"] != plain["digest"],
            "checkpoint_check_caught": bool(broken.get("problems_n")) or "error" in broken,
            "first_diff_step": first_diff(plain.get("step_hashes", []), broken.get("step_hashes", [])),
            "error": broken.get("error"), **extra}


def did_nothing(res, plain):
    return "error" not in res and not res.get("problems_n") and res.get("digest") == plain.get("digest")


def check(item, tmp):
    recs = [json.loads(x) for x in Path(item["path"]).read_text(encoding="utf-8").splitlines() if x.strip()]
    a, b = replay_one(item["path"]), replay_one(item["path"])
    row = {k: item[k] for k in ("where", "source", "member", "family", "kind", "code")}
    row.update(steps=a.get("steps"), plain_error=a.get("error") or b.get("error"),
               same_twice="digest" in a and a.get("digest") == b.get("digest") and a["step_hashes"] == b["step_hashes"])
    breaks, nothing = [], []
    cfg = recs[0]
    if cfg.get("ammo") is not None and (not isinstance(cfg["ammo"], int) or isinstance(cfg["ammo"], bool)):
        breaks.append({"break": "bullet", "caught": False, "error": f"ammo is {cfg['ammo']!r}, not a number"})
    elif cfg.get("ammo") is not None:
        cfg["ammo"] += 1
        breaks.append(judged("bullet", f"bullets {cfg['ammo'] - 1} -> {cfg['ammo']}", a, run(recs, tmp)))
        cfg["ammo"] -= 1

    def tried(kind, what, res):
        """True when this change ends the chain: it changed the game (judged), or the hash missed a difference."""
        if did_nothing(res, a):
            nothing.append(f"{kind}: {what}")
            return False
        breaks.append(judged(kind, what, a, res, changes_that_did_nothing=len(nothing)))
        return True

    done = False
    fired_answers = fire_tried = 0
    for slot in range(n_slots(cfg)):   # 1-2: fire presses, P1's first (Amendment 2: then the other players')
        ans = answers(recs, slot)
        fired = [(r, act, d) for r, act, d in ans[:-1] if isinstance(act, dict) and act.get("fire")]
        fired_answers += len(fired)
        for r, act, d in reversed(fired[-MAX_PRESSES:]):   # 20 at most for each player
            orig, act["fire"] = act["fire"], False
            res = run(recs, tmp)
            act["fire"] = orig
            fire_tried += 1
            if tried("fire", f"P{slot + 1}'s fire press off at {d} (of {len(ans)} answers)", res):
                done = True
                break
        if done:
            break
    if not done:   # 3: the variation
        cfg["seed"] = cfg.get("seed", 0) + 1
        done = tried("variation", f"variation {cfg['seed'] - 1} -> {cfg['seed']}", run(recs, tmp))
        cfg["seed"] -= 1
    if not done:   # 4 (Amendment 2): the map
        st = cfg["stage"]
        n = int(st)
        m = n + 1 if n < N_MAPS else n - 1
        cfg["stage"] = type(st)(m)
        done = tried("map", f"map {n} -> {m}", run(recs, tmp))
        cfg["stage"] = st
    if not done:
        breaks.append({"break": "none", "change": "no change in the chain changed the game", "caught": False})
    # Plan 5.4: a log where no fire press changed the game is reported as "no effective fire found" (break.md and
    # compare.md count these); fired_answers 0 means no answer fired before the last, so there was no press to try.
    chain_end = next((x["break"] for x in reversed(breaks) if x["break"] != "bullet"), "none")
    row.update(breaks=breaks, all_caught=bool(breaks) and all(x["caught"] for x in breaks), did_nothing=nothing[:25],
               did_nothing_n=len(nothing), chain_end=chain_end, no_effective_fire=chain_end != "fire",
               fired_answers=fired_answers, fire_presses_tried=fire_tried)
    return row


if __name__ == "__main__":
    items, out, tmp, run_name = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
    os.makedirs(tmp, exist_ok=True)
    with open(out, "a") as f:
        for line in open(items):
            if not line.strip():
                continue
            item = json.loads(line)
            try:
                row = check(item, tmp)
            except Exception as e:  # noqa: BLE001 -- a failed check is a row, and it fails criterion 6
                row = {k: item[k] for k in ("where", "source", "member", "family", "kind", "code")}
                row.update(error=f"{type(e).__name__}: {str(e)[:300]}", all_caught=False, same_twice=False, breaks=[])
            row["run"] = run_name
            f.write(A.withheld(json.dumps(row)) + "\n")   # on the laptop, no name ever reaches a row
            f.flush()
            print(f"{row['family']} | {row['kind']}: same twice {row['same_twice']}, "
                  f"{[(x['break'], x['caught']) for x in row['breaks']]}", flush=True)
