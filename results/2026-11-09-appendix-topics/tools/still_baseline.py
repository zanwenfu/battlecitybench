"""Standing still costs a life: what the rule would have done to each player's own base games (free: no model, no key;
replays on the engine; exploratory).

    nice -n 10 python3 results/2026-11-09-appendix-topics/tools/still_baseline.py      # from the repo root; under a minute

The seven players played the rule on 12 maps (variation 6) in two versions (results/2026-11-08-new-rules-2) and no
player lost a life to it. This tool asks what that shows for each player: would the player's base game on the same map
and variation, played exactly as it was, have lost a life to the rule?

1. Each base game is replayed from its logged answers with the rule on (180 frames). Until the rule first destroys the
   tank, the replay is the base game itself: the logged frame, position and score after every turn before that must
   match. A game counts when the replay loses a life to the rule. What happens after that life is not a base game any
   more, so only the first is counted.
2. Each base game is replayed again with the rule's count on and a limit that is never reached, to read the count at
   the start of every turn (what the turn line "Standing still: x s of 3 s." would have shown). Every turn must match
   the log, so the count changes nothing in the game.
3. Each game under the rule is replayed with its own settings: every turn must match its log, and the count at the
   start of every turn and the lives lost to the rule are read.
4. The log-only count of tools/still_summary.py there (answers in a row whose outcome line starts "stayed" or "now
   facing") is recomputed and must equal the columns of still-games.csv and still2-games.csv.
Writes outputs/still_baseline.txt beside tools/ and paper/acl/tables/tab_still.tex.
"""
import csv
import json
import sys
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parents[1] / "outputs"
RULES = ROOT / "results/2026-11-08-new-rules-2"
sys.path.insert(0, str(ROOT / "python"))
sys.path.insert(0, str(ROOT / "results/2026-11-08-limited-bullets/tools"))
from battle_city_bench.env import BattleCityEnv  # noqa: E402
from battle_city_bench.llm.seats import same_state, state_of  # noqa: E402
from read_paid import TABLE1, records  # noqa: E402

NAMES = {"claude-opus-5-5": "Opus", "global.openai.gpt-6.1-sol": "Sol", "claude-sonnet-5-5": "Sonnet", "claude-haiku-5-5": "Haiku",
         "global.openai.gpt-6-luna": "Luna", "zai.glm-5": "GLM", "jev-1.14.0": "Jev"}
VERSIONS = {"1.2-still": "still", "1.2-still2": "still2"}
LIMIT = 180        # frames: 3 s, the rule as played
NEVER = 10 ** 9    # a limit no game reaches: the count runs, the rule never acts
lines = []


def say(text=""):
    lines.append(text)
    print(text)


def stays(outcome):
    o = (outcome or "").strip()
    return o.startswith("stayed") or o.startswith("now facing")


def longest_by_choice(rows):
    run = best = 0
    for r in rows:
        if r.get("type") == "turn":
            run = run + 1 if stays(r.get("outcome")) else 0
            best = max(best, run)
    return best


# --- the games ------------------------------------------------------------------------------------------------------
rule = {}
for version, stem in VERSIONS.items():
    with tarfile.open(RULES / "logs" / f"{stem}-results.tar.xz") as tar:
        for m in tar:
            if m.isfile() and m.name.endswith(".jsonl") and "/paid/" in "/" + m.name:
                rows = records(tar.extractfile(m).read().decode())
                c = rows[0]
                if c.get("prompt_version") == version:
                    key = (version, c["model"], int(c["stage"]))
                    assert key not in rule and int(c["seed"]) == 6 and c["still_limit"] == LIMIT and c["decision_ticks"] == 30, m.name
                    rule[key] = rows
MAPS = sorted({s for _, _, s in rule})
assert len(rule) == 168 and len(MAPS) == 12 and all((v, m, s) in rule for v in VERSIONS for m in NAMES for s in MAPS)
wanted = {}
for model in NAMES:
    manifest = json.loads(next((ROOT / "results").glob(f"*/sweeps/{TABLE1[model]}.json")).read_text())
    for g in manifest["games"]:
        if int(g["stage"]) in MAPS and int(g["seed"]) == 6:
            wanted[g["log"]] = (model, int(g["stage"]))
base = {}
for archive in sorted((ROOT / "results").glob("*/logs/*.tar.xz")):
    with tarfile.open(archive) as tar:
        for member in tar:
            if member.name in wanted and wanted[member.name] not in base:
                base[wanted[member.name]] = records(tar.extractfile(member).read().decode())
assert len(base) == 84 and all((m, s) in base for m in NAMES for s in MAPS)
for rows in base.values():
    c = rows[0]
    assert c.get("still_limit") is None and c["decision_ticks"] == 30 and c.get("mode", "turn") == "turn" and c["players"] == ["agent"], c

# --- 4. the log-only count agrees with the saved tables ---------------------------------------------------------------
for version, stem in VERSIONS.items():
    saved = list(csv.DictReader((RULES / f"{stem}-games.csv").open()))
    assert len(saved) == 84
    short = {v: k for k, v in NAMES.items()}
    for row in saved:
        model, stage = short[row["model"]], int(row["map"])
        assert int(row["rule_longest_stay"]) == longest_by_choice(rule[(version, model, stage)]), row
        assert int(row["normal_longest_stay"]) == longest_by_choice(base[(model, stage)]), row


# --- the replays ----------------------------------------------------------------------------------------------------
def replay(env, rows, limit, stop_at_rule):
    """Play the logged answers again with the rule's count on. Returns (the turn in which the rule first took a life or
    None, the largest count at the start of a turn in frames, lives lost to the rule). Every turn must match the log;
    with stop_at_rule, every turn before the rule's first life."""
    config = rows[0]
    turns = [r for r in rows if r["type"] == "turn"]
    obs, _ = env.reset(stage=config["stage"], seed=config["seed"], players=config["players"], ticks_per_step=config["decision_ticks"],
                       max_ticks=int(config.get("max_seconds", 180) * 60), text=False, still_limit=limit)
    assert obs["players"][0].get("stillFrames") == 0
    longest = lost = 0
    for turn in turns:
        obs, _, _, _, info = env.step([turn["action"]])
        died = info["events"][0].get("stillDeaths", 0)
        lost += died
        if died and stop_at_rule:
            return turn, longest, lost
        assert same_state(turn["after"], state_of(obs)), (config["model"], config["stage"], turn["turn"], turn["after"], state_of(obs))
        longest = max(longest, obs["players"][0]["stillFrames"])
    return None, longest, lost


found = {}
with BattleCityEnv() as env:
    for key, rows in base.items():
        first, _, _ = replay(env, rows, LIMIT, True)
        none, longest, lost = replay(env, rows, NEVER, False)
        assert none is None and lost == 0
        # The two replays must agree: a count of 180 at the start of a turn means the rule would have acted by then.
        assert first is not None or longest < LIMIT, key
        found[key] = {"first": first, "longest": longest}
    under = {}
    for key, rows in rule.items():
        none, longest, lost = replay(env, rows, LIMIT, False)
        summary = rows[-1]
        assert summary["type"] == "summary" and lost == (summary.get("still_deaths") or 0), key
        assert longest < LIMIT, key
        under[key] = {"longest": longest, "lost": lost}

# --- the report -----------------------------------------------------------------------------------------------------
say("Standing still costs a life: each player's base games replayed with the rule on (12 maps, variation 6)")
say(f"Maps: {MAPS}. An answer plays 30 frames (0.5 s); the rule destroys a tank that has not moved for {LIMIT} frames (3 s).")
say("Checks passed: 84 base games and 168 games under the rule replay exactly; the count alone changes no base game; the")
say("log-only stretches equal still-games.csv and still2-games.csv.")
say()
table = {}
for model, name in NAMES.items():
    games = [found[(model, s)] for s in MAPS]
    hit = [(s, found[(model, s)]["first"]) for s in MAPS if found[(model, s)]["first"] is not None]
    by_choice = sum(longest_by_choice(base[(model, s)]) >= 6 for s in MAPS)
    rule_games = [under[(v, model, s)] for v in VERSIONS for s in MAPS]
    per_version = {v: max(under[(v, model, s)]["longest"] for s in MAPS) for v in VERSIONS}
    table[name] = {"hit": len(hit), "base_longest": max(g["longest"] for g in games), "rule_longest": max(g["longest"] for g in rule_games),
                   "rule_lost": sum(g["lost"] for g in rule_games)}
    say(f"{name}: the rule would have taken a life in {len(hit)} of 12 base games "
        f"(six answers in a row that stay by choice, the earlier count: {by_choice} of 12)")
    for s, turn in hit:
        say(f"    map {s}: first in turn {turn['turn']}, between {turn['tick'] / 60:.1f} s and {turn['after']['tick'] / 60:.1f} s of the game")
    say("    longest count at the start of a turn, each base game (s): " + ", ".join(f"{g['longest'] / 60:.1f}" for g in games))
    say(f"    under the rule: lives lost to it {table[name]['rule_lost']} in 24 games; longest count at the start of a turn "
        + ", ".join(f"{per_version[v] / 60:.1f} s ({v})" for v in VERSIONS))
say()
six = [n for n in table if n != "Jev"]
say(f"All seven players: {sum(t['hit'] for t in table.values())} of 84 base games; the six LLMs: {sum(table[n]['hit'] for n in six)} of 72.")
say(f"Lives lost to the rule in the 168 games under it: {sum(t['rule_lost'] for t in table.values())}.")
OUT.mkdir(exist_ok=True)
(OUT / "still_baseline.txt").write_text("\n".join(lines) + "\n")

FULL = {"Opus": "Claude Opus 5.5", "Sol": "GPT-6.1 Sol", "Sonnet": "Claude Sonnet 5.5", "Haiku": "Claude Haiku 5.5", "Luna": "GPT-6 Luna",
        "GLM": "GLM 5", "Jev": "Jev 1.14 (reference)"}
tex = [r"\begin{table}[t]", r"\centering", r"\small", r"\setlength{\tabcolsep}{4pt}", r"\begin{tabular}{@{}lrrrr@{}}", r"\toprule",
       r" & \multicolumn{2}{c}{Base game} & \multicolumn{2}{c}{Under the rule} \\", r"\cmidrule(lr){2-3}\cmidrule(lr){4-5}",
       r"Player & Games & Longest & Lives & Longest \\", r"\midrule"]
for name, t in table.items():
    if name == "Jev":
        tex.append(r"\midrule")
    tex.append(f"{FULL[name]} & {t['hit']} & {t['base_longest'] / 60:.1f} & {t['rule_lost']} & {t['rule_longest'] / 60:.1f} \\\\")
tex += [r"\bottomrule", r"\end{tabular}",
        r"\caption{Standing still costs a life: each player's own base games as the baseline. \emph{Games}: of the player's 12 "
        r"base games on the maps of the rule, those in which the rule would have destroyed the tank, found by replaying the "
        r"game with the rule on. \emph{Longest}: the longest time without moving, in seconds, read at the start of each "
        r"turn, over the 12 base games and over the 24 games under the rule (both versions); the rule acts at 3 seconds. "
        r"\emph{Lives}: lives lost to the rule in the 24 games.}", r"\label{tab:app-still}", r"\end{table}", ""]
(ROOT / "paper" / "acl" / "tables" / "tab_still.tex").write_text("\n".join(tex))
