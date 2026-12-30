"""Build the head-to-head tables (duel and power-up race) from the archived logs (results/*/logs/*.tar.xz) and sweep
manifests (results/*/sweeps/*.json). Writes versus_tables.md here. Games that ended on an API error are left out (their
re-plays are in); every archived game replayed exactly when it was played (each job's replay check).

Run from the repo root: python results/paper/make_versus_tables.py"""
import collections
import csv
import itertools
import json
import math
import random
import re
import tarfile
from math import comb
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent
OLD8 = {1, 3, 4, 8, 12, 15, 22, 34}

# --- data ------------------------------------------------------------------------------------------------------
logs: dict[str, list[dict]] = {}
for archive in sorted(ROOT.glob("*/logs/*.tar.xz")):
    with tarfile.open(archive) as tar:
        for member in tar.getmembers():
            if "_vs_" not in member.name or Path(member.name).name.startswith("._") or not member.isfile():
                continue  # macOS tar may add "._" metadata files beside the logs
            text = tar.extractfile(member).read().decode()
            logs[member.name] = [json.loads(line) for line in text.splitlines() if line.strip()]
manifests = {p.stem: json.loads(p.read_text()) for p in sorted(ROOT.glob("*/sweeps/*.json"))}


FINISHED = {"p1", "p2", "draw", "timeout"}
incomplete: dict[str, list[str]] = collections.defaultdict(list)


def games(*labels: str, seed: int | None = None, pair: set | None = None) -> list[dict]:
    """Games of these sweeps between different players that were played to their end (not an API error, not stopped
    by a spend cap)."""
    out = []
    for label in labels:
        for g in manifests[label]["games"]:
            recs = logs[g["log"]]
            s = recs[-1]
            if s["type"] != "summary" or s.get("api_error") or s["result"] not in FINISHED:
                incomplete[label].append(g["log"])  # an API error, or stopped when the sweep reached its spend cap
                continue
            p1, p2 = g["p1"]["name"], g["p2"]["name"]
            if p1 == p2 or (seed is not None and g["seed"] != seed) or (pair is not None and {p1, p2} != pair):
                continue
            out.append(dict(stage=g["stage"], seed=g["seed"], p1=p1, p2=p2, result=s["result"], recs=recs,
                            points=s.get("collected")))
    return out


def winner(g: dict) -> str | None:
    return g["p1"] if g["result"] == "p1" else g["p2"] if g["result"] == "p2" else None


def fisher(a: int, b: int, c: int, d: int) -> float:
    n, r1, c1 = a + b + c + d, a + b, a + c
    pr = lambda x: comb(r1, x) * comb(n - r1, c1 - x) / comb(n, c1)
    p0 = pr(a)
    return sum(pr(x) for x in range(max(0, c1 - (n - r1)), min(r1, c1) + 1) if pr(x) <= p0 + 1e-12)


def bt(gs: list[dict], names: list[str], iters: int = 400) -> dict[str, float]:
    """Bradley-Terry strengths, log scale with mean 0, by the MM updates; a draw counts half to each side."""
    w, n = collections.Counter(), collections.Counter()
    for g in gs:
        s = 1.0 if g["result"] == "p1" else 0.0 if g["result"] == "p2" else 0.5
        w[g["p1"]] += s
        w[g["p2"]] += 1 - s
        n[frozenset((g["p1"], g["p2"]))] += 1
    p = {m: 1.0 for m in names}
    for _ in range(iters):
        new = {}
        for m in names:
            den = sum(n[frozenset((m, o))] / (p[m] + p[o]) for o in names if o != m and n[frozenset((m, o))])
            new[m] = (w[m] + 0.1) / den if den else p[m]  # +0.1 keeps an all-loss player finite
        mean = math.exp(sum(math.log(v) for v in new.values()) / len(new))
        p = {m: v / mean for m, v in new.items()}
    return {m: math.log(v) for m, v in p.items()}


def ratings(gs: list[dict], boot: int = 1000) -> tuple[dict, dict]:
    names = sorted({g["p1"] for g in gs} | {g["p2"] for g in gs})
    point = bt(gs, names)
    by_map = collections.defaultdict(list)
    for g in gs:
        by_map[g["stage"]].append(g)
    maps, rng, draws = sorted(by_map), random.Random(0), collections.defaultdict(list)
    for _ in range(boot):
        sample = [g for m in (rng.choice(maps) for _ in maps) for g in by_map[m]]
        for m, v in bt(sample, names, iters=150).items():
            draws[m].append(v)
    ci = {m: (sorted(v)[int(0.025 * boot)], sorted(v)[int(0.975 * boot) - 1]) for m, v in draws.items()}
    return point, ci


def rank(v: list[float]) -> list[float]:
    idx, r, i = sorted(range(len(v)), key=lambda k: v[k]), [0.0] * len(v), 0
    while i < len(idx):
        j = i
        while j + 1 < len(idx) and v[idx[j + 1]] == v[idx[i]]:
            j += 1
        for k in range(i, j + 1):
            r[idx[k]] = (i + j) / 2
        i = j + 1
    return r


def spearman(x: list[float], y: list[float]) -> float:
    rx, ry = rank(x), rank(y)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    return num / math.sqrt(sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry))

lines: list[str] = []
p = lines.append
NAMES = {"sol": "gpt-6.1-sol", "opus": "Claude Opus 5.5", "luna": "gpt-6-luna", "haiku": "Claude Haiku 5.5",
         "jev": "TypeSafe Jev 1.14", "hint": "Hint-following script"}
p("# Head-to-head tables (duel and power-up race)\n")
p("Generated by `results/paper/make_versus_tables.py` from the archived logs. Turn mode, one answer per 30 frames, "
  "the mirrored versus rules, games between different players, API-error games left out (re-played).\n")

# --- 1. the duel round robin ------------------------------------------------------------------------------------
duel = games("v4m-hl", "v4m-lj", "v4m-hj", "d35-hl", "d35-lj", "d35-hj", "top-oh-t", "top-ol-t", "top-oj-t",
             "top-sh-t", "top-sl-t", "top-sj-t", "top-os-t", "top-oh", "top-ol", "top-oj", "top-sh", "top-sl", "top-sj",
             "top-os", "top-sl-r", "jev-r1", "jev-r2", "cut8-r1", "cut8-r2")
pairs = collections.Counter(frozenset((g["p1"], g["p2"])) for g in duel)
assert len(pairs) == 10, pairs
short = {" vs ".join(sorted(k)): 70 - v for k, v in pairs.items() if v != 70}
point, ci = ratings(duel)
rec = collections.defaultdict(collections.Counter)
h2h = collections.defaultdict(collections.Counter)
for g in duel:
    w = winner(g)
    for me, them in ((g["p1"], g["p2"]), (g["p2"], g["p1"])):
        out = "won" if w == me else "lost" if w is not None else "undecided"
        rec[me][out] += 1
        h2h[(me, them)][out] += 1
order = sorted(point, key=lambda m: -point[m])
p(f"## Table V1. The duel round robin: prompt versus-4, variation 6, all 35 maps, both sides ({len(duel)} games)\n")
if short:
    p(f"Left out: games short of 70 a pair, cut off by a spend cap before they ended (left out by the user's decision, "
      f"2026-11-04, not re-played): {short}.\n")
p("Bradley-Terry rating (a draw counts half a win to each side; log scale, mean 0), 95% CI by resampling the 35 maps.\n")
p("| Player | Won | Lost | Undecided | Rating (95% CI) |")
p("|---|---|---|---|---|")
for m in order:
    c = rec[m]
    p(f"| {NAMES[m]} | {c['won']} | {c['lost']} | {c['undecided']} | {point[m]:+.2f} ({ci[m][0]:+.2f} to {ci[m][1]:+.2f}) |")
p("")
p("| Row against column (won-lost-undecided) | " + " | ".join(NAMES[o] for o in order) + " |")
p("|---|" + "---|" * len(order))
for m in order:
    cells = [f"{h2h[(m, o)]['won']}-{h2h[(m, o)]['lost']}-{h2h[(m, o)]['undecided']}" if m != o else "" for o in order]
    p(f"| {NAMES[m]} | " + " | ".join(cells) + " |")
sides = collections.Counter(g["result"] for g in duel)
p(f"\nSides: P1 won {sides['p1']}, P2 won {sides['p2']}, undecided {len(duel) - sides['p1'] - sides['p2']}.\n")
p("### Table V1b. The same games, the 8 maps used to design the duel's hints apart from the 27 fresh ones\n")
p(f"The hints were worked out on maps {sorted(OLD8)}. Ratings as in Table V1, each with its own maps.\n")
fresh, design = [g for g in duel if g["stage"] not in OLD8], [g for g in duel if g["stage"] in OLD8]
fp, fc = ratings(fresh)
dp, dc = ratings(design)
p("| Player | Rating, 27 fresh maps (95% CI) | Rating, 8 design maps (95% CI) |")
p("|---|---|---|")
for m in order:
    p(f"| {NAMES[m]} | {fp[m]:+.2f} ({fc[m][0]:+.2f} to {fc[m][1]:+.2f}) | {dp[m]:+.2f} ({dc[m][0]:+.2f} to {dc[m][1]:+.2f}) |")
p("")
p("| Pair (won-lost-undecided) | 27 fresh maps | 8 design maps |")
p("|---|---|---|")
for i, a_ in enumerate(order):
    for b_ in order[i + 1:]:
        cells = []
        for gs in (fresh, design):
            c = collections.Counter(winner(g) for g in gs if {g["p1"], g["p2"]} == {a_, b_})
            cells.append(f"{c[a_]}-{c[b_]}-{c[None]}")
        p(f"| {NAMES[a_]} vs {NAMES[b_]} | {cells[0]} | {cells[1]} |")
p("")

# --- 1c. all seven models (the Full package of 9 Nov: Sonnet and GLM against everyone, the same rules) ------------
NEW = sorted(k for k, m in manifests.items() if k.startswith(("f-samples-", "f-half1-", "f-half2-")) and m["games"] and "p1" in m["games"][0])
if NEW:
    NAMES.update(sonnet="Claude Sonnet 5.5", glm5="GLM 5")
    duel7 = duel + games(*NEW)
    pairs7 = collections.Counter(frozenset((g["p1"], g["p2"])) for g in duel7)
    short7 = {" vs ".join(sorted(k)): 70 - v for k, v in pairs7.items() if v != 70}
    point7, ci7 = ratings(duel7)
    h7 = collections.defaultdict(collections.Counter)
    for g in duel7:
        w = winner(g)
        for me, them in ((g["p1"], g["p2"]), (g["p2"], g["p1"])):
            h7[(me, them)]["won" if w == me else "lost" if w is not None else "undecided"] += 1
    order7 = sorted(point7, key=lambda m: -point7[m])
    p(f"## Table V1c. The duel round robin with all seven models ({len(duel7)} games, {len(pairs7)} pairs)\n")
    p("Table V1's 700 games plus Sonnet and GLM against every other model (9 Nov 2026: the same prompt versus-4, mirrored "
      "rules with fair pickups off, variation 6, all 35 maps, both sides; Claude through Amazon Bedrock's Anthropic route). "
      "Bradley-Terry rating as in Table V1, 95% CI by resampling the 35 maps.\n")
    if short7:
        p(f"Pairs short of 70 finished games (an API error or a spending cap): {short7}.\n")
    p("| Player | Won | Lost | Undecided | Rating (95% CI) | Kills / game alone |")
    p("|---|---|---|---|---|---|")
    solo7 = collections.defaultdict(list)
    with open(OUT / "per_game.csv", newline="") as f:
        for r in csv.DictReader(f):
            if r["table"] == "common105":
                solo7[r["player"]].append(int(r["kills"]))
    SOLO7 = {"sol": "gpt-6.1-sol", "opus": "Claude Opus 5.5", "luna": "gpt-6-luna", "haiku": "Claude Haiku 5.5",
             "jev": "TypeSafe Jev 1.14", "sonnet": "Claude Sonnet 5.5", "glm5": "GLM 5 (open weights)"}
    alone = {m: sum(solo7[SOLO7[m]]) / len(solo7[SOLO7[m]]) for m in order7}
    for m in order7:
        c = collections.Counter()
        for o in order7:
            c.update(h7[(m, o)])
        p(f"| {NAMES[m]} | {c['won']} | {c['lost']} | {c['undecided']} | {point7[m]:+.2f} ({ci7[m][0]:+.2f} to "
          f"{ci7[m][1]:+.2f}) | {alone[m]:.1f} |")
    p("")
    p("| Row against column (won-lost-undecided) | " + " | ".join(NAMES[o] for o in order7) + " |")
    p("|---|" + "---|" * len(order7))
    for m in order7:
        cells = [f"{h7[(m, o)]['won']}-{h7[(m, o)]['lost']}-{h7[(m, o)]['undecided']}" if m != o else "" for o in order7]
        p(f"| {NAMES[m]} | " + " | ".join(cells) + " |")
    # Is the head-to-head order strict? A cycle is three players each beating the next in decided games.
    beats = {(a_, b_): h7[(a_, b_)]["won"] > h7[(a_, b_)]["lost"] for a_ in order7 for b_ in order7 if a_ != b_}
    cycles = [t for t in itertools.combinations(order7, 3)
              if any(beats[(x, y)] and beats[(y, z)] and beats[(z, x)] for x, y, z in itertools.permutations(t))]
    ties = [f"{NAMES[a_]}-{NAMES[b_]}" for a_, b_ in itertools.combinations(order7, 2) if h7[(a_, b_)]["won"] == h7[(a_, b_)]["lost"]]
    p(f"\nCycles among the {math.comb(len(order7), 3)} triples (each beating the next in decided games): "
      f"{len(cycles)}{' ' + str(cycles) if cycles else ''}; tied pairs: {ties or 'none'}.\n")
    xs, ys = [alone[m] for m in order7], [point7[m] for m in order7]
    rho7 = spearman(xs, ys)
    ext7 = sum(abs(spearman(xs, list(q))) >= abs(rho7) - 1e-12 for q in itertools.permutations(ys))
    more = [g for g in duel7 if winner(g) is not None and alone[g["p1"]] != alone[g["p2"]]]
    agree = sum(winner(g) == max((g["p1"], g["p2"]), key=lambda m: alone[m]) for g in more)
    p(f"Rank correlation of kills alone (Table 1) with the duel rating, seven models: {rho7:+.2f} (exact p "
      f"{ext7 / math.factorial(len(order7)):.3f} over all {math.factorial(len(order7))} orderings). The model with more kills "
      f"alone won {agree} of {len(more)} decided duels ({100 * agree / max(1, len(more)):.1f}%). Descriptive.\n")

# --- 2. the hint test ------------------------------------------------------------------------------------------
HL = {"haiku", "luna"}
v2 = games("v2m-hl", "v2n-hl", seed=6, pair=HL)
v4 = games("v4m-hl", "d35-hl", seed=6, pair=HL)
p("## Table V2. The hint test: Haiku against gpt-6-luna, versus-2 (no eagle routes or hit times) against versus-4, "
  "variation 6, both sides\n")
p("| Maps | versus-2: Haiku won-lost (undecided) | versus-4 | Fisher p (decided games) |")
p("|---|---|---|---|")
for name, keep in (("The 8 of the first rounds", lambda s: s in OLD8), ("The 27 others", lambda s: s not in OLD8),
                   ("All 35", lambda s: True)):
    a = collections.Counter(winner(g) for g in v2 if keep(g["stage"]))
    b = collections.Counter(winner(g) for g in v4 if keep(g["stage"]))
    p(f"| {name} | {a['haiku']}-{a['luna']} ({a[None]}) | {b['haiku']}-{b['luna']} ({b[None]}) | "
      f"{fisher(a['haiku'], a['luna'], b['haiku'], b['luna']):.3f} |")
net = lambda gs, s: sum((winner(g) == "haiku") - (winner(g) == "luna") for g in gs if g["stage"] == s)
hit = re.compile(r"your shot would hit the eagle about ([0-9.]+) (turns?|frames)")
rows = []
for s in range(1, 36):
    first = next(r for r in next(g for g in v4 if g["stage"] == s)["recs"] if r["type"] == "turn")["prompt"]
    times = [float(x) * (1 if u.startswith("turn") else 1 / 30) for x, u in hit.findall(first)]
    rows.append((s, net(v4, s) - net(v2, s), min(times)))



eff, soon = [r[1] for r in rows], [r[2] for r in rows]
rho = spearman(soon, eff)
rng = random.Random(0)
perm = sum(abs(spearman(soon, rng.sample(eff, len(eff)))) >= abs(rho) for _ in range(5000)) / 5000
med = sorted(soon)[len(soon) // 2]
slow = [e for e, t in zip(eff, soon) if t > med]
quick = [e for e, t in zip(eff, soon) if t <= med]
up, down = sum(e > 0 for e in eff), sum(e < 0 for e in eff)
p(f"\nBy map (net Haiku wins with versus-4 minus with versus-2, -4 to +4): Haiku better off on {up}, worse on {down}, "
  f"the same on {35 - up - down}. **Exploratory** (the measure was chosen after seeing the data): the effect follows "
  f"how soon a shot could first hit the opponent's eagle at the start (versus-4's first turn): Spearman {rho:.2f} "
  f"(permutation p = {perm:.3f}, 35 maps); on the {len(slow)} slower maps (over {med:.1f} turns) "
  f"{sum(slow) / len(slow):+.2f} a map, on the {len(quick)} quicker ones {sum(quick) / len(quick):+.2f}.\n")

# --- 3. the hint-following script ---------------------------------------------------------------------------------
p("## Table V3. The hint-following script (takes the versus-4 eagle hints literally) against each model\n")
p("| Against | Maps | Model won | Script won | Undecided |")
p("|---|---|---|---|---|")
for label, m in (("hf-s", "sol"), ("hf-o", "opus"), ("hf-l", "luna"), ("hf-h", "haiku"), ("hf-j", "jev")):
    gs = games(label)
    c = collections.Counter(winner(g) for g in gs)
    p(f"| {NAMES[m]} | {len({g['stage'] for g in gs})} | {c[m]} | {c['hint']} | {c[None]} |")


# --- 3b. a script as a sixth player: does playing alone still line up with the duel? -------------------------------
hf = [g for label in ("hf-s", "hf-o", "hf-l", "hf-h", "hf-j") for g in games(label)]
rate6 = bt(duel + hf, sorted(rec) + ["hint"])
solo = collections.defaultdict(list)
with open(OUT / "per_game.csv", newline="") as f:
    for r in csv.DictReader(f):
        if r["table"] == "common105":
            solo[r["player"]].append(int(r["kills"]))
SOLO = {"sol": "gpt-6.1-sol", "opus": "Claude Opus 5.5", "luna": "gpt-6-luna", "haiku": "Claude Haiku 5.5", "jev": "TypeSafe Jev 1.14", "hint": "Hint follower, careful (baseline)"}
who = list(SOLO)
kills_alone = [sum(solo[SOLO[m]]) / len(solo[SOLO[m]]) for m in who]
duel_rate = [rate6[m] for m in who]
rho6 = spearman(kills_alone, duel_rate)
extreme = sum(abs(spearman(kills_alone, list(q))) >= abs(rho6) - 1e-12 for q in itertools.permutations(duel_rate))
p(f"\n### Table V3b. With the script as a sixth player\n")
p("Ratings from Table V1's games plus Table V3's. The script in the duel and the careful script playing alone are two scripts of one idea, following the hints; they aren't one program. The script played Sol and Opus on 8 maps only.\n")
p("| Player | Duel rating, six players | Kills / game alone |")
p("|---|---|---|")
for m, k, r in sorted(zip(who, kills_alone, duel_rate), key=lambda x: -x[2]):
    p(f"| {NAMES[m]} | {r:+.2f} | {k:.1f} |")
p(f"\nRank correlation of kills alone with the duel rating, six players: {rho6:+.2f} (exact p {extreme / math.factorial(6):.3f}). Still a split between tiers, and still only descriptive.\n")

# --- 4. the power-up race -----------------------------------------------------------------------------------------
race = games("rf-hl", "rf-lj", "rf-hj", "r7-hl", "r7-lj", "r7-hj")
rr = collections.defaultdict(collections.Counter)
pts = collections.defaultdict(list)
for g in race:
    for slot, me in enumerate((g["p1"], g["p2"])):
        rr[me]["won" if g["result"] == f"p{slot + 1}" else "drawn" if g["result"] == "draw" else "lost"] += 1
        pts[me].append(g["points"][slot])
p(f"\n## Table V4. The power-up race: collect-2, variations 6 and 7, 8 maps, both sides ({len(race)} games)\n")
p("| Player | Won | Drawn | Lost | Points a game |")
p("|---|---|---|---|---|")
for m in sorted(rr, key=lambda m: -sum(pts[m]) / len(pts[m])):
    c = rr[m]
    p(f"| {NAMES[m]} | {c['won']} | {c['drawn']} | {c['lost']} | {sum(pts[m]) / len(pts[m]):.1f} |")


# --- 4b. scripts in the race --------------------------------------------------------------------------------------
FLOOR = ROOT / "2026-11-04-race-floor/per-game"
SCRIPTS = {"text": "Text-following script", "shooter": "Shooting script (also takes the shots the text offers)", "random": "Random moves", **NAMES}
p("\n### Table V4b. The race against scripts (no model on the script's side)\n")
p("The same 8 maps, variations 6 and 7, both sides, the same rules. The text-following script drives the routes the race text gives; the shooting script does that and also takes the shots it offers. No model has played the shooting script, which would be paid.\n")
p("| Player | Against | Games | Won | Drawn | Lost | Points a game | Opponent's points |")
p("|---|---|---|---|---|---|---|---|")
floor = [json.loads(line) for name in ("race-floor", "race-shooter", "race-vs-script") for line in (FLOOR / f"{name}.jsonl").read_text().splitlines() if line.strip()]
sides = collections.defaultdict(lambda: dict(won=0, drawn=0, lost=0, mine=0, theirs=0, n=0))
for g in floor:
    for slot, (me, them) in enumerate(((g["p1"], g["p2"]), (g["p2"], g["p1"]))):
        c = sides[(me, them)]
        c["n"] += 1
        c["won" if g["result"] == f"p{slot + 1}" else "drawn" if g["result"] == "draw" else "lost"] += 1
        c["mine"] += g["collected"][slot]
        c["theirs"] += g["collected"][1 - slot]
for (me, them), c in sorted(sides.items(), key=lambda kv: (kv[0][0] != "shooter", kv[0][0], kv[0][1])):
    if me in ("shooter", "haiku", "luna") or (me == "text" and them == "text"):
        p(f"| {SCRIPTS[me]} | {'itself' if me == them else SCRIPTS[them]} | {c['n']} | {c['won']} | {c['drawn']} | {c['lost']} | {c['mine'] / c['n']:.1f} | {c['theirs'] / c['n']:.1f} |")

# --- 5. how repeatable a duel is ----------------------------------------------------------------------------------
a = {(g["stage"], g["p1"], g["p2"]): winner(g) for g in games("v4m-hl", "v4m-lj", "v4m-hj")}
b = {(g["stage"], g["p1"], g["p2"]): winner(g) for g in games("d7-hl", "d7-lj", "d7-hj")}
same = sum(a[k] == b[k] for k in a if k in b)
p(f"\n## Repeatability\n\nThe duel's variation only places power-ups, the first 20 s in, so variations 6 and 7 of the "
  f"same map start alike: {same} of {len(set(a) & set(b))} games had the same winner both times (versus-4, 8 maps, "
  "the three cheaper models).\n")

# --- 6. the side-bias test ----------------------------------------------------------------------------------------
sb = json.loads((ROOT / "2026-11-04-duel-35-maps" / "side_bias.json").read_text())
p("## Table V5. The side-bias test: a scripted tank against itself, same random stream on both sides (no model)\n")
p("| Policy | Rules | Games | P1 won | P2 won | Draw | Time out |")
p("|---|---|---|---|---|---|---|")
for r in sb["rows"]:
    p(f"| {r['policy']} | {r['rules']} | {r['games']} | {r['p1']} | {r['p2']} | {r['draw']} | {r['timeout']} |")
p(f"\n{sb['note']}\n")

left = {k: len(v) for k, v in incomplete.items()}
p(f"Left out, unfinished (re-played under other labels where noted in each archive's README): {left}.\n")
(OUT / "versus_tables.md").write_text("\n".join(lines) + "\n")
print("\n".join(lines))
