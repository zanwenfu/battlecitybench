"""Named lines of fire: how often each player ends an answer inside an enemy's line of fire that the turn text named,
and what follows (free; no model; reads the archived base-game logs only; exploratory, 10 Nov 2026).

    nice -n 10 python3 -I results/2026-11-10-moments/tools/named_lines.py      # from the repo root

Every base game (variations 6-8 of the 35 maps, 105 a player). For every answer, from the DANGER and DRIVING sections of
the turn text the player read:
- "warned": DANGER had an entry (a bullet coming, or an enemy facing the tank with a clear shot);
- otherwise the answer is "calm", and it "ends in a named line" when DRIVING named the line it ends in:
  standing or turning in place while DRIVING says "you are IN enemy X's line of fire now";
  driving a way whose DRIVING line says "you are IN enemy X's line of fire now";
  driving a way at least as far as its DRIVING line says "DANGER after d cells" (a drive without a distance counts).
  This is the rule of how_games_are_lost.py (results/2026-11-09-adaptation), applied to every answer, not only fatal ones.
- "a way out": among the calm answers that end in a named line, whether DRIVING listed a way with "no enemy's line of
  fire" and some room to drive.
Deaths come from the logged state after each answer (the tank missing after an answer it started alive); per game they
are checked against the log's own count. "Died within 1 s": in this answer or the next.
The plan check: whether the plan written with the answer names the enemy whose line it is (its letter as a word, such as
"F" or "enemy F") or speaks of a line of fire.
Writes outputs/named_lines.txt and outputs/named_lines.csv (one row per player).
"""
import csv
import json
import random
import re
import sys
import tarfile
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
R = ROOT / "results"
OUT = Path(__file__).resolve().parents[1] / "outputs"
sys.path.insert(0, str(R / "2026-11-08-limited-bullets/tools"))
from read_paid import TABLE1, records  # noqa: E402

SHORT = {"claude-opus-5-5": "Opus", "global.openai.gpt-6.1-sol": "Sol", "claude-sonnet-5-5": "Sonnet", "claude-haiku-5-5": "Haiku",
         "global.openai.gpt-6-luna": "Luna", "zai.glm-5": "GLM", "jev-1.14.0": "Jev"}
ORDER = ["Opus", "Sol", "Sonnet", "Haiku", "Luna", "GLM", "Jev"]
CELL = 8.0
DIRS = ("up", "down", "left", "right")


def section(text, name):
    out, inside = [], False
    for line in text.split("\n"):
        if line.startswith(name):
            inside = True
            continue
        if inside:
            if not line.strip():
                break
            out.append(line)
    return out


def driving_lines(text):
    d = {}
    for line in section(text, "DRIVING"):
        m = re.match(r"\s+(up|down|left|right)\s+-> (.*)$", line)
        if m:
            d[m.group(1)] = m.group(2)
    return d


def enemy_of(desc):
    m = re.search(r"enemy ([A-Z])'s line of fire", desc)
    return m.group(1) if m else None


def classify(text, action):
    """Return (state, enemy, way_out): state is 'warned', 'named' (calm, ends in a named line) or 'clear'."""
    danger = [l for l in section(text, "DANGER") if l.strip()]
    if danger and not (len(danger) == 1 and "none right now" in danger[0]):
        return "warned", None, None
    drv = driving_lines(text)
    move = action.get("move")
    in_now = [desc for desc in drv.values() if "you are IN enemy" in desc]
    enemy = None
    if move in DIRS:
        desc = drv.get(move, "")
        if "you are IN enemy" in desc:
            enemy = enemy_of(desc) or "?"
        elif m := re.search(r"DANGER after ([0-9.]+) cells", desc):
            dist = action.get("distance")
            if dist is None or dist / CELL >= float(m.group(1)) - 1e-9:
                enemy = enemy_of(desc) or "?"
    elif in_now:  # standing or turning in place inside a named line
        enemy = enemy_of(in_now[0]) or "?"
    if enemy is None:
        return "clear", None, None
    way_out = any("no enemy's line of fire" in desc and not desc.startswith("blocked") for desc in drv.values())
    return "named", enemy, way_out


CONDITION = re.compile(r"exactly lined up|lined up exactly|exactly in line|cancel|meets? (?:any|its|the)|bullets? (?:would )?meet|meet(?:s)? any", re.I)


def plan_names(plan, enemy):
    plan = plan or ""
    if enemy and enemy != "?" and re.search(rf"\b{enemy}\b", plan):
        return True
    return bool(re.search(r"line of fire|lines of fire|out of (?:its|his|the) line|in (?:its|the) line", plan, re.I))


wanted = {}
for model, label in TABLE1.items():
    manifest = json.loads(next(R.glob(f"*/sweeps/{label}.json")).read_text())
    for g in manifest["games"]:
        if int(g["seed"]) in (6, 7, 8):
            wanted[g["log"]] = (SHORT[model], int(g["stage"]), int(g["seed"]))
games = {}
for archive in sorted(R.glob("*/logs/*.tar.xz")):
    with tarfile.open(archive) as tar:
        for member in tar:
            if member.name in wanted and wanted[member.name] not in games:
                games[wanted[member.name]] = records(tar.extractfile(member).read().decode())
assert len(games) == 735, len(games)

stat = {p: Counter() for p in ORDER}
samples = {p: {"attack": [], "other": []} for p in ORDER}
by_map = {p: defaultdict(Counter) for p in ORDER}
for (player, stage, seed), rows in sorted(games.items()):
    summary = rows[-1]
    turns = [r for r in rows if r.get("type") == "turn"]
    alive = [bool((t.get("after") or {}).get("p1")) for t in turns]
    died = [alive[i - 1] and not alive[i] if i else not alive[0] for i in range(len(turns))]
    logged = summary.get("lives_lost", summary.get("deaths"))
    assert sum(died) == logged, (player, stage, seed, sum(died), logged)
    s, m = stat[player], by_map[player][stage]
    for i, t in enumerate(turns):
        if i and not alive[i - 1]:
            continue  # the tank was destroyed when this answer was asked: the answer has no effect
        text = t.get("prompt") or ""
        if not text:
            s["no_text"] += 1
            continue
        state, enemy, way_out = classify(text, t.get("action") or {})
        soon = died[i] or (i + 1 < len(turns) and died[i + 1])
        s["answers"] += 1; m["answers"] += 1
        s[state] += 1; m[state] += 1
        s[state + "_died"] += soon; m[state + "_died"] += soon
        if state in ("named", "clear"):
            dec0, act0 = t.get("decision") or {}, t.get("action") or {}
            for l in section(text, "WHERE TO SHOOT FROM"):
                sp = re.search(r"drive (up|down|left|right) ([0-9.]+) cells to (?:row|col) [0-9.]+, then face (up|down|left|right)", l)
                if not sp:
                    continue
                kind0 = "faced" if "It faces that spot" in l else "free" if ", not that spot" in l else "frozen"
                taken = (act0.get("move") == sp.group(1) and dec0.get("then_face") == sp.group(3) and dec0.get("cells") is not None
                         and abs(float(dec0["cells"]) - float(sp.group(2))) <= 0.5)
                s["spot_" + kind0] += 1; s["spot_" + kind0 + "_taken"] += taken
                m["spot_" + kind0] += 1; m["spot_" + kind0 + "_taken"] += taken
                if taken:
                    s["spot_" + kind0 + "_taken_died"] += soon
        if state == "named":
            dec, act = t.get("decision") or {}, t.get("action") or {}
            plan = dec.get("plan") or ""
            letter = bool(enemy and enemy != "?" and re.search(rf"\b{enemy}\b", plan))
            attack = bool(act.get("fire")) or bool(dec.get("then_face"))
            kind = "attack" if attack and letter else "other"
            s["named_way_out"] += bool(way_out)
            s["named_plan"] += plan_names(plan, enemy)
            s["named_letter"] += letter
            s["named_moved"] += act.get("move") in DIRS
            s["named_" + kind] += 1; s["named_" + kind + "_died"] += soon
            if kind == "attack":
                spot = [l for l in section(text, "WHERE TO SHOOT FROM") if re.match(rf"\s+Enemy {enemy} \(", l)]
                faced = bool(spot) and "It faces that spot" in spot[0]
                cond = bool(CONDITION.search(plan))
                s["att_listed"] += bool(spot); s["att_faced"] += faced
                s[f"att_cond{int(cond)}"] += 1; s[f"att_cond{int(cond)}_died"] += soon
                s[f"att_faced{int(faced)}"] += 1; s[f"att_faced{int(faced)}_died"] += soon
                you = next((l for l in text.split("\n") if l.startswith("YOU (P1)")), "")
                ready = "gun ready" in you
                dm = re.search(r"clear shot at ([0-9.]+) cells", spot[0]) if spot else None
                far = dm is not None and float(dm.group(1)) >= 6.0
                etype = re.search(r"Enemy [A-Z] \((basic|fast|power|armor)", spot[0]) if spot else None
                etype = etype.group(1) if etype else "?"
                for key in (f"ready{int(ready)}", f"far{int(far)}", f"type_{etype}"):
                    s["att_" + key] += 1; s["att_" + key + "_died"] += soon
                sm = re.search(r"drive (up|down|left|right) ([0-9.]+) cells to (?:row|col) [0-9.]+, then face (up|down|left|right)", spot[0]) if spot else None
                cells = dec.get("cells")
                if sm:
                    same_dir = act.get("move") == sm.group(1)
                    exact = same_dir and dec.get("then_face") == sm.group(3) and cells is not None and abs(float(cells) - float(sm.group(2))) <= 0.5
                    via = "spot" if exact else ("near" if same_dir else "own")
                else:
                    via = "nospot"
                s["att_via_" + via] += 1; s["att_via_" + via + "_died"] += soon
                busy = f"enemy {enemy}'s bullet at" in "\n".join(section(text, "BULLETS"))
                lane = "unknown"
                em = re.search(rf"^\s+{enemy}: \w+, \d+ hp, row ([0-9.]+), col ([0-9.]+)", text, re.M)
                ym = re.search(r"YOU \(P1\): row ([0-9.]+), col ([0-9.]+)", text)
                pm = re.search(r"drive (up|down|left|right) [0-9.]+ cells to (row|col) ([0-9.]+), then face (up|down|left|right)", spot[0]) if spot else None
                if em and ym and pm:
                    er, ec, yr, yc = float(em.group(1)), float(em.group(2)), float(ym.group(1)), float(ym.group(2))
                    axis, val, face = pm.group(2), float(pm.group(3)), pm.group(4)
                    my_r = val if axis == "row" else yr
                    my_c = val if axis == "col" else yc
                    off = abs(my_r - er) if face in ("left", "right") else abs(my_c - ec)
                    lane = "exact" if off * 8 <= 3.0 + 1e-6 else "offset"
                s["att_lane_" + lane] += 1; s["att_lane_" + lane + "_died"] += soon
                s[f"att_busy{int(busy)}"] += 1; s[f"att_busy{int(busy)}_died"] += soon
                good = ready and far and etype in ("basic", "fast")
                s[f"att_good{int(good)}"] += 1; s[f"att_good{int(good)}_died"] += soon
            m["named_" + kind] += 1
            if len(samples[player][kind]) < 400:
                samples[player][kind].append({"map": stage, "variation": seed, "turn": t.get("turn"), "enemy": enemy,
                                              "move": act.get("move"), "fire": bool(act.get("fire")), "then_face": dec.get("then_face"),
                                              "died_within_1s": soon, "plan": plan, "thinking": (dec.get("thinking") or "")[:600]})


def boot(player, num, den, n=2000, seed=1):
    maps = sorted(by_map[player])
    rng = random.Random(seed)
    vals = []
    for _ in range(n):
        pick = [rng.choice(maps) for _ in maps]
        a = sum(by_map[player][k][num] for k in pick)
        b = sum(by_map[player][k][den] for k in pick)
        vals.append(a / b if b else 0.0)
    vals.sort()
    return vals[int(0.025 * n)], vals[int(0.975 * n) - 1]


lines = []
say = lambda x="": (lines.append(x), print(x))
say("Named lines of fire in the base game (105 games a player; answers asked while the tank was alive)")
say("calm = no DANGER entry; named = a calm answer that ends in a line of fire DRIVING named; died = in this answer or the next")
say()
say(f"{'Player':7} {'answers':>8} {'warned':>7} {'calm, ends in named line':>25} {'(95% CI)':>14} {'died after named':>17} {'died after clear':>17} {'way out listed':>15} {'plan names it':>14} {'drove into it':>14}")
rows_out = []
for p in ORDER:
    s = stat[p]
    calm = s["named"] + s["clear"]
    lo, hi = boot(p, "named", "answers")
    r = {"player": p, "answers": s["answers"], "warned_share": s["warned"] / s["answers"],
         "named_share": s["named"] / s["answers"], "named_share_lo": lo, "named_share_hi": hi,
         "named_died": s["named_died"] / s["named"] if s["named"] else 0, "clear_died": s["clear_died"] / s["clear"] if s["clear"] else 0,
         "warned_died": s["warned_died"] / s["warned"] if s["warned"] else 0,
         "named_way_out": s["named_way_out"] / s["named"] if s["named"] else 0, "named_plan": s["named_plan"] / s["named"] if s["named"] else 0,
         "named_moved": s["named_moved"] / s["named"] if s["named"] else 0, "named_per_game": s["named"] / 105, "no_text": s["no_text"]}
    rows_out.append(r)
    say(f"{p:7} {s['answers']:8} {r['warned_share']:7.1%} {r['named_share']:25.1%} {f'({lo:.1%}-{hi:.1%})':>14} {r['named_died']:17.1%} {r['clear_died']:17.1%} {r['named_way_out']:15.0%} {r['named_plan']:14.0%} {r['named_moved']:14.0%}")
say()
say("named answers a game: " + ", ".join(f"{r['player']} {r['named_per_game']:.1f}" for r in rows_out))
say("died within 1 s after a warned answer: " + ", ".join(f"{r['player']} {r['warned_died']:.1%}" for r in rows_out))
say()
say("Named answers split: 'attack' = the answer fires or turns to face at the end of its drive, and its plan names the enemy whose")
say("line it is; 'other' = everything else (driving, standing or turning without such an attack plan).")
for p in ORDER:
    s = stat[p]
    a, o = s["named_attack"], s["named_other"]
    lo_a, hi_a = boot(p, "named_attack", "answers"); lo_o, hi_o = boot(p, "named_other", "answers")
    say(f"  {p:7} attack {a / s['answers']:.1%} of answers ({lo_a:.1%}-{hi_a:.1%}), died after {s['named_attack_died'] / a if a else 0:.1%};"
        f"  other {o / s['answers']:.1%} ({lo_o:.1%}-{hi_o:.1%}), died after {s['named_other_died'] / o if o else 0:.1%};"
        f"  plan names the enemy's letter {s['named_letter'] / s['named'] if s['named'] else 0:.0%}")
    rows_out[ORDER.index(p)].update({"attack_share": a / s["answers"], "attack_died": s["named_attack_died"] / a if a else 0,
                                     "other_share": o / s["answers"], "other_died": s["named_other_died"] / o if o else 0})
say()
say("Attacks into the named enemy's own line: did WHERE TO SHOOT FROM list a spot for that enemy, did it say the enemy faces")
say("that spot ('be ready to shoot first'), and did the plan state the condition under which shooting first wins (exactly")
say("lined up, bullets meet or cancel)? Died = within 1 s.")
for p in ORDER:
    s = stat[p]
    a = s["named_attack"]
    if not a:
        continue
    c1, c0, f1, f0 = s["att_cond1"], s["att_cond0"], s["att_faced1"], s["att_faced0"]
    say(f"  {p:7} {a:4} attacks; spot listed {s['att_listed'] / a:.0%}; enemy faces the spot {s['att_faced'] / a:.0%}"
        f" (died {s['att_faced1_died'] / f1 if f1 else 0:.0%}, else {s['att_faced0_died'] / f0 if f0 else 0:.0%});"
        f" plan states the condition {c1 / a:.0%} (died {s['att_cond1_died'] / c1 if c1 else 0:.0%}, else {s['att_cond0_died'] / c0 if c0 else 0:.0%})")
say()
say("The same attacks by the conditions the turn text gave: gun ready (YOU line), the shot's distance at the listed spot")
say("(6 cells or more = far), the enemy's type; 'easy' = gun ready, far, and a basic or fast tank. Share of attacks, and died.")
for p in ORDER:
    s = stat[p]
    a = s["named_attack"]
    if not a:
        continue
    part = lambda k: f"{s['att_' + k] / a:.0%} (died {s['att_' + k + '_died'] / s['att_' + k] if s['att_' + k] else 0:.0%})"
    say(f"  {p:7} gun ready {part('ready1')}, not {part('ready0')}; far {part('far1')}, near {part('far0')};"
        f" power/armor {s['att_type_power'] / a + s['att_type_armor'] / a:.0%}; easy {part('good1')}, other {part('good0')}")
say()
say("How the attack reached its spot: 'spot' = the drive WHERE TO SHOOT FROM listed for that enemy (same way, then_face the")
say("listed way, distance within half a cell); 'near' = the same way but another distance or facing; 'own' = another way.")
for p in ORDER:
    s = stat[p]
    a = s["named_attack"]
    if not a:
        continue
    part = lambda k: f"{s['att_via_' + k] / a:.0%} (died {s['att_via_' + k + '_died'] / s['att_via_' + k] if s['att_via_' + k] else 0:.0%})"
    say(f"  {p:7} spot {part('spot')}; near {part('near')}; own {part('own')}; no spot listed {part('nospot')}")
say()
say("Timing: was the target enemy's own bullet still in flight (BULLETS listed it), so that it could not fire again yet?")
for p in ORDER:
    s = stat[p]
    a = s["named_attack"]
    if not a:
        continue
    part = lambda k: f"{s['att_' + k] / a:.0%} (died {s['att_' + k + '_died'] / s['att_' + k] if s['att_' + k] else 0:.0%})"
    say(f"  {p:7} its bullet in flight {part('busy1')}; not {part('busy0')}")
say()
say("Lane at the listed spot, from the turn text: the spot's row (facing left or right) or col (facing up or down) against the")
say("enemy's; 'exact' = within 3 px (the bullet path's width), where the rules say shooting first wins; 'offset' = not.")
for p in ORDER:
    s = stat[p]
    a = s["named_attack"]
    if not a:
        continue
    part = lambda k: f"{s['att_lane_' + k] / a:.0%} (died {s['att_lane_' + k + '_died'] / s['att_lane_' + k] if s['att_lane_' + k] else 0:.0%})"
    say(f"  {p:7} exact {part('exact')}; offset {part('offset')}; unknown {part('unknown')}")
say()
say("Choosing among listed spots (calm answers): of the WHERE TO SHOOT FROM spots that the text said the enemy faces ('faced')")
say("or does not face ('free'), the share the answer took exactly, and died within 1 s after taking one.")
for p in ORDER:
    s = stat[p]
    f, fr = s["spot_faced"], s["spot_free"]
    if not f:
        continue
    say(f"  {p:7} faced spots {f:6}: taken {s['spot_faced_taken'] / f:.1%} (died {s['spot_faced_taken_died'] / s['spot_faced_taken'] if s['spot_faced_taken'] else 0:.0%});"
        f"  free spots {fr:6}: taken {s['spot_free_taken'] / fr:.1%} (died {s['spot_free_taken_died'] / s['spot_free_taken'] if s['spot_free_taken'] else 0:.0%});"
        f"  faced/free {s['spot_faced_taken'] / f / (s['spot_free_taken'] / fr) if s['spot_free_taken'] else 0:.2f}")


def boot_ratio(player, n=2000, seed=2):
    maps = sorted(by_map[player])
    rng = random.Random(seed)
    vals = []
    for _ in range(n):
        pick = [rng.choice(maps) for _ in maps]
        g = lambda k: sum(by_map[player][x][k] for x in pick)
        a, b = g("spot_faced_taken") / max(1, g("spot_faced")), g("spot_free_taken") / max(1, g("spot_free"))
        vals.append(a / b if b else float("inf"))
    vals.sort()
    return vals[int(0.025 * n)], vals[int(0.975 * n) - 1]


say("faced/free ratio, 95% CI over maps: " + "; ".join(f"{p} {stat[p]['spot_faced_taken'] / stat[p]['spot_faced'] / (stat[p]['spot_free_taken'] / stat[p]['spot_free']):.2f} ({lo:.2f}-{hi:.2f})"
                                                       for p in ORDER for lo, hi in [boot_ratio(p)]))
with open(OUT / "named_lines_samples.json", "w") as f:
    json.dump(samples, f, indent=1)
if any(r["no_text"] for r in rows_out):
    say("answers without turn text (skipped): " + ", ".join(f"{r['player']} {r['no_text']}" for r in rows_out if r["no_text"]))
OUT.mkdir(exist_ok=True)
(OUT / "named_lines.txt").write_text("\n".join(lines) + "\n")
with open(OUT / "named_lines.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows_out[0]))
    w.writeheader()
    w.writerows(rows_out)
