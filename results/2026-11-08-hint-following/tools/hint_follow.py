"""Do the models that score well simply follow the engine hints? Free: only archived logs, no model called.

For every answer in Table 1's turn-mode games (prompt v1.2, maps 1-35 x variations 6-8, 7 models), read the hints in the
turn text the model got (the logged prompt), list the options they suggest, and test mechanically whether the logged
action takes one of them. Then: follow rates per hint type and model, the rank correlation between follow rate and kills
across the 7 models, and game by game within models.

Run from the repo root (about 15 seconds, one process):
    nice -n 10 .venv/bin/python results/2026-11-08-hint-following/tools/hint_follow.py
Writes tables.md and per_game.csv next to this folder's README.

Definitions (README.md has the plain-words version). An answer is the logged `action` (what the engine got):
  move stop / a direction, face, fire, distance (px). A drive goes at most PER_TURN cells in one answer (the rules text:
  "In one turn you drive 2.8 cells"), so a drive's effect this answer is min(asked, free distance in DRIVING, PER_TURN).
Action hints (each suggests options):
  clear   LINES OF FIRE "enemy ... clear shot" facing d       -> fire along d from here (only face d while the
          model's own bullet is in flight, as the gun can't fire then)
  spot    WHERE TO SHOOT FROM "drive D X cells ..., then face F" -> drive D to X, turn F, fire
  threat  DANGER and RIGHT NOW items about your tank: "Ways out", "Safest/Or/Only way", "Your shot back would hit it",
          "get out of its line"                                -> fire along d, or move d at least X cells
  eagle   RIGHT NOW items about the eagle: "To stop it: ...", "You could hit it by facing d" -> fire / face / drive-turn-fire
  route   POWER-UPS "To take it: drive D X cells, ..."        -> drive D (first leg)
Caution hints (each says what not to do):
  driving DRIVING "DANGER after S cells ...; stop at S cells or less" -> a drive that way ends at most S cells out
  eagle lane  LINES OF FIRE "YOUR EAGLE ... never fire this way"   -> no fire that way from here
Strict = the answer does what the option says (same end spot within half a cell, same facing, fires when told);
loose = it heads the same way (same drive direction, or ends facing the same way).
"""
import collections
import csv
import itertools
import json
import math
import random
import re
import sys
import tarfile
from dataclasses import dataclass
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "python"))
from battle_city_bench.llm import prompt as P  # noqa: E402  (the repo's own constants and action conversion)

MODELS = [("Claude Opus 5.5", "Opus", "opus-v1.2"), ("gpt-6.1-sol", "Sol", "sol-v1.2-105"),
          ("Claude Sonnet 5.5", "Sonnet", "sonnet-v1.2-125"), ("Claude Haiku 5.5", "Haiku", "haiku-v1.2-125"),
          ("gpt-6-luna", "Luna", "luna-v1.2-125"), ("GLM 5 (open weights)", "GLM 5", "glm5-v1.2"),
          ("TypeSafe Jev 1.14", "Jev", "jev-v1.2")]
SEEDS = (6, 7, 8)  # Table 1's common set: every map x variations 6-8
PREFERRED = {"opus-v1.2", "sol-v1.2-105", "confirm-v1.2-sonnet", "allmaps-v1.2-sonnet", "confirm-v1.2-haiku",
             "allmaps-v1.2-haiku", "luna-v1.2-maps1-4", "luna-v1.2-maps5-35", "glm5-v1.2", "jev-v1.2", "baseline-hint-safe"}
DIRS = tuple(P.DIRECTIONS)
OPP = P.OPPOSITE
PER_TURN = P.cells_per_turn(P.SPEED_PX_PER_MS["player"], 30)  # 2.8125 cells a 30-frame answer
SPOT_TOL = 0.5  # WHERE TO SHOOT FROM: "stopping within half a cell of the spot is enough"
DODGE_TOL = 0.1  # "clear of its line after X cells" is rounded to 0.1
TYPES = ["clear", "spot", "threat", "eagle", "route"]
COMBAT = ["clear", "spot", "threat", "eagle"]  # all but the power-up routes, which are optional detours
TYPE_NAMES = {"clear": "Clear shot (LINES OF FIRE)", "spot": "Firing spot (WHERE TO SHOOT FROM)",
              "threat": "Threat to your tank (DANGER, RIGHT NOW)", "eagle": "Threat to the eagle (RIGHT NOW)",
              "route": "Power-up route (POWER-UPS)"}
D = r"(up|down|left|right)"
N = r"([0-9]+(?:\.[0-9]+)?)"


# --- reading the turn text ---------------------------------------------------------------------------------------
HEADS = (("RIGHT NOW", "now"), ("DANGER:", "danger"), ("LINES OF FIRE (", "lof"), ("LINES OF FIRE FROM", "lof_start"),
         ("DRIVING (", "drive"), ("WHERE TO SHOOT FROM", "spots"), ("POWER-UPS:", "power"))


def sections(text):
    out, cur = collections.defaultdict(list), None
    for line in text.split("\n"):
        if not line.strip():
            cur = None
            continue
        for head, key in HEADS:
            if line.startswith(head):
                cur = key
                break
        else:
            if line.startswith("YOU (P1):"):
                out["you"].append(line)
                cur = None
                continue
        if cur:
            out[cur].append(line)
    return out


@dataclass
class Turn:
    facing: str | None
    free: dict
    options: dict  # type -> list of option tuples
    warn: dict  # direction -> cells after which a drive enters an enemy's line of fire
    eagle_lanes: set
    unparsed: int  # instruction-like phrases in DANGER / RIGHT NOW that gave no option (a parser check)
    shot_while_blocked: bool  # a clear shot shown while the gun can't fire (its option is then only to face that way)


def _instructions(line, facing):
    """Options in one DANGER or RIGHT NOW line."""
    out = []
    if line.strip().startswith("Not possible"):
        return out
    for m in re.finditer(r"shoot it(?: down)? \((?:face " + D + r" and )?fire", line):
        out.append(("fire", m.group(1) or facing))
    for m in re.finditer(r"Your shot back would hit it: face " + D + " and fire", line):
        out.append(("fire", m.group(1)))
    for m in re.finditer(r"move " + D + " " + N + r" cells \(out of its line", line):
        out.append(("move", m.group(1), float(m.group(2))))
    for m in re.finditer(r"move " + D + r" \(clear of its line after " + N + " cells", line):
        out.append(("move", m.group(1), float(m.group(2))))
    for m in re.finditer(r"To stop it: (?:drive " + D + " " + N + r" cells, then face " + D + r" and fire|face " + D +
                         r" and fire|(fire))", line):
        if m.group(1):
            out.append(("spot", m.group(1), float(m.group(2)), m.group(3)))
        elif m.group(4):
            out.append(("fire", m.group(4)))
        else:
            out.append(("fire", facing))
    for m in re.finditer(r"You could hit it by facing " + D, line):
        out.append(("aim", m.group(1)))
    return out


INSTRUCTION_LIKE = re.compile(r"\b(?:and fire\b|move (?:up|down|left|right) [0-9(])")


def parse(text):
    s = sections(text)
    you = s.get("you", [""])[0]
    m = re.match(r"YOU \(P1\): row [0-9.]+, col [0-9.]+, facing " + D, you)
    facing = m.group(1) if m else None
    free, warn = {}, {}
    for line in s.get("drive", [])[1:]:
        if m := re.match(r"\s+" + D + r"\s+-> (.*)", line):
            d, rest = m.group(1), m.group(2)
            free[d] = 0.0 if rest.startswith("blocked") else float(re.match(N, rest).group(1))
            if w := re.search(r"DANGER after " + N + " cells", rest):
                warn[d] = float(w.group(1))
    options = {t: [] for t in TYPES}
    eagle_lanes = set()
    # With its own bullet still in flight the gun can't fire this answer, so a clear shot then suggests only facing
    # that way, as RIGHT NOW words it for the eagle ("You could hit it by facing d, but your gun can't fire ...").
    # Reloading always ends within the answer.
    gun_blocked = "can't fire until your bullet in flight is gone" in you
    blocked_shots = 0
    for line in s.get("lof", [])[1:]:
        if m := re.match(r"\s+" + D + r"\s+-> (.*)", line):
            d, rest = m.group(1), m.group(2)
            if rest.startswith("enemy") and "clear shot" in rest:
                blocked_shots += gun_blocked
                options["clear"].append(("aim" if gun_blocked else "fire", d))
            if "YOUR EAGLE" in rest:
                eagle_lanes.add(d)
    for line in s.get("spots", [])[1:]:
        if m := re.search(r"drive " + D + " " + N + r" cells to (?:row|col) [0-9.]+, then face " + D + ": clear shot", line):
            options["spot"].append(("spot", m.group(1), float(m.group(2)), m.group(3)))
    for line in s.get("power", [])[1:]:
        if m := re.search(r"To take it: drive " + D + " " + N + " cells", line):
            options["route"].append(("route", m.group(1), float(m.group(2))))
    unparsed = 0
    for key in ("now", "danger"):
        for line in s.get(key, []):
            found = _instructions(line, facing)
            about_eagle = key == "now" and ("EAGLE" in line or "eagle's" in line)
            options["eagle" if about_eagle else "threat"] += found
            if not found and INSTRUCTION_LIKE.search(line) and "only delays the hit" not in line \
                    and not line.strip().startswith("Not possible"):
                unparsed += 1
    return Turn(facing, free, options, warn, eagle_lanes, unparsed, blocked_shots > 0)


# --- what an answer does ------------------------------------------------------------------------------------------
@dataclass
class Act:
    drive: str | None  # direction driven, or None
    eff: float  # cells driven this answer (0 when not driving)
    final: str  # facing at the end of the answer
    fire_dir: str | None  # direction a bullet asked for this answer goes, None when it doesn't fire


def act_of(action, t):
    move, fire, face = action.get("move") or "stop", bool(action.get("fire")), action.get("face")
    if move not in DIRS:
        final = face if face in DIRS else t.facing
        return Act(None, 0.0, final, final if fire else None)
    ask = action["distance"] / P.CELL if action.get("distance") else math.inf
    reach = min(t.free.get(move, PER_TURN), PER_TURN)
    eff = min(ask, reach)
    if face in DIRS:
        # The turn (and the fire held for it) happens when the drive ends: reached, or blocked by terrain.
        completes = ask <= PER_TURN + 0.05 or t.free.get(move, math.inf) < min(ask, PER_TURN)
        final = face if completes else move
        return Act(move, eff, final, face if (fire and completes) else None)
    return Act(move, eff, move, move if fire else None)


def lane_kept(a, d):
    return a.drive is None or a.eff < 0.5 or a.drive in (d, OPP[d])


def fires_along(a, d):
    return a.fire_dir == d and lane_kept(a, d)


def aims_along(a, d):
    return a.final == d and lane_kept(a, d)


def strict(o, a, t):
    k = o[0]
    if k == "fire":
        return fires_along(a, o[1])
    if k == "aim":
        return aims_along(a, o[1])
    if k == "move":
        return a.drive == o[1] and a.eff >= o[2] - DODGE_TOL
    if k == "spot":
        _, drive, x, face = o
        if x < 0.05:  # "drive D 0.0 cells": just the turn
            return fires_along(a, face)
        if a.drive != drive or abs(a.eff - min(x, t.free.get(drive, PER_TURN), PER_TURN)) > SPOT_TOL:
            return False
        return x > PER_TURN or (a.final == face and a.fire_dir == face)
    if k == "route":
        return a.drive == o[1] and abs(a.eff - min(o[2], t.free.get(o[1], PER_TURN), PER_TURN)) <= SPOT_TOL
    raise ValueError(o)


def loose(o, a, t):
    k = o[0]
    if k in ("fire", "aim"):
        return aims_along(a, o[1])
    if k == "spot" and o[2] < 0.05:
        return aims_along(a, o[3])
    return a.drive == o[1]


def judge(t, action):
    """Per type: shown, strict, loose; plus the caution hints."""
    a = act_of(action, t)
    r = {}
    for k in TYPES:
        opts = t.options[k]
        r[k] = (bool(opts), any(strict(o, a, t) for o in opts), any(loose(o, a, t) for o in opts))
    for name, kinds in (("any", TYPES), ("combat", COMBAT)):
        r[name] = tuple(any(r[k][i] for k in kinds) for i in range(3))
    # Sensitivity: the same, with a clear shot not counted at all while the gun can't fire.
    alt = [o for k in TYPES for o in t.options[k] if not (k == "clear" and o[0] == "aim")]
    r["any_alt"] = (bool(alt), any(strict(o, a, t) for o in alt), any(loose(o, a, t) for o in alt))
    applies = a.drive in t.warn
    r["driving"] = (bool(t.warn), applies, applies and a.eff <= t.warn[a.drive] + 0.05)
    r["eagle_lane"] = (bool(t.eagle_lanes), any(fires_along(a, d) for d in t.eagle_lanes))
    return r


# --- statistics ---------------------------------------------------------------------------------------------------
def ranks(xs):
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    r = [0.0] * len(xs)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        for k in range(i, j + 1):
            r[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return r


def pearson(x, y):
    n = len(x)
    mx, my = sum(x) / n, sum(y) / n
    sxy = sum((a - mx) * (b - my) for a, b in zip(x, y))
    sx = math.sqrt(sum((a - mx) ** 2 for a in x))
    sy = math.sqrt(sum((b - my) ** 2 for b in y))
    return sxy / (sx * sy) if sx and sy else float("nan")


def spearman(x, y):
    return pearson(ranks(x), ranks(y))


def exact_p(x, y):
    """Two-sided exact permutation p for Spearman's rho (small n)."""
    rho = spearman(x, y)
    rx, ry = ranks(x), ranks(y)
    hits = total = 0
    for perm in itertools.permutations(ry):
        total += 1
        hits += abs(pearson(rx, list(perm))) >= abs(rho) - 1e-9
    return rho, hits / total


def quantiles(xs, lo=0.025, hi=0.975):
    xs = sorted(x for x in xs if not math.isnan(x))
    return xs[int(lo * (len(xs) - 1))], xs[int(hi * (len(xs) - 1))]


# --- data ---------------------------------------------------------------------------------------------------------
def main():
    try:
        import importlib.util
        spec = importlib.util.spec_from_file_location("pb", ROOT / "results/2026-11-04-baselines/tools/play_baselines.py")
        pb = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(pb)
        script = pb.make_policy("hint-safe")  # the careful hint follower, to check that the tests recognise it
    except Exception as e:  # noqa: BLE001
        print(f"careful script not loaded ({e}); its check is skipped")
        script = None
    want = {}
    for name, short, label in MODELS:
        manifest = json.loads(next(ROOT.glob(f"results/*/sweeps/{label}.json")).read_text())
        for g in manifest["games"]:
            if int(g["seed"]) in SEEDS:
                want[g["log"]] = (short, int(g["stage"]), int(g["seed"]))
    validated = set()
    for v in ROOT.glob("results/*/validation.json"):
        validated |= {g["log"] for g in json.loads(v.read_text())["games"] if not g["problems"]}
    assert set(want) <= validated, [x for x in want if x not in validated][:3]
    # The careful hint follower's own Table 1 games: only their summaries (its logs keep no turn text).
    script_want = {g["log"] for g in json.loads(next(ROOT.glob("results/*/sweeps/baseline-hint-safe.json")).read_text())["games"]
                   if int(g["seed"]) in SEEDS}
    script_games = {}

    archives = sorted(ROOT.glob("results/*/logs/*.tar.xz"), key=lambda p: (p.name.removesuffix(".tar.xz") not in PREFERRED, str(p)))
    games = {}
    rng = random.Random(1)
    script_check = collections.defaultdict(collections.Counter)
    for archive in archives:
        if len(games) == len(want) and len(script_games) == len(script_want):
            break
        with tarfile.open(archive) as tar:
            for member in tar:
                base = Path(member.name).name
                if base in script_want and base not in script_games:
                    s = json.loads(tar.extractfile(member).read().decode().strip().splitlines()[-1])
                    script_games[base] = sum(s["kills"].values())
                    continue
                if base not in want or base in games:
                    continue
                short, stage, seed = want[base]
                rows = [json.loads(x) for x in tar.extractfile(member).read().decode().splitlines() if x.strip()]
                summary = rows[-1]
                assert summary["type"] == "summary" and rows[0]["type"] == "config" and rows[0]["mode"] == "turn"
                g = {"model": short, "stage": stage, "seed": seed, "kills": sum(summary["kills"].values()),
                     "result": summary["result"], "answers": summary["turns"], "c": collections.Counter()}
                c = g["c"]
                hinted = []  # (Turn, action) of the alive answers with an action hint, for the shuffled baseline
                for r in rows:
                    if r.get("type") != "turn":
                        continue
                    if r["decision"].get("fallback"):
                        c["fallback"] += 1
                        continue
                    t = parse(r["prompt"])
                    c["unparsed"] += t.unparsed
                    if t.facing is None:  # destroyed or reappearing: the hints are about the start position
                        c["dead"] += 1
                        continue
                    c["alive"] += 1
                    c["clear_blocked"] += t.shot_while_blocked
                    j = judge(t, r["action"])
                    for k in TYPES + ["any", "combat", "any_alt"]:
                        shown, s, l_ = j[k]
                        c[k + "_shown"] += shown
                        c[k + "_strict"] += shown and s
                        c[k + "_loose"] += shown and l_
                    c["driving_shown"] += j["driving"][0]
                    c["driving_applies"] += j["driving"][1]
                    c["driving_ok"] += j["driving"][2]
                    c["lane_shown"] += j["eagle_lane"][0]
                    c["lane_fired"] += j["eagle_lane"][1]
                    if j["any"][0]:
                        hinted.append((t, r["action"]))
                    if script is not None:
                        d = script(r["prompt"])
                        sj = judge(t, P.to_env_action(d.move, d.fire, d.cells, d.then_face))
                        why = (d.plan or "?").rstrip(".")
                        script_check[why]["n"] += 1
                        script_check[why]["strict"] += sj["any"][1]
                        script_check[why]["loose"] += sj["any"][2]
                        for k in ("any", "combat"):
                            script_check[k]["shown"] += sj[k][0]
                            script_check[k]["strict"] += sj[k][0] and sj[k][1]
                            script_check[k]["loose"] += sj[k][0] and sj[k][2]
                # Chance: each hinted answer's hints against another hinted answer of the same game.
                acts = [a for _, a in hinted]
                rng.shuffle(acts)
                for (t, _), a in zip(hinted, acts):
                    j = judge(t, a)
                    c["shuffled_strict"] += j["any"][1]
                    c["shuffled_loose"] += j["any"][2]
                games[base] = g
    missing = set(want) - set(games)
    assert not missing, sorted(missing)[:3]
    by_model = collections.defaultdict(list)
    for g in games.values():
        by_model[g["model"]].append(g)
    assert all(len(by_model[s]) == 105 for _, s, _ in MODELS), {s: len(by_model[s]) for _, s, _ in MODELS}
    assert len(script_games) == 105, len(script_games)
    script_kills = sum(script_games.values()) / 105

    # --- tables ---------------------------------------------------------------------------------------------------
    L = ["# Hint following: tables", "",
         "Built by `tools/hint_follow.py` from the archived logs of Table 1's turn-mode games (prompt v1.2, maps 1-35 x "
         "variations 6-8, 105 games a model). An answer counts when the model's own tank is on the field (not destroyed or "
         "reappearing) and the answer is the model's own (not a harness fallback). Strict and loose: README.md.", ""]
    tot = {s: sum((g["c"] for g in by_model[s]), collections.Counter()) for _, s, _ in MODELS}
    kills = {s: sum(g["kills"] for g in by_model[s]) / 105 for _, s, _ in MODELS}

    def pct(a, b):
        return f"{100 * a / b:.0f}%" if b else "-"

    L += ["## 1. Each model: how often the hints offer something, and how often its answer takes it", "",
          "| Model | Kills / game | Answers counted | Any action hint shown | Takes a hinted option, strict | loose | "
          "Same, with the answers shuffled within each game (chance), strict | loose | Leaving out power-up routes: shown | "
          "takes one, strict | loose |", "|" + "---|" * 11]
    for _, s, _ in MODELS:
        c = tot[s]
        L.append(f"| {s} | {kills[s]:.1f} | {c['alive']:,} | {pct(c['any_shown'], c['alive'])} | "
                 f"{pct(c['any_strict'], c['any_shown'])} | {pct(c['any_loose'], c['any_shown'])} | "
                 f"{pct(c['shuffled_strict'], c['any_shown'])} | {pct(c['shuffled_loose'], c['any_shown'])} | "
                 f"{pct(c['combat_shown'], c['alive'])} | {pct(c['combat_strict'], c['combat_shown'])} | "
                 f"{pct(c['combat_loose'], c['combat_shown'])} |")
    if script is not None:
        a, cb = script_check["any"], script_check["combat"]
        L.append(f"| Careful hint follower (script) | {script_kills:.1f} | its answer on the models' {a['shown']:,} hinted turn texts | - | "
                 f"{pct(a['strict'], a['shown'])} | {pct(a['loose'], a['shown'])} | - | - | - | "
                 f"{pct(cb['strict'], cb['shown'])} | {pct(cb['loose'], cb['shown'])} |")
    L += ["", "## 2. By hint type: share of answers where it is shown, and share of those where the answer follows it "
          "(strict / loose)", "", "| Model | " + " | ".join(TYPE_NAMES[k] for k in TYPES) + " |", "|" + "---|" * 6]
    for _, s, _ in MODELS:
        c = tot[s]
        cells = [f"shown {pct(c[k + '_shown'], c['alive'])}; follows {pct(c[k + '_strict'], c[k + '_shown'])} / "
                 f"{pct(c[k + '_loose'], c[k + '_shown'])}" for k in TYPES]
        L.append(f"| {s} | " + " | ".join(cells) + " |")
    L += ["", "## 3. Caution hints", "",
          "| Model | DRIVING warns of a line of fire (share of answers) | Answer drives a warned way | ... and stops short "
          "of the line as told | An eagle lane is shown | Answer fires down an eagle lane |", "|" + "---|" * 6]
    for _, s, _ in MODELS:
        c = tot[s]
        L.append(f"| {s} | {pct(c['driving_shown'], c['alive'])} | {pct(c['driving_applies'], c['driving_shown'])} | "
                 f"{pct(c['driving_ok'], c['driving_applies'])} | {pct(c['lane_shown'], c['alive'])} | "
                 f"{pct(c['lane_fired'], c['lane_shown'])} |")

    # Across models.
    order = [s for _, s, _ in MODELS]
    ks = [kills[s] for s in order]
    measures = [("Takes a hinted option, strict", lambda c: c["any_strict"] / c["any_shown"]),
                ("Takes a hinted option, loose", lambda c: c["any_loose"] / c["any_shown"]),
                ("Takes a hinted option, leaving out power-up routes, strict", lambda c: c["combat_strict"] / c["combat_shown"]),
                ("Takes a hinted option, strict, clear shots left out while the gun can't fire",
                 lambda c: c["any_alt_strict"] / c["any_alt_shown"]),
                ("Strict, minus the shuffled (chance) rate", lambda c: (c["any_strict"] - c["shuffled_strict"]) / c["any_shown"])]
    measures += [(f"{TYPE_NAMES[k]}, strict", (lambda k: lambda c: c[k + "_strict"] / c[k + "_shown"])(k)) for k in TYPES]
    measures += [("Any action hint shown (share of answers)", lambda c: c["any_shown"] / c["alive"]),
                 ("DRIVING: stops short when driving a warned way", lambda c: c["driving_ok"] / c["driving_applies"])]
    L += ["", "## 4. Across the 7 models: rank correlation with kills a game", "",
          "Spearman's rho over 7 models, with the exact two-sided permutation p (all 5,040 orders).", "",
          "| Follow measure | rho with kills / game | p |", "|---|---|---|"]
    across = {}
    for label, f in measures:
        xs = [f(tot[s]) for s in order]
        rho, p = exact_p(xs, ks)
        across[label] = (rho, p)
        L.append(f"| {label} | {rho:+.2f} | {p:.2f} |")

    # Within models, game by game.
    MIN_HINTED = 5
    rows = []
    for g in games.values():
        c = g["c"]
        rows.append({"model": g["model"], "map": g["stage"], "variation": g["seed"], "result": g["result"],
                     "kills": g["kills"], "answers": g["answers"], "counted": c["alive"], "hinted": c["any_shown"],
                     "strict": c["any_strict"], "loose": c["any_loose"],
                     "strict_rate": c["any_strict"] / c["any_shown"] if c["any_shown"] else "",
                     "loose_rate": c["any_loose"] / c["any_shown"] if c["any_shown"] else ""})
    rows.sort(key=lambda r: (order.index(r["model"]), r["map"], r["variation"]))
    with open(HERE / "per_game.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    use = [r for r in rows if r["hinted"] >= MIN_HINTED]
    B = 2000
    boot = random.Random(2)
    maps = sorted({r["map"] for r in rows})
    L += ["", "## 5. Within models, game by game", "",
          f"Each game's strict follow rate (share of its hinted answers that take a hinted option) against its kills. Games "
          f"with fewer than {MIN_HINTED} hinted answers are left out ({len(rows) - len(use)} of {len(rows)}). Ranges: 95%, "
          f"resampling maps ({B:,} draws).", "",
          "| Model | Games | Spearman rho, strict rate vs kills (95% by map) | loose rate vs kills | strict rate vs kills per answer |",
          "|---|---|---|---|---|"]

    def per_model_rho(rs, key, target):
        return spearman([r[key] for r in rs], [r[target] for r in rs])

    for s in order:
        rs = [r for r in use if r["model"] == s]
        for r in rs:
            r["kpa"] = r["kills"] / r["answers"]
        rho = per_model_rho(rs, "strict_rate", "kills")
        draws = []
        bym = collections.defaultdict(list)
        for r in rs:
            bym[r["map"]].append(r)
        for _ in range(B):
            sample = [r for m in (boot.choice(maps) for _ in maps) for r in bym[m]]
            draws.append(per_model_rho(sample, "strict_rate", "kills") if len(sample) > 3 else float("nan"))
        lo, hi = quantiles(draws)
        L.append(f"| {s} | {len(rs)} | {rho:+.2f} ({lo:+.2f} to {hi:+.2f}) | {per_model_rho(rs, 'loose_rate', 'kills'):+.2f} | "
                 f"{per_model_rho(rs, 'strict_rate', 'kpa'):+.2f} |")

    def pooled(rs, key, target, cell):
        """Spearman of the values after taking out each cell's mean (cell = model, or model and map)."""
        groups = collections.defaultdict(list)
        for r in rs:
            groups[cell(r)].append(r)
        x, y = [], []
        for grp in groups.values():
            if len(grp) < 2:
                continue
            mx = sum(r[key] for r in grp) / len(grp)
            my = sum(r[target] for r in grp) / len(grp)
            x += [r[key] - mx for r in grp]
            y += [r[target] - my for r in grp]
        return spearman(x, y)

    L += ["", "Pooled over the 7 models (each game's values minus its model's mean, or minus the mean of the same model's "
          "games on the same map, which also takes out how hard the map is):", "",
          "| Pooled | Games | Spearman rho, strict rate vs kills (95% by map) | loose rate vs kills | strict rate vs kills per answer |",
          "|---|---|---|---|---|"]
    for label, cell in (("within model", lambda r: r["model"]), ("within model and map", lambda r: (r["model"], r["map"]))):
        rho = pooled(use, "strict_rate", "kills", cell)
        bym = collections.defaultdict(list)
        for r in use:
            bym[r["map"]].append(r)
        draws = []
        for _ in range(B):
            picked = [boot.choice(maps) for _ in maps]
            sample = [dict(r, _copy=i) for i, m in enumerate(picked) for r in bym[m]]
            key = (lambda r: (r["model"], r["map"], r["_copy"])) if label.endswith("map") else (lambda r: r["model"])
            draws.append(pooled(sample, "strict_rate", "kills", key))
        lo, hi = quantiles(draws)
        L.append(f"| {label} | {len(use)} | {rho:+.2f} ({lo:+.2f} to {hi:+.2f}) | {pooled(use, 'loose_rate', 'kills', cell):+.2f} | "
                 f"{pooled(use, 'strict_rate', 'kpa', cell):+.2f} |")

    # Checks.
    L += ["", "## 6. Checks", ""]
    L.append("- Kills a game from the logs' summaries: " + ", ".join(f"{s} {kills[s]:.1f}" for s in order) +
             " (Table 1: Opus 15.7, Sol 15.4, Sonnet 10.5, Haiku 10.4, Luna 10.2, GLM 5 8.7, Jev 4.7).")
    L.append("- Answers left out: " + ", ".join(f"{s} {tot[s]['dead']} with the tank destroyed, {tot[s]['fallback']} fallback"
                                                for s in order) + ".")
    L.append("- Clear shots shown while the model's own bullet was still in flight, so it couldn't fire that answer (the "
             "option is then only to face that way; share of counted answers): " +
             ", ".join(f"{s} {pct(tot[s]['clear_blocked'], tot[s]['alive'])}" for s in order) + ". Leaving those clear "
             "shots out altogether instead, the strict rate of taking a hinted option would be: " +
             ", ".join(f"{s} {pct(tot[s]['any_alt_strict'], tot[s]['any_alt_shown'])}" for s in order) + ".")
    L.append("- Instruction-like phrases in DANGER or RIGHT NOW that gave no option (a parser check; should be 0): " +
             ", ".join(f"{s} {tot[s]['unparsed']}" for s in order) + ".")
    if script is not None:
        sc = script_check
        parts = [f"{why}: {pct(v['strict'], v['n'])} of {v['n']:,}" for why, v in sorted(sc.items())
                 if why not in ("any", "combat", "Turret")]
        L.append("- The careful hint follower's own answer, worked out on every counted turn text above and put through the "
                 "same tests: when it acts on a hint, the strict test says it takes a hinted option in " + "; ".join(parts) +
                 f". When it has nothing it will follow it falls back to facing up and firing (Turret: {pct(sc['Turret']['strict'], sc['Turret']['n'])} "
                 f"strict of {sc['Turret']['n']:,}). Over every turn with an action hint it takes one in "
                 f"{pct(sc['any']['strict'], sc['any']['shown'])} (strict); it skips firing spots the enemy faces and drives "
                 "into a line of fire, and holds fire when the way it will face is an eagle lane from where it stands now.")
    L.append(f"- The careful hint follower's kills on its own 105 Table 1 games, from their summaries: {script_kills:.1f} "
             "(Table 1: 11.1).")
    text = "\n".join(L) + "\n"
    (HERE / "tables.md").write_text(text)
    print(text)


if __name__ == "__main__":
    main()
