"""How games are lost in the base game: each lost life and each lost eagle, sorted by what the turn text had told the
player (free; no model; replays the logged base games; exploratory, written after three outside reviews of 9 Nov 2026,
which asked why four of the six LLMs score about what a tank that never moves scores).

    nice -n 10 python3 results/2026-11-09-adaptation/tools/how_games_are_lost.py      # from the repo root; about 2 min

Every base game (105 a player) is replayed from its logged answers to find the turns in which the player's tank was
destroyed (the engine's own count). Each lost life is sorted by the DANGER and DRIVING sections of the turn text the
player read before that answer (first match):
- a bullet already coming, no way out: DANGER said a bullet hits the tank this turn and "Ways out: none this turn";
- a bullet coming, took a way out / took none: DANGER listed ways out of an incoming bullet; the answer took one or not;
- an enemy aiming, did an option / did none: DANGER named an enemy facing the tank with a clear shot and listed what to do
  ("Safest", "Or", "Only way"); the answer did one of them or none;
- an enemy aiming, nothing to do listed: DANGER named such an enemy with no option the answer could take;
- in a named line of fire: no DANGER entry, but DRIVING said the tank stood in an enemy's line of fire, or the answer
  drove at least as far as DRIVING said it would enter one;
- no warning: DANGER said "none right now" and DRIVING named no line of fire for the answer.
An answer "takes" an option when it drives the same way (a move or drive option), or fires without driving and ends
facing the way the option says (a firing option).
Each lost eagle (the game's last turn when it ended as 'eagle') is sorted the same way by the eagle warning in RIGHT
NOW ("THE EAGLE COULD BE SHOT BEFORE YOUR NEXT ANSWER"): in the turn of the loss, only in one of the two turns before,
or not at all; and whether the answer did what that warning's own instruction said ("To stop it: ..."), when it gave one.
The eagle warning's instruction is read with the careful hint follower's own parser (results/2026-11-04-baselines).
Writes outputs/how_games_are_lost.txt and outputs/lost_lives.csv (one row per lost life or eagle) beside tools/.
"""
import csv
import importlib.util
import json
import re
import sys
import tarfile
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
R = ROOT / "results"
OUT = Path(__file__).resolve().parents[1] / "outputs"
sys.path.insert(0, str(ROOT / "python"))
sys.path.insert(0, str(R / "2026-11-08-limited-bullets/tools"))
from battle_city_bench.env import BattleCityEnv  # noqa: E402
from battle_city_bench.llm.prompt import CELL, to_env_action  # noqa: E402
from battle_city_bench.llm.seats import same_state, state_of  # noqa: E402
from read_paid import TABLE1, records  # noqa: E402

spec = importlib.util.spec_from_file_location("play_baselines", R / "2026-11-04-baselines/tools/play_baselines.py")
baselines = importlib.util.module_from_spec(spec)
spec.loader.exec_module(baselines)
careful = baselines.make_policy("hint-safe")
section = baselines.section

SHORT = {"claude-opus-5-5": "Opus", "global.openai.gpt-6.1-sol": "Sol", "claude-sonnet-5-5": "Sonnet", "claude-haiku-5-5": "Haiku",
         "global.openai.gpt-6-luna": "Luna", "zai.glm-5": "GLM", "jev-1.14.0": "Jev"}
LIFE = ["a bullet already coming, no way out", "a bullet coming, took a way out", "a bullet coming, took none",
        "an enemy aiming, did an option", "an enemy aiming, did none", "an enemy aiming, nothing to do listed",
        "in a named line of fire", "no warning"]
EAGLE = ["warned in the turn of the loss", "warned only in the two turns before", "no warning"]
EAGLE_WARNING = "THE EAGLE COULD BE SHOT BEFORE YOUR NEXT ANSWER"
lines = []


def say(text=""):
    lines.append(text)
    print(text)


def same_way(mine, theirs):
    """The same drive direction, or for a turn in place the same final facing, and the same fire order."""
    if bool(mine.get("fire")) != bool(theirs.get("fire")):
        return False
    if theirs["move"] == "stop":
        return mine.get("move") == "stop" and mine.get("face") == theirs.get("face")
    return mine.get("move") == theirs["move"]


def takes(option, action, facing):
    """Does the answer take this option? A move or drive option: the same direction. A firing option: fires without
    driving and ends facing the way the option says (or the way the tank already faces)."""
    option = option.strip()
    if m := re.match(r"(?:shoot it down \()?(?:shoot it \()?face (up|down|left|right) and fire", option):
        return bool(action.get("fire")) and action.get("move") == "stop" and (action.get("face") or facing) == m.group(1)
    if re.match(r"(?:shoot it(?: down)? \()?fire", option):
        return bool(action.get("fire")) and action.get("move") == "stop" and (action.get("face") or facing) == facing
    if m := re.match(r"(?:move|drive) (up|down|left|right)", option):
        return action.get("move") == m.group(1)
    return None


def life_case(user, action):
    facing = re.search(r"YOU \(P1\): row [0-9.]+, col [0-9.]+, facing (up|down|left|right)", user)
    facing = facing.group(1) if facing else None
    danger = section(user, "DANGER")
    incoming = [i for i, l in enumerate(danger) if "bullet is coming at you" in l]
    if incoming:
        ways = [l for l in danger if l.strip().startswith("Ways out:")]
        options = [o for l in ways for o in l.split("Ways out:", 1)[1].strip().rstrip(".").split("; ")]
        options = [o for o in options if not o.startswith("none")]
        if not options:
            return LIFE[0]
        return LIFE[1] if any(takes(o, action, facing) for o in options) else LIFE[2]
    aiming = [l for l in danger if "is facing you with a clear shot" in l]
    if aiming:
        options = []
        for l in danger:
            if m := re.match(r"\s+(?:Safest|Or|Only way): (.*?)(?::\s|$)", l):
                options.append(m.group(1))
        known = [o for o in options if takes(o, action, facing) is not None]
        if not known:
            return LIFE[5]
        return LIFE[3] if any(takes(o, action, facing) for o in known) else LIFE[4]
    driving = section(user, "DRIVING")
    if any("you are IN enemy" in l for l in driving):
        return LIFE[6]
    move = action.get("move")
    for l in driving:
        if (m := re.match(r"\s+(up|down|left|right)\s+-> .*DANGER after ([0-9.]+) cells", l)) and m.group(1) == move:
            drive = action.get("distance")
            if drive is None or drive / CELL >= float(m.group(2)) - 1e-9:
                return LIFE[6]
    return LIFE[7]


wanted = {}
for model, label in TABLE1.items():
    manifest = json.loads(next(R.glob(f"*/sweeps/{label}.json")).read_text())
    for g in manifest["games"]:
        if int(g["seed"]) in (6, 7, 8):
            wanted[g["log"]] = (SHORT[model], int(g["stage"]), int(g["seed"]))
logs = {}
for archive in sorted(R.glob("*/logs/*.tar.xz")):
    with tarfile.open(archive) as tar:
        for member in tar:
            if member.name in wanted and wanted[member.name] not in logs:
                logs[wanted[member.name]] = records(tar.extractfile(member).read().decode())
assert len(logs) == 735, len(logs)

cases = []
with BattleCityEnv() as env:
    for (player, stage, seed), rows in sorted(logs.items()):
        config, summary = rows[0], rows[-1]
        turns = [r for r in rows if r["type"] == "turn"]
        obs, _ = env.reset(stage=config["stage"], seed=config["seed"], players=config["players"], ticks_per_step=config["decision_ticks"],
                           max_ticks=int(config.get("max_seconds", 180) * 60), text=False)
        lost = 0
        for i, turn in enumerate(turns):
            obs, _, _, _, info = env.step([turn["action"]])
            assert same_state(turn["after"], state_of(obs)), (player, stage, seed, turn["turn"])
            for _ in range(info["events"][0]["deaths"]):
                lost += 1
                cases.append({"player": player, "map": stage, "variation": seed, "turn": turn["turn"], "what": "life",
                              "case": life_case(turn["prompt"], turn["action"]), "followed": ""})
        assert lost == summary.get("lives_lost", lost), (player, stage, seed, lost, summary.get("lives_lost"))
        if summary.get("result") == "eagle":
            last = turns[-1]
            now = EAGLE_WARNING in last["prompt"]
            before = any(EAGLE_WARNING in t["prompt"] for t in turns[-3:-1])
            case = EAGLE[0] if now else EAGLE[1] if before else EAGLE[2]
            followed = ""
            if now and re.search(r"To stop it: ", "\n".join(section(last["prompt"], "RIGHT NOW"))):
                decision = careful(last["prompt"])
                if decision.plan == "Right now.":
                    followed = same_way(last["action"], to_env_action(decision.move, decision.fire, decision.cells, decision.then_face))
            cases.append({"player": player, "map": stage, "variation": seed, "turn": last["turn"], "what": "eagle",
                          "case": case, "followed": followed})

OUT.mkdir(exist_ok=True)
with open(OUT / "lost_lives.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(cases[0]))
    w.writeheader()
    w.writerows(cases)

say("How lives and eagles are lost in the base game (105 games a player; every game replayed; lives counted by the engine)")
say()
say("Lost lives, by what the turn text before the fatal answer said (share of the player's lost lives):")
say(f"{'Player':7} {'lives':>6} {'a game':>7}  " + "  ".join(f"{c:>{max(len(c), 6)}}" for c in LIFE))
for player in SHORT.values():
    mine = [c for c in cases if c["player"] == player and c["what"] == "life"]
    count = Counter(c["case"] for c in mine)
    say(f"{player:7} {len(mine):6} {len(mine) / 105:7.2f}  " + "  ".join(f"{count[c] / len(mine):>{max(len(c), 6)}.0%}" for c in LIFE))
say()
say("Lost eagles, by the eagle warning in RIGHT NOW:")
say(f"{'Player':7} {'eagles':>6}  " + "  ".join(f"{c:>36}" for c in EAGLE) + "   did what the warning said (of those it told)")
for player in SHORT.values():
    mine = [c for c in cases if c["player"] == player and c["what"] == "eagle"]
    count = Counter(c["case"] for c in mine)
    told = [c for c in mine if c["followed"] != ""]
    did = sum(1 for c in told if c["followed"] is True)
    say(f"{player:7} {len(mine):6}  " + "  ".join(f"{count[c]:>36}" for c in EAGLE) + f"   {did} of {len(told)}")
(OUT / "how_games_are_lost.txt").write_text("\n".join(lines) + "\n")

# Lives lost a game in each case, with 95% intervals that resample the 35 maps (each map's three variations together).
import random  # noqa: E402

say()
say("Lives lost a game, by case (95% CI over maps):")
for case in ("in a named line of fire", "no warning", "an enemy aiming, did an option", "a bullet already coming, no way out"):
    parts = []
    for player in SHORT.values():
        by_map = defaultdict(int)
        for c in cases:
            if c["player"] == player and c["what"] == "life" and c["case"] == case:
                by_map[c["map"]] += 1
        per_map = [by_map[m] / 3 for m in range(1, 36)]
        rng = random.Random(0)
        boots = sorted(sum(per_map[rng.randrange(35)] for _ in range(35)) / 35 for _ in range(10_000))
        parts.append(f"{player} {sum(per_map) / 35:.2f} ({boots[250]:.2f}-{boots[9749]:.2f})")
    say(f"  {case}: " + "; ".join(parts))
(OUT / "how_games_are_lost.txt").write_text("\n".join(lines) + "\n")
