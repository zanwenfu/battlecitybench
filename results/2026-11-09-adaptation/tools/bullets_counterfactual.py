"""Limited bullets: what each player's own unchanged play would have scored under the rule, and the gain from adapting
(free: no model, no key; replays on the engine; exploratory, written after three outside reviews of 9 Nov 2026).

    nice -n 10 python3 results/2026-11-09-adaptation/tools/bullets_counterfactual.py      # from the repo root; under a minute

The rule games (30 bullets for the game, one bullet an answer, the game ends once the last bullet is spent and none is
flying) were played on all 35 maps, variation 6, by the six LLMs and Jev: 245 games, each paired with the same player's
base game on the same map and variation. The reviewers asked how much of the score kept under the rule comes from
changing play, and how much the player would have kept anyway.

Two counterfactuals, both read from the player's own base game:
- cf1, the stock alone (exact): the base game replayed from its logged answers with `ammo=30`. While the base game had
  fired fewer than 30 bullets the replay is the base game itself (checked at every such turn against the log); once
  the gun is empty, the logged answers play on and the game ends as soon as no bullet is flying (the rule's own end).
  It changes nothing in the player's play except that it runs out of bullets.
- cf2, the stock stretched as if one bullet an answer (an upper bound): the rule's second part, one bullet an answer,
  makes a player that fires several bullets an answer spend its stock more slowly. The base game cannot be replayed
  under it, so cf2 takes the base game's kills up to its 30th answer that fired, plus the next 3 turns for bullets
  still flying. Every bullet of the base game counts in it, so it gives the unchanged play both the longer time and all
  its fire power, and overstates what unchanged play would score under the full rule.
The gain from adapting is rule kills minus the counterfactual's kills; with cf2 it is a lower bound. The share won back
is (rule - cf1) / (base - cf1) over all 35 maps: 0 when the player kept only what its unchanged play would have kept,
1 when it kept its whole base score. 95% intervals resample the 35 maps (10,000 draws, seed 0). Whether the gains differ
between the six LLMs: a permutation test that shuffles the six models' gains within each map (10,000 draws). Rank
correlations with base-game skill (kills a game over the 105 base games, results/paper/per_game.csv): exact over all
orderings. Writes outputs/bullets_counterfactual.txt and outputs/bullets_counterfactual.csv beside tools/.
"""
import csv
import itertools
import json
import random
import sys
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parents[1] / "outputs"
R = ROOT / "results"
sys.path.insert(0, str(ROOT / "python"))
sys.path.insert(0, str(R / "2026-11-08-limited-bullets/tools"))
from battle_city_bench.env import BattleCityEnv  # noqa: E402
from battle_city_bench.llm.seats import same_state, state_of  # noqa: E402
from read_paid import TABLE1, records  # noqa: E402

SHORT = {"claude-opus-5-5": "Opus", "global.openai.gpt-6.1-sol": "Sol", "claude-sonnet-5-5": "Sonnet", "claude-haiku-5-5": "Haiku",
         "global.openai.gpt-6-luna": "Luna", "zai.glm-5": "GLM", "jev-1.14.0": "Jev"}
TABLE3 = {"Claude Opus 5.5": "Opus", "gpt-6.1-sol": "Sol", "Claude Sonnet 5.5": "Sonnet", "Claude Haiku 5.5": "Haiku",
          "gpt-6-luna": "Luna", "GLM 5 (open weights)": "GLM", "TypeSafe Jev 1.14": "Jev"}
LLMS = ["Opus", "Sol", "Sonnet", "Haiku", "Luna", "GLM"]
STOCK = 30
FLIGHT = 3   # turns after cf2's last firing answer whose kills still count (bullets in flight)
lines = []


def say(text=""):
    lines.append(text)
    print(text)


# --- the 245 paired games, as the paper's tables read them ------------------------------------------------------------
paired = {}
for path in (R / "2026-11-08-limited-bullets/paid-games.csv", R / "2026-11-08-final-runs/final-b-games.csv",
             R / "2026-11-09-full-package/opus-bullets-games.csv"):
    for r in csv.DictReader(open(path)):
        key = (r["model"], int(r["map"]))
        assert key not in paired, key
        paired[key] = {"rule": float(r["rule_kills"]), "base": float(r["normal_kills"])}
MAPS = sorted({m for _, m in paired})
assert len(paired) == 245 and len(MAPS) == 35 and all((p, m) in paired for p in SHORT.values() for m in MAPS)

skill_sum, skill_n = {}, {}
for r in csv.DictReader(open(R / "paper/per_game.csv")):
    if r["table"] == "common105" and r["player"] in TABLE3:
        p = TABLE3[r["player"]]
        skill_sum[p] = skill_sum.get(p, 0) + float(r["kills"])
        skill_n[p] = skill_n.get(p, 0) + 1
assert all(skill_n[p] == 105 for p in SHORT.values())
SKILL = {p: skill_sum[p] / 105 for p in SHORT.values()}

# --- the base games (variation 6), found through each player's base-game record --------------------------------------
wanted = {}
for model, label in TABLE1.items():
    manifest = json.loads(next(R.glob(f"*/sweeps/{label}.json")).read_text())
    for g in manifest["games"]:
        if int(g["seed"]) == 6 and int(g["stage"]) in MAPS:
            wanted[g["log"]] = (SHORT[model], int(g["stage"]))
base = {}
for archive in sorted(R.glob("*/logs/*.tar.xz")):
    with tarfile.open(archive) as tar:
        for member in tar:
            if member.name in wanted and wanted[member.name] not in base:
                base[wanted[member.name]] = records(tar.extractfile(member).read().decode())
assert len(base) == 245, len(base)


def kills_of(obs):
    return sum(obs["players"][0]["kills"].values())


def replay(env, rows, ammo, base_shots=None):
    """The logged answers, with the stock on or off. Returns the kills at the end, the bullets fired, the turns played,
    the result, the turns played on after the log, and for each turn the bullets fired so far, the kills so far and
    whether the turn fired. With the stock on, every turn after which the base game had fired fewer bullets than the
    stock must match the log: up to there the two games are the same game."""
    config = rows[0]
    turns = [r for r in rows if r["type"] == "turn"]
    obs, _ = env.reset(stage=config["stage"], seed=config["seed"], players=config["players"], ticks_per_step=config["decision_ticks"],
                       max_ticks=int(config.get("max_seconds", 180) * 60), text=False, **({"ammo": ammo} if ammo else {}))
    shots, done, played = 0, False, 0
    counts, kills, fired = [], [], []
    info = {}
    for i, turn in enumerate(turns):
        obs, _, terminated, truncated, info = env.step([turn["action"]])
        played += 1
        n = info["events"][0]["shots"]
        shots += n
        counts.append(shots)
        kills.append(kills_of(obs))
        fired.append(n > 0)
        if ammo is None or base_shots[i] < ammo:
            # While the base game had fired fewer bullets than the stock, the game is the base game itself (at the last
            # bullet the rule can already end the game within the turn).
            assert same_state(turn["after"], state_of(obs)), (config["model"], config["stage"], turn["turn"])
        if terminated or truncated:
            done = True
            break
    extra = 0
    while ammo and not done and extra < 20:
        # The log ended (the base game ended) but bullets may still be flying: play on with no order until the rule ends it.
        obs, _, terminated, truncated, info = env.step([{"move": "stop", "fire": False}])
        extra += 1
        done = terminated or truncated
    assert done, (config["model"], config["stage"])
    return kills_of(obs), shots, played, info.get("result", obs.get("result")), extra, counts, kills, fired


rows_out = []
with BattleCityEnv() as env:
    for (player, stage), rows in sorted(base.items()):
        k_base, shots_base, _, res_base, _, counts, kills, fired = replay(env, rows, None)
        assert k_base == paired[(player, stage)]["base"], (player, stage, k_base, paired[(player, stage)]["base"])
        k_cf, shots_cf, played, res_cf, extra, _, _, _ = replay(env, rows, STOCK, counts)
        assert shots_cf <= STOCK
        firing = [i for i, f in enumerate(fired) if f]
        k_cf2 = k_base if len(firing) < STOCK else kills[min(firing[STOCK - 1] + FLIGHT, len(kills) - 1)]
        rows_out.append({"player": player, "map": stage, "base_kills": k_base, "base_shots": shots_base, "base_firing_answers": len(firing),
                         "base_result": res_base, "cf1_kills": k_cf, "cf1_result": res_cf, "cf1_turns": played, "cf1_played_on": extra,
                         "cf2_kills": k_cf2, "rule_kills": paired[(player, stage)]["rule"]})

OUT.mkdir(exist_ok=True)
with open(OUT / "bullets_counterfactual.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows_out[0]))
    w.writeheader()
    w.writerows(rows_out)
by = {(r["player"], r["map"]): r for r in rows_out}


def boot(stat, draws=10_000, seed=0):
    """95% interval of stat(maps) over maps resampled with replacement."""
    rng = random.Random(seed)
    vals = sorted(stat([MAPS[rng.randrange(35)] for _ in range(35)]) for _ in range(draws))
    return vals[int(0.025 * draws)], vals[int(0.975 * draws) - 1]


def mean_gain(player, cf):
    return lambda maps: sum(by[(player, m)]["rule_kills"] - by[(player, m)][cf] for m in maps) / len(maps)


def won_back(player):
    def stat(maps):
        room = sum(by[(player, m)]["base_kills"] - by[(player, m)]["cf1_kills"] for m in maps)
        return sum(by[(player, m)]["rule_kills"] - by[(player, m)]["cf1_kills"] for m in maps) / room if room > 0 else float("nan")
    return stat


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
    return num / den


def exact_p(xs, ys):
    """Two-sided exact p of Spearman's rho over every ordering of ys."""
    rho = spearman(xs, ys)
    perms = list(itertools.permutations(ys))
    return rho, sum(abs(spearman(xs, list(p))) >= abs(rho) - 1e-12 for p in perms) / len(perms)


say("Limited bullets: each player's own base game as the counterfactual (35 maps, variation 6; 245 base games)")
say("Checks passed: every base game replays to its logged kills; with the stock on, every turn before the 30th bullet")
say("matches the log; every replay with the stock on ends by the rule or with the base game.")
say()
say("Kills a game. cf1: the base game with the stock of 30 (exact replay). cf2: the base game up to its 30th firing answer")
say("+3 turns (as if one bullet an answer; an upper bound on unchanged play under the full rule). Gains: rule minus cf.")
say()
say(f"{'Player':7} {'skill':>6} {'base':>6} {'cf1':>6} {'cf2':>6} {'rule':>6}  {'gain over cf1 (95%)':<24} {'gain over cf2 (95%)':<24} {'share won back (95%)':<22} cut short")
summary = {}
for player in SHORT.values():
    rs = [by[(player, m)] for m in MAPS]
    b = sum(r["base_kills"] for r in rs) / 35
    c1 = sum(r["cf1_kills"] for r in rs) / 35
    c2 = sum(r["cf2_kills"] for r in rs) / 35
    k = sum(r["rule_kills"] for r in rs) / 35
    g1, g2, wb = mean_gain(player, "cf1_kills")(MAPS), mean_gain(player, "cf2_kills")(MAPS), won_back(player)(MAPS)
    l1, h1 = boot(mean_gain(player, "cf1_kills"))
    l2, h2 = boot(mean_gain(player, "cf2_kills"))
    cut = sum(r["cf1_kills"] < r["base_kills"] for r in rs)
    summary[player] = {"g1": g1, "g2": g2, "wb": wb, "l1": l1, "h1": h1, "l2": l2, "h2": h2, "base": b, "cf1": c1, "cf2": c2,
                       "rule": k, "cut_short": cut, "skill": SKILL[player]}
    if b - c1 >= 1:
        lw, hw = boot(won_back(player))
        summary[player].update(wb_lo=lw, wb_hi=hw)
        share = f"{wb:5.0%} ({lw:.0%} to {hw:.0%})"
    else:
        share = "not defined (the stock costs under 1 kill)"
    say(f"{player:7} {SKILL[player]:6.2f} {b:6.2f} {c1:6.2f} {c2:6.2f} {k:6.2f}  {g1:+5.2f} ({l1:+.2f} to {h1:+.2f})    "
        f"{g2:+5.2f} ({l2:+.2f} to {h2:+.2f})    {share:<22} {cut} of 35")
say()


def spread(gains):
    means = [sum(row) / len(row) for row in gains]
    mu = sum(means) / len(means)
    return sum((x - mu) ** 2 for x in means)


# Do the gains differ between the six LLMs? Shuffle the six gains within each map.
TESTS = {}
for cf in ("cf1_kills", "cf2_kills"):
    gains = [[by[(p, m)]["rule_kills"] - by[(p, m)][cf] for m in MAPS] for p in LLMS]
    observed = spread(gains)
    rng = random.Random(0)
    hits = 0
    for _ in range(10_000):
        cols = [rng.sample([gains[i][j] for i in range(6)], 6) for j in range(35)]
        if spread([[cols[j][i] for j in range(35)] for i in range(6)]) >= observed - 1e-12:
            hits += 1
    say(f"Do the six LLMs' gains over {cf[:3]} differ? Permutation within maps: p = {(hits + 1) / 10_001:.4f}")
    TESTS[f"differ_{cf[:3]}"] = (hits + 1) / 10_001
say()
# How much does the rule's second part (one bullet an answer) change play that does not adapt? The scripts never adapt,
# and they played the stock alone and the full rule on the same 105 practice games (variations 1-3, all 35 maps).
say("Play that does not adapt, under the stock alone and under the full rule (the scripts; 105 practice games each,")
say("results/2026-11-08-limited-bullets/per-game):")
SCRIPTS = R / "2026-11-08-limited-bullets/per-game"
largest = 0.0
for pol, label in (("turret", "never moves, fires every answer"), ("hint-safe", "careful hint follower"),
                   ("thrifty", "fires only at targets")):
    games = {}
    for kind in ("none", "30", "30-once"):
        games[kind] = {(g["stage"], g["seed"]): g for g in map(json.loads, open(SCRIPTS / f"{pol}-{kind}.jsonl"))}
    keys = sorted(set(games["none"]) & set(games["30"]) & set(games["30-once"]))
    assert len(keys) == 105, (pol, len(keys))
    mean = {kind: sum(games[kind][k]["kills"] for k in keys) / 105 for kind in games}
    largest = max(largest, mean["30-once"] - mean["30"])
    say(f"  {pol:9} ({label}): normal {mean['none']:.2f}, stock alone {mean['30']:.2f}, full rule {mean['30-once']:.2f}; "
        f"full minus stock alone {mean['30-once'] - mean['30']:+.2f}")
TESTS["one_bullet_largest"] = largest
say(f"The gain over cf1 less the largest of these ({largest:+.2f} kills a game), for each player:")
say("  " + "; ".join(f"{p} {summary[p]['g1'] - largest:+.2f} ({summary[p]['l1'] - largest:+.2f} to {summary[p]['h1'] - largest:+.2f})"
                     for p in SHORT.values()))
say()
for key, label in (("g1", "gain over cf1"), ("g2", "gain over cf2"), ("wb", "share won back")):
    rho6, p6 = exact_p([SKILL[p] for p in LLMS], [summary[p][key] for p in LLMS])
    allp = list(SHORT.values()) if key != "wb" else LLMS
    if key == "wb":
        say(f"Base-game skill and {label}: six LLMs rho = {rho6:+.2f} (exact p = {p6:.3f}); not defined for Jev")
        TESTS[f"rho_{key}"] = {"six": [rho6, p6]}
        continue
    rho7, p7 = exact_p([SKILL[p] for p in allp], [summary[p][key] for p in allp])
    say(f"Base-game skill and {label}: six LLMs rho = {rho6:+.2f} (exact p = {p6:.3f}); with Jev rho = {rho7:+.2f} (p = {p7:.3f})")
    TESTS[f"rho_{key}"] = {"six": [rho6, p6], "seven": [rho7, p7]}
(OUT / "bullets_counterfactual.txt").write_text("\n".join(lines) + "\n")
(OUT / "bullets_counterfactual.json").write_text(json.dumps({"players": summary, "tests": TESTS}, indent=1) + "\n")
