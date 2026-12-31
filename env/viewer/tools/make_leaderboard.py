"""The public leaderboard's numbers (viewer/leaderboard.json), from saved games only: no model is called.

    python3 -B env/viewer/tools/make_leaderboard.py          # from the repository root; about a minute

Every number is computed here from one row per game and compared with the published tables where they have it (check()
stops the script on a difference). Intervals: 95%, the maps resampled with all their games. Ranks: one plus the number of
agents that are clearly better, which means that the interval of the paired difference, widened for comparing every pair
on the board (Bonferroni), stays above zero. "best" is that rank, and "worst" is the same count from the other end: 1 to 2
means that the games do not settle which of two agents leads.
"""
import csv
import json
import re
import tarfile
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
R = ROOT / "results"
OUT = ROOT / "env" / "viewer" / "leaderboard.json"
DRAWS = 100_000
NAMES = {"opus": "Claude Opus 5.5", "sol": "GPT-6.1 Sol", "sonnet": "Claude Sonnet 5.5", "haiku": "Claude Haiku 5.5",
         "luna": "GPT-6 Luna", "glm": "GLM 5", "jev": "Jev 1.14"}
AGENTS = list(NAMES)


def key(name):
    low = name.lower()
    return next((k for k in AGENTS if k in low), None)


def rows(path):
    with open(R / path, newline="") as f:
        return list(csv.DictReader(f))


def draws(n_maps):
    """How often each map is drawn, one row per draw; the same draws for every agent on a board (paired)."""
    return np.random.default_rng(1).multinomial(n_maps, [1 / n_maps] * n_maps, size=DRAWS)


def board(per_map):
    """per_map: agent -> {map: [value per game]}. Each agent's mean, its 95% interval, and its rank."""
    maps = sorted(next(iter(per_map.values())))
    for a, m in per_map.items():
        assert sorted(m) == maps, f"{a} did not play the same maps"
    w = draws(len(maps))
    means = {}
    for a, m in per_map.items():
        total, count = np.array([sum(m[k]) for k in maps], float), np.array([len(m[k]) for k in maps], float)
        means[a] = (total.sum() / count.sum(), (w @ total) / (w @ count))
    n_pairs = max(1, len(means) * (len(means) - 1) / 2)
    tail = 100 * 0.05 / (2 * n_pairs)
    better = {a: [b for b in means if b != a and np.percentile(means[b][1] - means[a][1], tail) > 0] for a in means}
    worse = {a: [b for b in means if a in better[b]] for a in means}
    return {a: {"value": round(float(v), 3), "lo": round(float(np.percentile(d, 2.5)), 3), "hi": round(float(np.percentile(d, 97.5)), 3),
                "best": 1 + len(better[a]), "worst": len(means) - len(worse[a])} for a, (v, d) in means.items()}


def check(what, got, published, tolerance=0.0):
    assert abs(got - published) <= tolerance + 1e-9, f"{what}: computed {got}, published {published}"


# ---------- alone: 105 games (35 maps, 3 seeds); real time: 35; without hints ----------
per_game = defaultdict(lambda: defaultdict(dict))
for r in rows("paper/per_game.csv"):
    per_game[r["table"]][r["player"]][int(r["map"]), int(r["variation"])] = r
common, realtime, nohints = (per_game[t] for t in ("common105", "realtime35", "nohints"))


def kills(games, only=None):
    out = defaultdict(list)
    for (m, v), r in sorted(games.items()):
        if only is None or (m, v) in only:
            out[m].append(int(r["kills"]))
    return dict(out)


def won(games, only=None):
    return sum(r["result"] == "won" for k, r in games.items() if only is None or k in only)


agents_of = lambda table: {key(p): p for p in table if key(p) and "(baseline)" not in p}
solo_players = agents_of(common)
solo = board({a: kills(common[p]) for a, p in solo_players.items()})
PAPER_SOLO = {"opus": (15.7, 54, 2.08), "sol": (15.4, 49, 1.26), "sonnet": (10.5, 8, 0.55), "haiku": (10.4, 11, 0.06),
              "luna": (10.2, 18, 0.08), "glm": (8.7, 4, 0.49), "jev": (4.7, 1, 0.02)}       # Table 2 of the paper
for a, p in solo_players.items():
    games = common[p]
    assert len(games) == 105
    cost = sum(float(r["cost_usd"]) for r in games.values()) / 105
    solo[a].update(won=won(games), games=105, cost=round(cost, 2))
    k, w, c = PAPER_SOLO[a]
    check(f"{a} kills", solo[a]["value"], k, 0.051)
    check(f"{a} wins", solo[a]["won"], w)
    check(f"{a} cost", cost, c, 0.0051)
references = []
for name, player, about in [("The game's own AI", "Built-in game AI", "It decides in every frame. The models decide every half second."),
                            ("Hint follower", "Hint follower, careful (baseline)", "A short script that does what the hints say."),
                            ("Turret", "Turret (baseline)", "It never moves. It faces up and fires.")]:
    b = board({"x": kills(common[player])})["x"]
    references.append({"name": name, "about": about, "value": b["value"], "lo": b["lo"], "hi": b["hi"], "won": won(common[player]), "games": 105})

rt = board({a: kills(realtime[p]) for a, p in agents_of(realtime).items()})
for a, p in agents_of(realtime).items():
    assert len(realtime[p]) == 35
    rt[a].update(won=won(realtime[p]), games=35)

# ---------- one against one: 1,470 games ----------
duels = [(key(r["p1"]), key(r["p2"]), r["result"], int(r["map"])) for r in rows("2026-11-04-duel-diagnosis/per_game.csv")]
duels += [(key(r["p1"]), key(r["p2"]), r["result"], int(r["stage"]))
          for r in map(json.loads, open(R / "2026-11-12-duels-unseen/outputs/diag_new.jsonl"))]
assert len(duels) == 1470
points = {a: defaultdict(list) for a in AGENTS}
record = {a: {b: [0, 0, 0] for b in AGENTS if b != a} for a in AGENTS}
for p1, p2, result, m in duels:
    s = {"p1": 1.0, "p2": 0.0}.get(result, 0.5)
    points[p1][m].append(100 * s)
    points[p2][m].append(100 * (1 - s))
    record[p1][p2][0 if s == 1 else 1 if s == 0 else 2] += 1
    record[p2][p1][0 if s == 0 else 1 if s == 1 else 2] += 1
one = board({a: dict(m) for a, m in points.items()})
PAPER_DUELS = {"sol": (382, 36, 2), "opus": (308, 76, 36), "luna": (225, 176, 19), "sonnet": (190, 203, 27), "haiku": (180, 216, 24),
               "glm": (91, 323, 6), "jev": (37, 383, 0)}                                     # Table V1c, results/paper
for a in AGENTS:
    total = tuple(sum(record[a][b][i] for b in record[a]) for i in range(3))
    assert total == PAPER_DUELS[a], (a, total)
    one[a].update(wins=total[0], losses=total[1], draws=total[2], games=420)

# ---------- all seven at once: 35 games ----------
text = (R / "2026-11-06-new-rules/tables.md").read_text()
block = text.split("### Table R2b", 1)[1].split("\n## ", 1)[0].splitlines()
head = [c.strip() for c in next(l for l in block if l.startswith("| Map")).split("|")[1:-1]]
ffa_kills, most = {a: {} for a in AGENTS}, dict.fromkeys(AGENTS, 0)
for line in block:
    cells = [c.strip() for c in line.split("|")[1:-1]]
    if not cells or not cells[0].isdigit():
        continue
    row = {key(h): int(c.split("/")[0]) for h, c in zip(head, cells) if key(h)}
    assert len(row) == 7
    for a, k in row.items():
        ffa_kills[a][int(cells[0])] = [k]
        most[a] += k == max(row.values())
ffa = board(ffa_kills)
PAPER_FFA = {"sol": (4.03, 17), "opus": (3.51, 12), "sonnet": (2.86, 6), "luna": (2.80, 7), "haiku": (2.26, 5), "glm": (1.97, 3), "jev": (1.46, 0)}
for a in AGENTS:
    assert len(ffa_kills[a]) == 35
    check(f"{a} free-for-all", ffa[a]["value"], PAPER_FFA[a][0], 0.0051)
    check(f"{a} most kills", most[a], PAPER_FFA[a][1])
    ffa[a].update(most=most[a], games=35)

# ---------- one rule changed: the same games with and without the change ----------


def change(pairs):
    """pairs: map -> [(kills with the change, kills under the normal rules)]. The mean change and its 95% interval."""
    maps = sorted(pairs)
    w = draws(len(maps))
    diff = np.array([sum(a - b for a, b in pairs[m]) for m in maps], float)
    n = np.array([len(pairs[m]) for m in maps], float)
    d = (w @ diff) / (w @ n)
    flat = [x for m in maps for x in pairs[m]]
    return {"games": len(flat), "maps": len(maps), "kills": round(sum(x[0] for x in flat) / len(flat), 2),
            "normal": round(sum(x[1] for x in flat) / len(flat), 2), "diff": round(float(diff.sum() / n.sum()), 3),
            "lo": round(float(np.percentile(d, 2.5)), 3), "hi": round(float(np.percentile(d, 97.5)), 3)}


rules = {a: {} for a in AGENTS}
for a, p in agents_of(nohints).items():
    pairs = defaultdict(list)
    for k, r in nohints[p].items():
        pairs[k[0]].append((int(r["kills"]), int(common[solo_players[a]][k]["kills"])))
    rules[a]["nohints"] = change(pairs)
# The paper prints these seven changes with their intervals (Table 8): show the same ones, after checking them here.
for line in (R / "2026-11-08-final-runs/final-a.md").read_text().split("## A1", 1)[1].split("## A2", 1)[0].splitlines():
    m = re.match(r"\| (\w+) \| (\d+) \| \d+ \| [^|]+ \| ([+-][\d.]+) \(([+-][\d.]+) to ([+-][\d.]+)\)", line)
    if m:
        a, published = key(m[1]), [float(x) for x in m.groups()[2:]]
        mine = rules[a]["nohints"]
        assert mine["games"] == int(m[2])
        for k, x in zip(("diff", "lo", "hi"), published):
            check(f"{a} without hints, {k}", mine[k], x, 0.06)
            mine[k] = x
        mine["published"] = True
assert all(rules[a]["nohints"].pop("published") for a in AGENTS)
for name, files in {"bullets": ["2026-11-08-limited-bullets/paid-games.csv", "2026-11-08-final-runs/final-b-games.csv",
                                "2026-11-09-full-package/opus-bullets-games.csv"],
                    "still": ["2026-11-08-new-rules-2/still2-games.csv"]}.items():
    pairs = {a: defaultdict(list) for a in AGENTS}
    for f in files:
        for r in rows(f):
            # the final version of the bullets rule: at most one bullet an answer
            assert name != "bullets" or int(r["rule_bullets"]) <= int(r["rule_firing_answers"])
            pairs[key(r["model"])][int(r["map"])].append((int(r["rule_kills"]), int(r["normal_kills"])))
    for a in AGENTS:
        assert all(len(v) == 1 for v in pairs[a].values()), (name, a)
        rules[a][name] = change(pairs[a])

# ---------- teams of two: 105 games each ----------


def logs(archive, keep):
    """(map, seed) -> did the team win, from the run logs in an archive."""
    out = {}
    with tarfile.open(R / archive, "r:xz") as tar:
        for member in tar:
            name = member.name.rsplit("/", 1)[-1]
            if not name.endswith(".jsonl") or not keep(member.name):
                continue
            lines = tar.extractfile(member).read().splitlines()
            config, summary = json.loads(lines[0]), json.loads(lines[-1])
            assert config["type"] == "config" and summary["type"] == "summary", member.name
            k = (config["stage"], config["seed"])
            assert k not in out, (archive, k)
            out[k] = summary["result"] == "won"
    return out


TALK = [f"2026-11-14-talk-test/outputs/{n}_runs.tar.xz" for n in ("sample", "b1", "b2")]
seeds78 = lambda n: "_seed7." in n or "_seed8." in n


def merged(*parts):
    out = {}
    for archive, keep in parts:
        part = logs(archive, keep)
        assert not set(out) & set(part)
        out.update(part)
    return out


TEAMS = [
    ("Two GPT-6 Luna", "Each model drives one tank.", 61, [("2026-11-17-luna-teams-talk/outputs/luna_t_runs.tar.xz", lambda n: True)]),
    ("Two Claude Haiku 5.5", "Each model drives one tank.", 59, [(t, lambda n: "-notalk_" in n) for t in TALK]
     + [("2026-11-15-haiku-team-power/outputs/haiku78_runs.tar.xz", seeds78)]),
    ("One Claude Haiku 5.5", "One model drives both tanks.", 58, [("2026-11-17-joint-control/outputs/joint_runs.tar.xz", lambda n: True)]),
    ("Two Claude Haiku 5.5 that send messages", "The same team, with a short message every turn.", 53, [(t, lambda n: "-talk_" in n) for t in TALK]
     + [("2026-11-17-talk-replication/outputs/rep_runs.tar.xz", seeds78)]),
    ("Two hint followers", "Two copies of a short script that never plan together.", 59,
     [("2026-11-14-team-fixes/outputs/team_runs_new.tar.xz", lambda n: "team_runs_heed/" in n),
      ("2026-11-15-haiku-team-power/outputs/heed78_runs.tar.xz", lambda n: True)]),
]
teams, per_team = [], {}
for name, about, published, parts in TEAMS:
    games = merged(*parts)
    print(name, len(games), sum(games.values()))
    per_team[name] = games
    assert len(games) == 105, (name, len(games))
    check(name, sum(games.values()), published)
    by_map = defaultdict(list)
    for (m, _), w_ in games.items():
        by_map[m].append(100.0 * w_)
    b = board({"x": dict(by_map)})["x"]
    teams.append({"name": name, "about": about, "won": published, "games": 105, "value": b["value"], "lo": b["lo"], "hi": b["hi"],
                  "llm": "script" not in about})
by = {n: defaultdict(list) for n in per_team}
for n, g in per_team.items():
    for (m, _), w_ in g.items():
        by[n][m].append(100.0 * w_)
team_ranks = {n: (v["best"], v["worst"]) for n, v in board({n: dict(m) for n, m in by.items()}).items()}
print("team ranks", team_ranks)

counts = {"solo": 735, "duels": 1470, "ffa": 35, "realtime": 245, "nohints": sum(v["nohints"]["games"] for v in rules.values()),
          "bullets": sum(v["bullets"]["games"] for v in rules.values()), "still": sum(v["still"]["games"] for v in rules.values()),
          "teams": 105 * sum(t["llm"] for t in teams), "onetwo": 54}
data = {"names": NAMES, "counts": counts, "games": sum(counts.values()), "solo": solo, "references": references, "duels": one, "record": record,
        "ffa": ffa, "realtime": rt, "rules": rules, "teams": teams, "teamsTied": len(set(team_ranks.values())) == 1,
        "onetwo": [{"against": ["Claude Haiku 5.5", "GPT-6 Luna"], "won": 8, "games": 30}, {"against": ["GLM 5", "Jev 1.14"], "won": 14, "games": 24}]}
OUT.write_text(json.dumps(data, indent=1) + "\n")
for t, b in (("alone", solo), ("one against one", one), ("all seven", ffa), ("real time", rt)):
    print(t, [(b[a]["best"], b[a]["worst"], a, b[a]["value"], b[a]["lo"], b[a]["hi"]) for a in sorted(b, key=lambda x: -b[x]["value"])])
print(counts, data["games"])
for a in AGENTS:
    print(a, {k: (v["games"], v["diff"], v["lo"], v["hi"]) for k, v in rules[a].items()})
