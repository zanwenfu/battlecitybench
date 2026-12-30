"""Tables for the duel diagnosis, from diagnose.py's and prefix.py's output. Writes tables.md and summary.json.
Usage, from the repository root:
  python results/2026-11-04-duel-diagnosis/tools/analyse.py DIAG.jsonl PREFIX.jsonl OUTDIR LOGDIR"""
from __future__ import annotations

import collections
import json
import re
import statistics as st
import sys
from pathlib import Path

TURN = {"up": "down", "down": "up", "left": "right", "right": "left", "stop": "stop"}
NAMES = {"sol": "gpt-6.1-sol", "opus": "Opus", "luna": "gpt-6-luna", "haiku": "Haiku", "jev": "Jev"}
ORDER = ["sol", "opus", "luna", "haiku", "jev"]
EAGLE_LINE = "Your line of fire reaches THE OPPONENT'S EAGLE"

rows = [json.loads(line) for line in open(sys.argv[1])]
prefix = {r["log"]: r for r in map(json.loads, open(sys.argv[2]))}
out = Path(sys.argv[3])
logdir = Path(sys.argv[4])
lines: list[str] = []
p = lines.append
summary: dict = {}


def pair(r: dict) -> str:
    a, b = sorted((r["p1"], r["p2"]), key=ORDER.index)
    return f"{NAMES[a]} - {NAMES[b]}"


PAIRS = sorted({pair(r) for r in rows}, key=lambda s: [ORDER.index(k) for k in ORDER if NAMES[k] in s.split(" - ")])
decided = [r for r in rows if r["result"] in ("p1", "p2")]


def first_false(flags: list[bool]) -> int | None:
    return next((i + 1 for i, f in enumerate(flags) if not f), None)


for r in rows:
    r["k_answer"] = first_false(r["answer_mirror"])
    r["k_position"] = first_false(r["position_mirror"])
    r["winner"] = r["p1"] if r["result"] == "p1" else r["p2"] if r["result"] == "p2" else None


def q(v: list[float]) -> str:
    v = sorted(v)
    if not v:
        return "-"
    qs = st.quantiles(v, n=4) if len(v) > 1 else [v[0]] * 3
    return f"{st.median(v):g} ({qs[0]:g}-{qs[2]:g})"


def pct(a: int, b: int) -> str:
    return f"{a} ({100 * a / b:.0f}%)" if b else "0"


# --- 0. endings -------------------------------------------------------------------------------------------------
end = collections.Counter()
for r in rows:
    e = r["eagles"] or {}
    if r["result"] == "draw":
        end["draw: both eagles hit in the same frame" if e.get("p1") and e.get("p2") else "draw: other"] += 1
    elif r["result"] == "timeout":
        end["time limit"] += 1
    else:
        loser = "p2" if r["result"] == "p1" else "p1"
        end["eagle hit" if e.get(loser) else "out of lives"] += 1
secs = [r["game_seconds"] for r in rows]
p(f"## 0. How the {len(rows)} games ended\n")
p("| Ending | Games |\n|---|---|")
for k, v in end.most_common():
    p(f"| {k} | {v} |")
p(f"\nGame length, seconds: median (quartiles) {q(secs)}; within 10 s {pct(sum(s <= 10 for s in secs), len(secs))}; "
  f"within 20 s (before the first power-up pair) {pct(sum(s < 20 for s in secs), len(secs))}. Answers per player: "
  f"{q([r['turns'] for r in rows])}.\n")
summary["endings"] = dict(end)
summary["seconds"] = {"median": st.median(secs), "within_10": sum(s <= 10 for s in secs),
                      "within_20": sum(s < 20 for s in secs), "games": len(secs)}

# --- 1. divergence ----------------------------------------------------------------------------------------------
p("## 1. Where the two sides stop being mirror images\n")
p("Turn numbers (1 = the first answer). *Answers*: the two answers are not mirror images (move or facing not turned "
  "180 degrees, or fire or distance not the same). *State*: after that turn the game state is not a mirror image "
  "(tanks, facing, bullets, cooldowns, terrain, eagles, lives; the hints worked out from it are left out). "
  "*Positions*: the two tanks' positions are not mirror images (the reviewer's measure).\n")
p("| Pairing | Games | Answers: median (quartiles) | State | Positions | State differs at turn 1 |")
p("|---|---|---|---|---|---|")
summary["divergence"] = {}
for name in ["All", *PAIRS]:
    rs = rows if name == "All" else [r for r in rows if pair(r) == name]
    ka = [r["k_answer"] for r in rs if r["k_answer"]]
    ks = [r["k"] for r in rs if r["k"]]
    kp = [r["k_position"] for r in rs if r["k_position"]]
    p(f"| {name} | {len(rs)} | {q(ka)} | {q(ks)} | {q(kp)} | {pct(sum(k == 1 for k in ks), len(rs))} |")
    summary["divergence"][name] = {"games": len(rs), "answer_median": st.median(ka) if ka else None,
                                   "state_median": st.median(ks) if ks else None,
                                   "position_median": st.median(kp) if kp else None}
never = [r for r in rows if r["k"] is None]
p(f"\n{len(never)} games never leave a mirror state: all {collections.Counter(r['result'] for r in never)} "
  "(both tanks did the same thing to the end). Every decided game has a first difference.\n")

# --- 2. from the first difference to the end ---------------------------------------------------------------------
p("## 2. From the first difference to the end (decided games)\n")
p("Answers from the first difference to the end, counting the answer at the difference (1 = the game ended during "
  "that same answer).\n")
p("| Measured from | Decided games | Answers to the end: median (quartiles) | Seconds | Within 1 answer | 2 | 3 |")
p("|---|---|---|---|---|---|---|")
summary["to_end"] = {}
for label, key in (("First state difference", "k"), ("First position difference", "k_position")):
    rs = [r for r in decided if r[key]]
    left = [r["turns"] - r[key] + 1 for r in rs]
    tick0 = {r["log"]: 37 + 30 * (r[key] - 1) for r in rs}  # turn n starts at frame 37 + 30 (n - 1)
    sec = [round((r["end_tick"] - tick0[r["log"]]) / 60, 2) for r in rs]
    p(f"| {label} | {len(rs)} | {q(left)} | {q(sec)} | {pct(sum(x <= 1 for x in left), len(rs))} | "
      f"{pct(sum(x <= 2 for x in left), len(rs))} | {pct(sum(x <= 3 for x in left), len(rs))} |")
    summary["to_end"][label] = {"games": len(rs), "median_answers": st.median(left),
                                "within": [sum(x <= n for x in left) for n in (1, 2, 3)]}
assert all(r["k_tick"] == 37 + 30 * (r["k"] - 1) for r in rows if r["k"]), "turns do not start where expected"

# --- 3. counterfactuals -------------------------------------------------------------------------------------------
p("\n## 3. Single-answer counterfactuals at the first difference\n")
p("(a) The loser plays the winner's answer at the first difference (turned to its side); (b) the winner plays the "
  "loser's. Every other answer of both sides is replayed as logged (open loop: later answers were chosen for the game "
  "as it really went). *Unresolved*: the game was still on when the logged answers ran out, so the original result did "
  "not happen in the time the game really lasted.\n")
p("| Pairing | Decided | (a) same winner | (a) draw | (a) reversed | (a) unresolved | (b) same winner | (b) draw | "
  "(b) reversed | (b) unresolved | Answers after the difference |")
p("|---|---|---|---|---|---|---|---|---|---|---|")
summary["counterfactual"] = {}
for name in ["All", *PAIRS]:
    rs = decided if name == "All" else [r for r in decided if pair(r) == name]
    cells = []
    counts = {}
    for cf in ("loser_copies_winner", "winner_copies_loser"):
        c = collections.Counter()
        for r in rs:
            new = r["counterfactual"][cf]["result"]
            c["same" if new == r["result"] else new if new in ("draw", "timeout", "unresolved") else "reversed"] += 1
        c["draw"] += c.pop("timeout", 0)
        counts[cf] = dict(c)
        cells += [str(c["same"]), str(c["draw"]), str(c["reversed"]), str(c["unresolved"])]
    after = [r["turns"] - r["k"] for r in rs]
    p(f"| {name} | {len(rs)} | " + " | ".join(cells) + f" | {q(after)} |")
    summary["counterfactual"][name] = counts

# --- 3b. how many answers decided it --------------------------------------------------------------------------------
p("\n## 3b. How many answers decided the game\n")
p("The loser copies the winner's answers (turned) from the first difference on, for j answers, then plays its own "
  "logged answers again. j\\* is the smallest j for which the winner no longer wins in the logged time (a draw, a "
  "reversal, or still on when the answers run out). j\\* = 1: the first different answer decided it, as in the "
  "reviewer's map-2 case. Copying every remaining answer must never give either side a win if the rules are fair.\n")
jstar, allcopy = {}, collections.Counter()
for r in decided:
    pr = prefix[r["log"]]
    outs = pr["outcomes"]
    allcopy[outs[-1]["result"]] += 1
    jstar[r["log"]] = next((o["j"] for o in outs if o["result"] != r["result"]), None)
p(f"Check, copying every remaining answer: {dict(allcopy)} of {len(decided)} decided games, never a win for either "
  "side (unresolved: the two mirrored shots or tanks block each other and the game goes on).\n")
assert not set(allcopy) & {"p1", "p2"}, allcopy
p("| Pairing | Decided | j* = 1 | 2 | 3 | 4-5 | 6-10 | over 10 | j*: median | Remaining answers: median |")
p("|---|---|---|---|---|---|---|---|---|---|")
summary["jstar"] = {}
for name in ["All", *PAIRS]:
    rs = decided if name == "All" else [r for r in decided if pair(r) == name]
    js = [jstar[r["log"]] for r in rs]
    bins = [sum(j == 1 for j in js), sum(j == 2 for j in js), sum(j == 3 for j in js), sum(4 <= j <= 5 for j in js),
            sum(6 <= j <= 10 for j in js), sum(j > 10 for j in js)]
    p(f"| {name} | {len(rs)} | " + " | ".join(pct(b, len(rs)) for b in bins) +
      f" | {st.median(js):g} | {st.median(r['turns'] - r['k'] + 1 for r in rs):g} |")
    summary["jstar"][name] = {"games": len(rs), "bins": bins, "median": st.median(js)}
rel = [jstar[r["log"]] / (r["turns"] - r["k"] + 1) for r in decided]
p(f"\nj\\* as a share of the answers from the first difference to the end: median {st.median(rel):.2f}; j\\* is the "
  f"whole remainder (the loser had to copy every answer) in {sum(x == 1 for x in rel)} games.\n")

# --- 4. habits -----------------------------------------------------------------------------------------------------


def own(a: dict, slot: int) -> dict:
    if slot == 0:
        return a
    b = dict(a)
    b["move"] = TURN[a["move"]]
    if "face" in a:
        b["face"] = TURN[a["face"]]
    return b


def kind(a: dict) -> str:
    if a["move"] == "stop":
        return ("turns" if "face" in a else "stands") + (" and fires" if a["fire"] else ", holds fire")
    return "drives" + (" and fires" if a["fire"] else ", holds fire")


def contrast(w: dict, l: dict) -> str:
    """What differed between the winner's and the loser's answer at the first difference."""
    if w["fire"] != l["fire"] and w["move"] == l["move"] and w.get("distance") == l.get("distance") \
            and w.get("face") == l.get("face"):
        return "only fire: the winner fired" if w["fire"] else "only fire: the loser fired"
    if (w["move"] == "stop") != (l["move"] == "stop"):
        return "one stood or turned in place, the other drove"
    if w["move"] != l["move"]:
        return "drove different ways" if w["move"] != "stop" else "turned to face different ways"
    if w.get("distance") != l.get("distance"):
        return "same way, different distance"
    if w.get("face") != l.get("face"):
        return "different end facing"
    return "fire and something else"


p("## 4. What the two sides did differently at the first difference (decided games)\n")
con = collections.Counter()
by_pair_con = collections.defaultdict(collections.Counter)
for r in decided:
    w = 0 if r["result"] == "p1" else 1
    aw, al = own(r["k_actions"][w], w), own(r["k_actions"][1 - w], 1 - w)
    c = contrast(aw, al)
    con[c] += 1
    by_pair_con[pair(r)][c] += 1
p("| Difference | Games |\n|---|---|")
for k, v in con.most_common():
    p(f"| {k} | {v} |")
at_line = [r for r in decided if EAGLE_LINE in (r["k_prompt"] or "")]
p(f"\nAt the first difference, RIGHT NOW already said the tank's line of fire reached the opponent's eagle in "
  f"{len(at_line)} of {len(decided)} decided games. What the winner and the loser answered there:\n")
c = collections.Counter()
for r in at_line:
    w = 0 if r["result"] == "p1" else 1
    c[(kind(own(r["k_actions"][w], w)), kind(own(r["k_actions"][1 - w], 1 - w)))] += 1
p("| Winner's answer | Loser's answer | Games |\n|---|---|---|")
for (a, b), v in c.most_common():
    p(f"| {a} | {b} | {v} |")
p("")
summary["at_eagle_line"] = {" | ".join(k): v for k, v in c.items()}
summary["contrast"] = dict(con)

p("### 4a. Each model's answer at the first difference, in games it won and lost\n")
p("Its own answer at the first difference (from its side of the map), across all its decided games.\n")
kinds = ["drives and fires", "drives, holds fire", "stands and fires", "turns and fires", "turns, holds fire",
         "stands, holds fire"]
p("| Model | Outcome | Games | " + " | ".join(kinds) + " |")
p("|---|---|---|" + "---|" * len(kinds))
summary["habits"] = {}
for m in ORDER:
    for outcome in ("won", "lost"):
        c = collections.Counter()
        for r in decided:
            for slot, me in enumerate((r["p1"], r["p2"])):
                if me != m or (r["winner"] == m) != (outcome == "won"):
                    continue
                c[kind(own(r["k_actions"][slot], slot))] += 1
        n = sum(c.values())
        p(f"| {NAMES[m]} | {outcome} | {n} | " + " | ".join(pct(c[k], n) for k in kinds) + " |")
        summary["habits"][f"{m} {outcome}"] = dict(c)

# Sol against Opus in detail.
so = [r for r in decided if {r["p1"], r["p2"]} == {"sol", "opus"}]
p(f"\n### 4b. gpt-6.1-sol against Opus: the {len(so)} decided games\n")
c = collections.Counter()
for r in so:
    w = 0 if r["result"] == "p1" else 1
    aw, al = own(r["k_actions"][w], w), own(r["k_actions"][1 - w], 1 - w)
    c[(NAMES[r["winner"]], kind(aw), kind(al), contrast(aw, al))] += 1
p("| Winner | Winner's answer | Loser's answer | Difference | Games |\n|---|---|---|---|---|")
for (wn, a, b, d), v in c.most_common():
    p(f"| {wn} | {a} | {b} | {d} | {v} |")
js = collections.Counter((NAMES[r["winner"]], "1" if jstar[r["log"]] == 1 else "2-3" if jstar[r["log"]] <= 3 else "4+")
                         for r in so)
p(f"\nj\\* in these games (winner, j\\*): {dict(sorted(js.items()))}.\n")
summary["sol_opus"] = {" | ".join(k): v for k, v in c.items()}

# Every answer given while RIGHT NOW said the line of fire reaches the opponent's eagle.
p("### 4c. What each model does when RIGHT NOW says its line of fire reaches the opponent's eagle\n")
p("Every answer of the 700 games given with that line in the prompt (\"... THE OPPONENT'S EAGLE: fire\" or \"face X "
  "and fire\"; often through brick layers that take several shots). The hint's own wording is to stand (or turn) and "
  "fire.\n")
LINE = re.compile(r"Your line of fire reaches THE OPPONENT'S EAGLE: ([^\n]*)")
hint = collections.defaultdict(collections.Counter)
style = collections.defaultdict(collections.Counter)
for r in rows:
    for t in map(json.loads, (logdir / r["log"]).read_text().splitlines()):
        if t["type"] != "turn":
            continue
        for slot, part in ((0, t), (1, t["p2"])):
            me, d = (r["p1"], r["p2"])[slot], part["decision"]
            mv = d["move"]
            k = ("stands" if mv == "stop" else "turns" if mv.startswith("face_") else "drives") + \
                (" and fires" if d["fire"] else ", holds fire")
            style[me][k] += 1
            if LINE.search(part["prompt"]):
                hint[me][k] += 1
cols = ["stands and fires", "turns and fires", "drives and fires", "drives, holds fire", "stands, holds fire",
        "turns, holds fire"]
p("| Model | Answers with the line | " + " | ".join(cols) + " | All answers: share standing or turning in place |")
p("|---|---|" + "---|" * len(cols) + "---|")
summary["eagle_line"] = {}
for m in ORDER:
    c, n = hint[m], sum(hint[m].values())
    a = style[m]
    still = sum(v for k, v in a.items() if not k.startswith("drives"))
    p(f"| {NAMES[m]} | {n} | " + " | ".join(pct(c[k], n) for k in cols) + f" | {pct(still, sum(a.values()))} |")
    summary["eagle_line"][m] = dict(c)
p("")

# --- 5. map-pairing agreement -------------------------------------------------------------------------------------
p("## 5. Do the two side-swapped games of a map and pairing agree?\n")
cells = collections.defaultdict(list)
for r in rows:
    cells[(pair(r), r["stage"])].append(r)
agree = collections.Counter()
per = collections.defaultdict(collections.Counter)
for (pr_, st_), rs in cells.items():
    if len(rs) != 2:
        agree["only one game (the other stopped by a spend cap)"] += 1
        per[pr_]["one game"] += 1
        continue
    ws = [r["winner"] for r in rs]
    k = "a draw in at least one" if None in ws else "same winner" if ws[0] == ws[1] else "split (each side won once)"
    agree[k] += 1
    per[pr_][k] += 1
p("| Pairing | Same winner | Split | A draw in at least one | Only one game |\n|---|---|---|---|---|")
for name in ["All", *PAIRS]:
    c = agree if name == "All" else per[name]
    p(f"| {name} | {c['same winner']} | {c['split (each side won once)']} | {c['a draw in at least one']} | "
      f"{c['only one game (the other stopped by a spend cap)'] + c['one game']} |")
split_side = collections.Counter()
for (pr_, st_), rs in cells.items():
    if len(rs) == 2 and None not in [r["winner"] for r in rs] and rs[0]["winner"] != rs[1]["winner"]:
        split_side[rs[0]["result"]] += 1  # in a split pairing both games went to the same side
p(f"\nIn every split pairing the same side won both games: {dict(split_side)} (P1 = the first player listed).\n")
summary["agreement"] = dict(agree)

# --- per game ----------------------------------------------------------------------------------------------------
import csv  # noqa: E402

with open(out / "per_game.csv", "w", newline="") as f:
    wr = csv.writer(f)
    wr.writerow(["log", "sweep", "map", "p1", "p2", "result", "game_seconds", "answers", "end_frame",
                 "first_answer_difference", "first_position_difference", "first_state_difference",
                 "p1_action_at_difference", "p2_action_at_difference", "a_loser_copies_winner", "a_frame",
                 "b_winner_copies_loser", "b_frame", "jstar", "copying_j_answers"])
    for r in rows:
        cf = r["counterfactual"]
        pr = prefix.get(r["log"])
        wr.writerow([r["log"], r["sweep"], r["stage"], r["p1"], r["p2"], r["result"], r["game_seconds"], r["turns"],
                     r["end_tick"], r["k_answer"], r["k_position"], r["k"],
                     json.dumps(r["k_actions"][0]) if r["k_actions"] else "",
                     json.dumps(r["k_actions"][1]) if r["k_actions"] else "",
                     cf.get("loser_copies_winner", {}).get("result", ""), cf.get("loser_copies_winner", {}).get("tick", ""),
                     cf.get("winner_copies_loser", {}).get("result", ""), cf.get("winner_copies_loser", {}).get("tick", ""),
                     jstar.get(r["log"], ""), " ".join(o["result"] for o in pr["outcomes"]) if pr else ""])
# j = 1 of prefix.py is diagnose.py's counterfactual (a): the two must agree.
assert all(prefix[r["log"]]["outcomes"][0]["result"] == r["counterfactual"]["loser_copies_winner"]["result"]
           for r in decided)

(out / "tables.md").write_text("\n".join(lines) + "\n")
(out / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")
print("\n".join(lines))
