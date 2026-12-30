"""How often does each player do what the hints say? (free; no model; reads logged turn texts; exploratory, written after
three outside reviews of 9 Nov 2026, which asked what the base-game score measures given the hints.)

    nice -n 10 python3 results/2026-11-09-adaptation/tools/hint_agreement.py [PLAYER ...]     # from the repo root

Every base-game log stores the exact turn text the model read. The careful hint follower (the paper's scripted player,
"hint-safe" in results/2026-11-04-baselines/tools/play_baselines.py) reads only that text, so it can be asked what it
would have answered on every logged turn. On the turns where it follows a hint (not its fallback of facing up and
firing), we compare its answer with the player's logged answer:
- dodge (an incoming bullet, DANGER's ways out): agreement when the player takes any of the ways out listed, not only
  the one the script picks;
- every other hint (RIGHT NOW's instruction, a clear shot, the quickest firing spot, the first leg of a power-up route):
  agreement when the player's order goes the same way (the same drive direction, or for a turn in place the same final
  facing) and fires the same.
Per player: the share of hint turns on which it agrees, by kind of hint; the share of its answers on hint turns; and,
over its 105 base games, the rank correlation of a game's agreement with its kills. Writes outputs/hint_agreement.txt
(and, for all players, outputs/hint_agreement.csv, one row per game).
"""
import csv
import importlib.util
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
sys.path.insert(0, str(ROOT / "python"))
sys.path.insert(0, str(R / "2026-11-08-limited-bullets/tools"))
from battle_city_bench.llm.prompt import to_env_action  # noqa: E402
from read_paid import TABLE1, records  # noqa: E402

spec = importlib.util.spec_from_file_location("play_baselines", R / "2026-11-04-baselines/tools/play_baselines.py")
baselines = importlib.util.module_from_spec(spec)
spec.loader.exec_module(baselines)
careful = baselines.make_policy("hint-safe")
section = baselines.section

SHORT = {"claude-opus-5-5": "Opus", "global.openai.gpt-6.1-sol": "Sol", "claude-sonnet-5-5": "Sonnet", "claude-haiku-5-5": "Haiku",
         "global.openai.gpt-6-luna": "Luna", "zai.glm-5": "GLM", "jev-1.14.0": "Jev"}
KIND = {"Dodge.": "dodge", "Right now.": "right now", "Clear shot.": "clear shot", "Firing spot.": "firing spot", "Power-up.": "power-up"}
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


def ways_out(user):
    """Every way out DANGER lists (the careful script skips those that lead into a line of fire), as engine actions."""
    found = []
    for line in section(user, "DANGER"):
        if m := re.match(r"\s+Ways out: (.*)", line):
            for option in m.group(1).split("; "):
                if "but that puts you" in option:
                    continue
                decision = _one_option(option, user)
                if decision is not None:
                    found.append(decision)
    return found


def _one_option(option, user):
    """Read one DANGER option the way the script does, by giving the script a text with only that option."""
    text = "\n".join(l if not l.lstrip().startswith("Ways out:") else l.split("Ways out:")[0] + "Ways out: " + option
                     for l in user.split("\n"))
    decision = careful(text)
    if getattr(decision, "plan", "") != "Dodge.":
        return None
    return to_env_action(decision.move, decision.fire, decision.cells, decision.then_face)


players = sys.argv[1:] or list(SHORT.values())
wanted = {}
for model, label in TABLE1.items():
    if SHORT[model] not in players:
        continue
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
assert len(logs) == 105 * len(players), len(logs)

per_game = []
totals = defaultdict(Counter)
shuffle = random.Random(0)
for (player, stage, seed), rows in sorted(logs.items()):
    turns = [r for r in rows if r["type"] == "turn"]
    summary = rows[-1]
    assert summary["type"] == "summary"
    # Chance level: the same comparison with each turn's answer replaced by the answer of a random turn of the same game.
    others = [t["action"] for t in turns]
    agree = hint_turns = 0
    for turn in turns:
        user = turn.get("prompt")
        assert user, (player, stage, seed, turn["turn"])
        decision = careful(user)
        kind = KIND.get(decision.plan)
        totals[player]["answers"] += 1
        if kind is None:
            continue
        mine, chance = turn["action"], shuffle.choice(others)
        if kind == "dodge":
            ways = ways_out(user)
            ok = any(same_way(mine, way) for way in ways)
            ok_chance = any(same_way(chance, way) for way in ways)
        else:
            theirs = to_env_action(decision.move, decision.fire, decision.cells, decision.then_face)
            ok, ok_chance = same_way(mine, theirs), same_way(chance, theirs)
        hint_turns += 1
        agree += ok
        totals[player][kind] += 1
        totals[player][kind + " agree"] += ok
        totals[player]["chance"] += ok_chance
    kills = summary.get("kills")
    kills = sum(kills.values()) if isinstance(kills, dict) else kills
    per_game.append({"player": player, "map": stage, "variation": seed, "kills": kills, "hint_turns": hint_turns,
                     "agree": agree, "answers": len(turns)})
    totals[player]["hint turns"] += hint_turns
    totals[player]["agree"] += agree


def spearman(xs, ys):
    def ranks(v):
        order = sorted(range(len(v)), key=lambda i: v[i])
        r = [0.0] * len(v)
        i = 0
        while i < len(v):
            j = i
            while j + 1 < len(v) and v[order[j + 1]] == v[order[i]]:
                j += 1
            for k in range(i, j + 1):
                r[order[k]] = (i + j) / 2 + 1
            i = j + 1
        return r
    rx, ry = ranks(xs), ranks(ys)
    mx, my = sum(rx) / len(rx), sum(ry) / len(ry)
    num = sum((a - mx) * (b - my) for a, b in zip(rx, ry))
    den = (sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry)) ** 0.5
    return num / den if den else float("nan")


say("Agreement with the careful hint follower on the turns where it follows a hint (base games, 105 a player)")
say()
say(f"{'Player':7} {'hint turns':>10} {'agree':>6} {'chance':>7}  " + "  ".join(f"{k:>16}" for k in KIND.values()) + "   rho(agreement, kills) over games")
for player in players:
    t = totals[player]
    games = [g for g in per_game if g["player"] == player and g["hint_turns"] > 0]
    rho = spearman([g["agree"] / g["hint_turns"] for g in games], [g["kills"] for g in games])
    cells = "  ".join(f"{t[k + ' agree'] / t[k]:6.0%} of {t[k]:>6}" if t[k] else f"{'-':>16}" for k in KIND.values())
    say(f"{player:7} {t['hint turns'] / t['answers']:9.0%} {t['agree'] / t['hint turns']:6.0%} {t['chance'] / t['hint turns']:7.0%}  {cells}   {rho:+.2f}")
say()
say("hint turns: share of all answers on which the script follows a hint. agree: share of those on which the player's")
say("answer goes the same way and fires the same (for a dodge: takes any listed way out). chance: the same with each")
say("answer swapped for the answer of a random turn of the same game (the level the measure gives with no link to the hints).")
OUT.mkdir(exist_ok=True)
suffix = "" if not sys.argv[1:] else "_" + "_".join(players)
(OUT / f"hint_agreement{suffix}.txt").write_text("\n".join(lines) + "\n")
with open(OUT / f"hint_agreement{suffix}.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(per_game[0]))
    w.writeheader()
    w.writerows(per_game)
