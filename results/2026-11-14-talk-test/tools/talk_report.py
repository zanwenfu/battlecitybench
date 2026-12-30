"""The talk test's measures, as fixed in research_notes/talk_test_plan_2026-11-14.md (free; reads game records only).

    python3 -I results/2026-11-14-talk-test/tools/talk_report.py NO_TALK_GLOB TALK_GLOB [OUT]      # repo root

NO_TALK_GLOB and TALK_GLOB match the arms' game records (one per map, variation 6). For each arm, per map:
  team kills, lives lost, won, game seconds   from the summary (both tanks);
  same target   on turns where both teammates go for an enemy (group_text.target), the share where it is the same one,
                and chance (the mean of |O1 & O2| / (|O1| |O2|), O = the enemies a teammate's text offers), as in
                results/2026-11-14-team-fixes/tools/team_more.py;
  friendly fire the turns on which a tank's bullet froze its teammate ("YOUR BULLET HIT YOUR TEAMMATE" in its outcome).
Talk minus no talk is paired by map; intervals: the maps resampled, 10,000 draws, seed 1.
Also: the talk arm's messages, and the route check (no-talk arm against the Messages API team games of
results/2026-11-02-team on the same maps).

Added after batch 1 (15 Nov; exploratory, not among the measures fixed before the games; the plan's list of changes):
  stays put     the share of answers that keep the tank where it is (move "stop"), counting only answers given while
                the tank is on the field (its YOU line does not say DESTROYED), with the paired difference;
  the route check's wins.
Written after batch 1 (the plan's measure 5, last part, planned before the games; its word matches were written after
reading batch 1's messages): claims. For each enemy E a tank's text offers it, whether the tank goes for E, split by what
the messages it is shown (the last 3 turns) said: the teammate claimed E ("I'll take E"), handed E over ("you take E"),
nothing, or the tank itself claimed E. An association, not a cause: a tank tends to claim the enemies near it.
Added after batch 1, before any game of batch 2 was read (exploratory; maps 13-35 test them out of sample):
  gap between the tanks   per game, the gap between the two tanks' stays-put shares;
  from the eagle          on turns with both tanks on the field, the nearer and the farther tank's distance from the eagle
                          (the larger of the row and column gaps, in cells), averaged over the game;
  maps needed             how many maps (one game an arm) it takes to detect 1 or 2 team kills a game, from the spread
                          of the paired differences (normal approximation, two-sided 5%, 80% power).
"""
import glob
import importlib.util
import json
import random
import re
import statistics
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
spec = importlib.util.spec_from_file_location("group_text", ROOT / "results/2026-11-14-group-additions/tools/group_text.py")
GT = importlib.util.module_from_spec(spec)
spec.loader.exec_module(GT)
API_TEAMS = ROOT / "results/2026-11-02-team/team-analysis.jsonl"
CLAIM = re.compile(r"\b(I.ll take|you take|I take|I.ll cover|you cover|your side|my side|left side|right side|I.ll guard|you guard)", re.I)
WARN = re.compile(r"\b(watch out|careful|sidestep|step out|move out|facing you|at you|lined up on you)", re.I)
HELP = re.compile(r"\b(help|can you|could you|need you)", re.I)
YOU_LINE = re.compile(r"^YOU \(P[12]\): (.*)$", re.M)
# The plan's measure 5, last part (written 15 Nov after batch 1, from how the messages are phrased; crude word matches):
# a tank claims enemy E ("I'll take B", "I'm going for D") or hands it to its teammate ("you take B").
MINE = re.compile(r"\b(?:I'll|I will|I'm going to|I am going to|I'm|I am|I)\s+(?:take|taking|shoot|shooting|hit|hitting|go for|"
                  r"going for|hunt|hunting|handle|handling|get|getting|on|target|targeting|engage|engaging|kill)\s+(?:enemy\s+)?([A-T])\b")
YOURS = re.compile(r"\b[Yy]ou\s+(?:take|shoot|hit|go for|hunt|handle|get|target|engage|kill|keep)\s+(?:enemy\s+)?([A-T])\b")
SHOWN_TURNS = 3  # TEAM TALK shows the last 6 messages: the last 3 turns of both tanks
POS = re.compile(r"^YOU \(P[12]\): row ([\d.]+), col ([\d.]+)", re.M)
EAGLE = re.compile(r"^EAGLE: row ([\d.]+), col ([\d.]+)", re.M)


def from_eagle(prompt):
    """The tank's distance from the eagle in cells (the larger of the row and column gaps), or None off the field."""
    y, e = POS.search(prompt or ""), EAGLE.search(prompt or "")
    if not (y and e):
        return None
    return max(abs(float(y.group(1)) - float(e.group(1))), abs(float(y.group(2)) - float(e.group(2))))


def on_field(prompt):
    m = YOU_LINE.search(prompt or "")
    return bool(m) and not m.group(1).startswith("DESTROYED")


def offered(text):
    out = set()
    for _, t in GT.lof(text).items():
        if m := GT.LOF_ENEMY.match(t):
            out.add(m.group(1))
    for line in GT.section(text, "WHERE TO SHOOT FROM"):
        if m := GT.SPOT.match(line):
            out.add(m.group(1))
    return out


def game(path):
    recs = [json.loads(x) for x in open(path)]
    config = recs[0]
    s = next(r for r in recs if r["type"] == "summary")
    turns = [r for r in recs if r["type"] == "turn"]
    mate = s.get("p2") or {}
    g = {"map": int(config["stage"]), "talk": bool(config.get("talk")), "result": s["result"],
         "kills": sum(s["kills"].values()) + sum((mate.get("kills") or {}).values()),
         "lives": s["deaths"] + (mate.get("deaths") or 0), "won": s["result"] == "won", "seconds": s["game_seconds"],
         "both": 0, "same": 0, "chance": 0.0, "ff": 0, "messages": [], "answers": 0, "unusable": 0, "field": 0, "still": 0,
         "claims": {k: [0, 0] for k in ("teammate claimed it", "teammate handed it over", "no claim", "I claimed it")},
         "tank_field": [0, 0], "tank_still": [0, 0], "near": [], "far": []}
    for i, t in enumerate(turns):
        # Claims: for each enemy a tank's text offers it, did the tank go for it, given what the shown messages said?
        for slot in (0, 1):
            me = t if slot == 0 else t["p2"]
            off = offered(me.get("prompt"))
            if not off:
                continue
            tgt = GT.target(me.get("prompt"), me.get("decision"))
            said = {"mate": set(), "handed": set(), "me": set()}
            for j in range(max(0, i - SHOWN_TURNS), i):
                mate_msg = (turns[j]["p2"] if slot == 0 else turns[j]).get("message") or ""
                my_msg = (turns[j] if slot == 0 else turns[j]["p2"]).get("message") or ""
                said["mate"] |= set(MINE.findall(mate_msg))
                said["handed"] |= set(YOURS.findall(mate_msg))
                said["me"] |= set(MINE.findall(my_msg))
            for e in off:
                k = ("teammate claimed it" if e in said["mate"] else "teammate handed it over" if e in said["handed"]
                     else "no claim")
                g["claims"][k][0] += 1
                g["claims"][k][1] += tgt == e
                if e in said["me"]:
                    g["claims"]["I claimed it"][0] += 1
                    g["claims"]["I claimed it"][1] += tgt == e
    for t in turns:
        d = [from_eagle(t.get("prompt")), from_eagle(t["p2"].get("prompt"))]
        if None not in d:
            g["near"].append(min(d))
            g["far"].append(max(d))
        for k, part in enumerate((t, t["p2"])):
            if on_field(part.get("prompt")):
                g["tank_field"][k] += 1
                g["tank_still"][k] += (part.get("decision") or {}).get("move") == "stop"
        parts = [t, t["p2"]]
        p1, d1, p2, d2 = t.get("prompt"), t.get("decision"), t["p2"].get("prompt"), t["p2"].get("decision")
        t1, t2 = GT.target(p1, d1), GT.target(p2, d2)
        if t1 and t2:
            o1, o2 = offered(p1), offered(p2)
            g["both"] += 1
            g["same"] += t1 == t2
            g["chance"] += len(o1 & o2) / (len(o1) * len(o2)) if o1 and o2 else 0.0
        for part in parts:
            g["answers"] += 1
            g["unusable"] += bool((part.get("decision") or {}).get("error"))
            g["ff"] += "YOUR BULLET HIT YOUR TEAMMATE" in (part.get("outcome") or "")
            if on_field(part.get("prompt")):
                g["field"] += 1
                g["still"] += (part.get("decision") or {}).get("move") == "stop"
            if part.get("message"):
                g["messages"].append(part["message"])
    return g


def boot(maps, fn, n=10_000):
    rnd = random.Random(1)
    xs = sorted(v for v in (fn([maps[rnd.randrange(len(maps))] for _ in maps]) for _ in range(n)) if v is not None)
    return xs[int(0.025 * len(xs))], xs[int(0.975 * len(xs)) - 1]


def same_minus_chance(gs):
    both = sum(g["both"] for g in gs)
    return None if not both else 100 * (sum(g["same"] for g in gs) - sum(g["chance"] for g in gs)) / both


def main(no_talk_glob, talk_glob, out=None):
    A = {g["map"]: g for g in map(game, sorted(glob.glob(no_talk_glob)))}
    B = {g["map"]: g for g in map(game, sorted(glob.glob(talk_glob)))}
    assert all(not g["talk"] for g in A.values()) and all(g["talk"] for g in B.values()), "an arm holds the other arm's games"
    maps = sorted(set(A) & set(B))
    L = [f"The talk test: maps {', '.join(map(str, maps))} (variation 6); {len(maps)} pairs. Intervals: maps resampled.", ""]
    L.append(f"{'arm':10}{'games':>6}{'won':>5}{'kills':>8}{'lives':>8}{'seconds':>9}{'same target':>13}{'chance':>8}"
             f"{'above chance':>14}{'friendly hits':>15}{'answers':>9}{'unusable':>10}{'stays put':>11}")
    for name, arm in (("no talk", A), ("talk", B)):
        gs = [arm[m] for m in maps]
        both = sum(g["both"] for g in gs)
        L.append(f"{name:10}{len(gs):>6}{sum(g['won'] for g in gs):>5}{statistics.mean(g['kills'] for g in gs):>8.2f}"
                 f"{statistics.mean(g['lives'] for g in gs):>8.2f}{statistics.mean(g['seconds'] for g in gs):>9.1f}"
                 f"{(100 * sum(g['same'] for g in gs) / both if both else float('nan')):>12.1f}%"
                 f"{(100 * sum(g['chance'] for g in gs) / both if both else float('nan')):>7.1f}%"
                 f"{(same_minus_chance(gs) if both else float('nan')):>+13.1f} {sum(g['ff'] for g in gs) / len(gs):>14.2f}"
                 f"{sum(g['answers'] for g in gs):>9}{sum(g['unusable'] for g in gs):>10}"
                 f"{100 * sum(g['still'] for g in gs) / max(1, sum(g['field'] for g in gs)):>10.1f}%")
    pairs = [(A[m], B[m]) for m in maps]
    L += ["", "Talk minus no talk, paired by map (95%):"]
    for label, key in (("team kills a game", "kills"), ("lives lost a game", "lives"), ("game seconds", "seconds"),
                       ("friendly hits a game", "ff"), ("wins (share of games)", "won")):
        diff = lambda ps, k=key: statistics.mean(float(b[k]) - float(a[k]) for a, b in ps)  # noqa: E731
        lo, hi = boot(pairs, diff)
        L.append(f"  {label:24}{diff(pairs):+8.2f}   ({lo:+.2f} to {hi:+.2f})")
    def same_diff(ps):
        a, b = same_minus_chance([p[0] for p in ps]), same_minus_chance([p[1] for p in ps])
        return None if a is None or b is None else b - a
    lo, hi = boot(pairs, same_diff)
    L.append(f"  {'same target above chance':24}{same_diff(pairs):+8.1f}   ({lo:+.1f} to {hi:+.1f}) points")
    share = lambda g: 100 * g["still"] / g["field"] if g["field"] else 0.0  # noqa: E731
    still_diff = lambda ps: statistics.mean(share(b) - share(a) for a, b in ps)  # noqa: E731
    lo, hi = boot(pairs, still_diff)
    L.append(f"  {'stays put (added)':24}{still_diff(pairs):+8.1f}   ({lo:+.1f} to {hi:+.1f}) points, the share of answers "
             f"on the field; exploratory, added after batch 1")
    def tank_gap(g):
        s = [100 * g["tank_still"][k] / g["tank_field"][k] for k in (0, 1) if g["tank_field"][k]]
        return abs(s[0] - s[1]) if len(s) == 2 else 0.0
    for label, fn, unit in (("gap between the tanks", tank_gap, "points of staying put, the tank that stays put more minus the other"),
                            ("nearer tank from eagle", lambda g: statistics.mean(g["near"]) if g["near"] else 0.0,
                             "cells, turns with both tanks on the field"),
                            ("farther tank from eagle", lambda g: statistics.mean(g["far"]) if g["far"] else 0.0, "cells")):
        diff = lambda ps, fn=fn: statistics.mean(fn(b) - fn(a) for a, b in ps)  # noqa: E731
        lo, hi = boot(pairs, diff)
        L.append(f"  {label + ' (added)':24}{diff(pairs):+8.1f}   ({lo:+.1f} to {hi:+.1f}) {unit}; no talk "
                 f"{statistics.mean(fn(a) for a, _ in pairs):.1f}, talk {statistics.mean(fn(b) for _, b in pairs):.1f}")
    # Added 15 Nov before batch 2 was read: how many maps (one game an arm) it takes to detect a difference in team kills,
    # from the spread of the paired differences (normal approximation; two-sided 5%, 80% power).
    sd = statistics.stdev(b["kills"] - a["kills"] for a, b in pairs) if len(pairs) > 1 else float("nan")
    L.append(f"  maps needed (added): the paired differences in team kills spread {sd:.2f} (SD); to detect 1 kill a game takes about "
             f"{((1.96 + 0.84) * sd / 1) ** 2:.0f} maps, 2 kills about {((1.96 + 0.84) * sd / 2) ** 2:.0f} (80% power, two-sided 5%)")
    msgs = [m for m_ in maps for m in B[m_]["messages"]]
    answers = sum(B[m]["answers"] for m in maps)
    if msgs:
        L += ["", f"Messages (talk arm): {len(msgs)} in {answers} answers ({100 * len(msgs) / answers:.0f}%), median "
              f"{statistics.median(len(m) for m in msgs):.0f} characters; claim or assign a side or target {sum(bool(CLAIM.search(m)) for m in msgs)}, "
              f"warn the teammate {sum(bool(WARN.search(m)) for m in msgs)}, mention the eagle {sum('eagle' in m.lower() for m in msgs)}, "
              f"ask for help {sum(bool(HELP.search(m)) for m in msgs)} (crude word counts)."]
        L += ["", "Claims (the plan's measure 5, last part; crude word matches, written after batch 1): when a tank's text offers "
              "it enemy E, how often it goes for E, by what the messages it is shown (the last 3 turns) said about E:"]
        rate = lambda gs, k: (100 * sum(g["claims"][k][1] for g in gs) / sum(g["claims"][k][0] for g in gs)  # noqa: E731
                              if sum(g["claims"][k][0] for g in gs) else None)
        talk_games = [B[m] for m in maps]
        for k in ("no claim", "teammate claimed it", "teammate handed it over", "I claimed it"):
            n = sum(g["claims"][k][0] for g in talk_games)
            r = rate(talk_games, k)
            line = f"  {k:24} {n:>5} cases, goes for E {r:.1f}%" if r is not None else f"  {k:24} {n:>5} cases"
            if k != "no claim" and r is not None:
                lo, hi = boot(talk_games, lambda gs, k=k: None if rate(gs, k) is None or rate(gs, "no claim") is None
                              else rate(gs, k) - rate(gs, "no claim"))
                line += f"; minus no claim {r - rate(talk_games, 'no claim'):+.1f} points ({lo:+.1f} to {hi:+.1f})"
            L.append(line)
        L.append(f"  (no-talk arm, for reference: goes for an offered enemy {rate([A[m] for m in maps], 'no claim'):.1f}% of the time)")
    if API_TEAMS.exists():
        api, api_won = {}, {}
        for line in open(API_TEAMS):
            r = json.loads(line)
            if r.get("label") == "team-haiku" and int(r.get("seed", 6)) == 6:
                api[int(r["stage"])] = sum(r["kills"])
                api_won[int(r["stage"])] = r["result"] == "won"
        both = [m for m in maps if m in api]
        if both:
            ps = [(api[m], A[m]["kills"]) for m in both]
            d = lambda xs: statistics.mean(b - a for a, b in xs)  # noqa: E731
            lo, hi = boot(ps, d)
            L += ["", f"Route check: no-talk arm (subscription) minus the API team games, team kills on {len(both)} maps: "
                  f"{d(ps):+.2f} ({lo:+.2f} to {hi:+.2f}). Wins (added after batch 1): {sum(A[m]['won'] for m in both)} of "
                  f"{len(both)} through the subscription, {sum(api_won[m] for m in both)} of {len(both)} through the API."]
    L += ["", "Per map (kills / lives; no talk | talk):"] + [
        f"  map {m:>2}: {A[m]['kills']:>2} / {A[m]['lives']} {A[m]['result']:>6} | {B[m]['kills']:>2} / {B[m]['lives']} {B[m]['result']:>6}"
        for m in maps]
    text = "\n".join(L) + "\n"
    if out:
        Path(out).write_text(text)
    print(text)


if __name__ == "__main__":
    main(*sys.argv[1:4])
