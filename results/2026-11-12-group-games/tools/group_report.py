"""Every measure of research_notes/group_games_plan_2026-11-12.md (free; reads ladder_play.py's and model_games.py's
output).

    python3 -I results/2026-11-12-group-games/tools/group_report.py LADDER.jsonl MODEL.jsonl > outputs/group_report.txt

Intervals: the maps resampled (12 maps), 10,000 draws, seed 1.
"""
import collections
import json
import math
import random
import re
import sys

NEAR = 64.0
LADDER = [json.loads(x) for x in open(sys.argv[1])]
MODEL = [json.loads(x) for x in open(sys.argv[2])]
MAPS = sorted({g["stage"] for g in LADDER} | {g["stage"] for g in MODEL})


def lone_won(g):
    if "lone_won" in g:
        return bool(g["lone_won"])
    L = g["lone"]
    if g["result"] in ("team0", "team1"):
        return g["result"] == f"team{g['teams'][L]}"
    return g["kills"][L] > sum(k for i, k in enumerate(g["kills"]) if i != L)


def periods(g):
    """Frames, the lone tank's lives lost and its kills, while two opponents have lives and while one has."""
    L, n = g["lone"], len(g["teams"])
    members = [i for i in range(n) if i != L]
    dead = [0] * n
    out = {1: [0, 0, 0], 2: [0, 0, 0]}
    cur = g["start_tick"]
    for e in g["events"]:
        tick, v = e[0], e[2]
        k = sum(dead[m] < 3 for m in members)
        if k == 0 or dead[L] >= 3:
            break
        out[k][0] += tick - cur
        cur = tick
        if v == L:
            out[k][1] += 1
        else:
            out[k][2] += 1
        dead[v] += 1
    k = sum(dead[m] < 3 for m in members)
    if k > 0 and dead[L] < 3:
        out[k][0] += max(0, g["end_tick"] - cur)
    return out


def boot(stat, games):
    by = collections.defaultdict(list)
    for g in games:
        by[g["stage"]].append(g)
    maps = sorted(by)
    rng, vals = random.Random(1), []
    for _ in range(10000):
        v = stat([g for m in rng.choices(maps, k=len(maps)) for g in by[m]])
        if v is not None:
            vals.append(v)
    vals.sort()
    return (vals[int(0.025 * len(vals))], vals[int(0.975 * len(vals)) - 1]) if vals else (None, None)


def f(x, d=2):
    return "n/a" if x is None else f"{x:.{d}f}"


def pct(x):
    return "n/a" if x is None else f"{100 * x:.0f}%"


def ci(stat, games, fmt=f):
    v = stat(games)
    lo, hi = boot(stat, games)
    return f"{fmt(v)} ({fmt(lo)} to {fmt(hi)})"


def win_share(gs):
    return sum(map(lone_won, gs)) / len(gs) if gs else None


def exchange(gs):
    k = sum(g["kills"][g["lone"]] for g in gs)
    d = sum(g["deaths"][g["lone"]] for g in gs)
    return k / d if d else None


def rate(gs, state, what):
    """Per minute: what = 1 lives lost by the lone tank, 2 its kills."""
    t = sum(periods(g)[state][0] for g in gs)
    c = sum(periods(g)[state][what] for g in gs)
    return c / (t / 3600) if t else None


def ratio(a, b):
    return None if a is None or b is None or b == 0 else a / b


# ---------------------------------------------------------------- Part 1
print("PART 1. Scripts: the lone tank at full strength against one and against two opponents that answer at random with")
print("probability e. 72 games a cell. W: share of games the lone tank wins. E: its kills for each life lost.\n")
cells = collections.defaultdict(list)
for g in LADDER:
    cells[(g["family"], g["eps"], g["n_team"])].append(g)
s1_ok, s1_n, s2 = True, 0, []
for fam in ("dodger", "hunter"):
    print(f"{fam}:   e    W1 (95%)              W2 (95%)              W1-W2   E1     E2     E2/E1   ties at time-out (1, 2)")
    for eps in sorted({k[1] for k in cells if k[0] == fam}):
        a, b = cells[(fam, eps, 1)], cells[(fam, eps, 2)]
        w1, w2, e1, e2 = win_share(a), win_share(b), exchange(a), exchange(b)
        ties = [sum(1 for g in x if g["result"] not in ("team0", "team1") and g["kills"][0] == sum(g["kills"][1:])) for x in (a, b)]
        print(f"       {eps:.1f}   {ci(win_share, a, pct):20s}  {ci(win_share, b, pct):20s}  {100 * (w1 - w2):+5.0f}   {f(e1):5s}  {f(e2):5s}  {f(ratio(e2, e1)):5s}   {ties[0]}, {ties[1]}")
        if 0.60 <= w1 <= 0.99:
            s1_n += 1
            s1_ok = s1_ok and (w1 - w2) >= 0.25
        if w1 >= 0.90 and w2 <= 0.60:
            s2.append((fam, eps))
    print()
print(f"S1. Wherever W1 is between 60% and 99% ({s1_n} cells), W2 is at least 25 points lower: {'HOLDS' if s1_ok and s1_n else 'DOES NOT HOLD' if s1_n else 'NO SUCH CELL'}")
print(f"S2. A level with W1 at least 90% and W2 at most 60%: {'HOLDS at ' + ', '.join(f'{a} e={b}' for a, b in s2) if s2 else 'DOES NOT HOLD'}\n")

# ---------------------------------------------------------------- Part 2
def team_label(g):
    L = g["lone"]
    return "Sol against " + " and ".join(sorted(n.capitalize() if n != "glm5" else "GLM" for i, n in enumerate(g["names"]) if i != L))


groups = collections.OrderedDict()
for g in MODEL:
    groups.setdefault(team_label(g), []).append(g)
groups["Sol against either team"] = list(MODEL)
for fam in ("dodger", "hunter"):
    groups[f"script: {fam} against two {fam}s (e = 0)"] = cells[(fam, 0.0, 2)]

print("PART 2. The saved model games beside the scripted games at e = 0 (scripts cannot act together).\n")
print("Games, lone wins:")
for name, gs in groups.items():
    print(f"  {name:44s} {len(gs):3d} games, lone wins {sum(map(lone_won, gs)):3d} = {pct(win_share(gs))}; maps {len({g['stage'] for g in gs})}")

print("\nM1. Facing two against facing one, inside the same games (per minute of play in each state):")
print("  group                                         seconds with two / one   lives lost a min: two, one, ratio (95%)      kills a min: two, one, ratio      kills per life lost: two, one")
for name, gs in groups.items():
    t2, t1 = (sum(periods(g)[s][0] for g in gs) / 60 for s in (2, 1))
    l2, l1, k2, k1 = rate(gs, 2, 1), rate(gs, 1, 1), rate(gs, 2, 2), rate(gs, 1, 2)
    lr = lambda x: ratio(rate(x, 2, 1), rate(x, 1, 1))
    lo, hi = boot(lr, gs)
    print(f"  {name:44s} {t2:7.0f} / {t1:5.0f}        {f(l2)}, {f(l1)}, {f(ratio(l2, l1))} ({f(lo)} to {f(hi)})      {f(k2)}, {f(k1)}, {f(ratio(k2, k1))}      {f(ratio(k2, l2))}, {f(ratio(k1, l1))}")
print("\n  Check of the estimate on scripts: lives lost a minute and kills a minute facing ONE, estimated inside the")
print("  two-opponent games (after one opponent is out) against the truth in real one-on-one games, each level:")
for fam in ("dodger", "hunter"):
    for eps in sorted({k[1] for k in cells if k[0] == fam}):
        a, b = cells[(fam, eps, 1)], cells[(fam, eps, 2)]
        print(f"    {fam} e={eps:.1f}: estimated {f(rate(b, 1, 1))} lost, {f(rate(b, 1, 2))} kills ({sum(periods(g)[1][0] for g in b) / 60:.0f} s); "
              f"truth {f(rate(a, 1, 1))} lost, {f(rate(a, 1, 2))} kills; facing two: {f(rate(b, 2, 1))} lost, {f(rate(b, 2, 2))} kills; "
              f"lost ratio two/one(truth) {f(ratio(rate(b, 2, 1), rate(a, 1, 1)))}")


def near_stats(gs):
    both = a = b = n = sides = 0
    for g in gs:
        L = g["lone"]
        m1, m2 = [i for i in range(3) if i != L]
        for p in g["pos"]:
            if p[L] is None or p[m1] is None or p[m2] is None:
                continue
            d1 = math.hypot(p[m1][0] - p[L][0], p[m1][1] - p[L][1])
            d2 = math.hypot(p[m2][0] - p[L][0], p[m2][1] - p[L][1])
            n += 1
            a += d1 <= NEAR
            b += d2 <= NEAR
            if d1 <= NEAR and d2 <= NEAR:
                both += 1
                dot = (p[m1][0] - p[L][0]) * (p[m2][0] - p[L][0]) + (p[m1][1] - p[L][1]) * (p[m2][1] - p[L][1])
                sides += dot < 0
    return n, a, b, both, sides


def crossfire(gs):
    """Of the lone tank's lost lives while both opponents had lives and the killer is known: the other opponent within
    NEAR at the step before."""
    yes = n = skipped = 0
    for g in gs:
        L = g["lone"]
        members = [i for i in range(3) if i != L]
        dead = [0] * 3
        for e in g["events"]:
            tick, q, v = e[0], e[1], e[2]
            idx = e[3] if len(e) > 3 else (tick - g["start_tick"]) // 30 - 1
            two = all(dead[m] < 3 for m in members)
            if v == L and two:
                if q is None or idx < 1 or idx - 1 >= len(g["pos"]):
                    skipped += 1
                else:
                    p = g["pos"][idx - 1]
                    other = next(m for m in members if m != q)
                    if p[L] is None or p[other] is None:
                        skipped += 1
                    else:
                        n += 1
                        yes += math.hypot(p[other][0] - p[L][0], p[other][1] - p[L][1]) <= NEAR
            dead[v] += 1
    return yes, n, skipped


print("\nM2 to M5. Where the tanks are (turns with all three on the field; near = within 64 px of the lone tank):")
print("  group                                         turns   both near (95%)        product of singles   excess    M3 other opponent near at a lost life (95%)   M4 from two sides   M5 hits on teammate a game")
for name, gs in groups.items():
    n, a, b, both, sides = near_stats(gs)
    j = lambda x: (lambda s: s[3] / s[0] if s[0] else None)(near_stats(x))
    ex = (both / n - (a / n) * (b / n)) if n else None
    cf = lambda x: (lambda s: s[0] / s[1] if s[1] else None)(crossfire(x))
    y, m, sk = crossfire(gs)
    fr = sum(sum(v for i, v in enumerate(g["freezes"]) if i != g["lone"]) for g in gs) / len(gs)
    print(f"  {name:44s} {n:6d}  {ci(j, gs, pct):20s}  {pct((a / n) * (b / n) if n else None):>6s}             {f(100 * ex, 1) if ex is not None else 'n/a':>6s}    {ci(cf, gs, pct)} of {m} (skipped {sk})                 {pct(sides / both if both else None)} of {both}        {fr:.2f}")

print("\nM6. What the team members' plans say (models only):")
MATE_WORDS = r"\b(teammate|team-mate|team mate|ally|partner)\b"
JOINT = (r"\b(together|flank\w*|pincer|cover(?:ing|s)?|crossfire|cross-fire|distract\w*|draws? (?:its|his|her|their|sol's|the enemy's) fire|"
         r"from (?:the )?(?:other|opposite|both) sides?|coordinat\w*|support\w*|help(?:ing|s)? (?:my )?(?:teammate|ally|partner))\b")
rng = random.Random(1)
for name, gs in list(groups.items())[:2]:
    per = collections.defaultdict(lambda: [0, 0, 0])
    joint_examples = []
    for g in gs:
        for slot, d in g["plans"].items():
            who = g["names"][int(slot)]
            mate = re.compile(MATE_WORDS + (rf"|\btank {d['mate']}\b" if d["mate"] else ""), re.I)
            for p in d["plans"]:
                per[who][0] += 1
                per[who][1] += bool(mate.search(p))
                if re.search(JOINT, p, re.I):
                    per[who][2] += 1
                    joint_examples.append((who, p))
    print(f"  {name}:")
    for who, (n, m, jn) in sorted(per.items()):
        print(f"    {who:6s} {n:5d} plans; name the teammate {m} = {pct(m / n if n else None)}; speak of acting jointly {jn} = {f(100 * jn / n, 1) if n else 'n/a'}%")
    for who, p in rng.sample(joint_examples, min(5, len(joint_examples))):
        print(f"      example ({who}): {p[:160]}")
