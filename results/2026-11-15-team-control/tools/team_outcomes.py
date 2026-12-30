"""Can the team score see coordination? Part A and the measures of Part B of research_notes/team_control_plan_2026-11-15.md
(free; reads saved game records only; no model, no replay).

    python3 -I results/2026-11-15-team-control/tools/team_outcomes.py [OUT]      # repo root

Teams with game records (maps 1-35, variation 6): the Haiku pair and the Jev pair (2 Nov), the careful, heeding and
splitting script teams (14 Nov), the talk test's two Haiku arms (15 Nov), and the guard-and-hunt and focus script teams
(15 Nov). The game's own AI as a pair has summaries only (no kill times). Alone: results/paper/per_game.csv (table
common105, variation 6).
Per game: team kills (both tanks); won; eagle lost; both tanks out; lives lost; seconds to clear (the game's seconds if
won, else 180, the limit); team kills by 30 s and by 45 s of game time (a kill counts at the end of the turn it happened
in); capped (19 or 20 kills). Comparisons are paired by map; 95% intervals with the maps resampled (10,000 draws,
seed 1); the smallest difference 35 maps can detect: (1.96 + 0.84) x SD of the paired differences / sqrt(35).
"""
import csv
import importlib.util
import json
import random
import re
import statistics
import sys
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
R = ROOT / "results"
KILL = re.compile(r"destroyed (\d+) enem")
STAGE = re.compile(r"_stage(\d+)_seed6\.jsonl$")
LIMIT = 180.0
_spec = importlib.util.spec_from_file_location("talk_report", R / "2026-11-14-talk-test/tools/talk_report.py")
TR = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(TR)  # the same-target measure and its chance, as in results/2026-11-14-team-fixes/tools/team_more.py
SOURCES = [  # name, archive, member filter
    ("Haiku x2", R / "2026-11-02-team/logs/team-haiku.tar.xz", lambda n: True),
    ("Jev x2", R / "2026-11-02-team/logs/team-jev.tar.xz", lambda n: True),
    ("careful scripts", R / "2026-11-14-group-additions/outputs/team_script_runs.tar.xz", lambda n: True),
    ("heeding scripts", R / "2026-11-14-team-fixes/outputs/team_runs_new.tar.xz", lambda n: n.startswith("team_runs_heed/")),
    ("splitting scripts", R / "2026-11-14-team-fixes/outputs/team_runs_new.tar.xz", lambda n: n.startswith("team_runs_split/")),
    ("guard and hunt", R / "2026-11-15-team-control/outputs/team_runs_ctl.tar.xz", lambda n: n.startswith("team_runs_guard/")),
    ("focus fire", R / "2026-11-15-team-control/outputs/team_runs_ctl.tar.xz", lambda n: n.startswith("team_runs_focus/")),
]
TALK = [R / "2026-11-14-talk-test/outputs" / f for f in ("sample_runs.tar.xz", "b1_runs.tar.xz", "b2_runs.tar.xz")]
ALONE = {"Haiku x2": "Claude Haiku 5.5", "Jev x2": "TypeSafe Jev 1.14", "game AI x2": "Built-in game AI",
         "careful scripts": "Hint follower, careful (baseline)", "heeding scripts": "Hint follower, careful (baseline)",
         "splitting scripts": "Hint follower, careful (baseline)", "guard and hunt": "Hint follower, careful (baseline)",
         "focus fire": "Hint follower, careful (baseline)", "Haiku x2, talk test, no talk": "Claude Haiku 5.5",
         "Haiku x2, talk test, talk": "Claude Haiku 5.5"}


def measure(lines):
    recs = [json.loads(x) for x in lines if x.strip()]
    turns = [r for r in recs if r["type"] == "turn"]
    s = next(r for r in recs if r["type"] == "summary")
    kills = sum(s["kills"].values()) + sum((s.get("p2") or {}).get("kills", {}).values())
    by = {30: 0, 45: 0}
    counted = 0
    both = same = 0
    chance = 0.0
    for t in turns:
        t1, t2 = TR.GT.target(t.get("prompt"), t.get("decision")), TR.GT.target(t["p2"].get("prompt"), t["p2"].get("decision"))
        if t1 and t2:
            o1, o2 = TR.offered(t.get("prompt")), TR.offered(t["p2"].get("prompt"))
            both += 1
            same += t1 == t2
            chance += len(o1 & o2) / (len(o1) * len(o2)) if o1 and o2 else 0.0
        end = (t.get("after") or {}).get("tick", t["tick"] + 30)
        n = sum(int(m.group(1)) for part in (t, t["p2"]) for m in KILL.finditer(part.get("outcome") or ""))
        counted += n
        for cut in by:
            if end <= cut * 60:
                by[cut] += n
    deaths = s["deaths"] + ((s.get("p2") or {}).get("deaths") or 0)
    return int(recs[0]["stage"]), {
        "kills": kills, "won": s["result"] == "won", "eagle": s["result"] == "eagle", "dead": s["result"] == "dead",
        "lives": deaths, "seconds": s["game_seconds"], "clear": s["game_seconds"] if s["result"] == "won" else LIMIT,
        "k30": by[30], "k45": by[45], "capped": kills >= 19, "match": counted == kills,
        "both": both, "same": same, "chance": chance}


def load():
    teams = {}
    for name, archive, keep in SOURCES:
        if not archive.exists():
            print(f"(no records yet for {name}: {archive.name})")
            continue
        with tarfile.open(archive) as tar:
            for m in tar.getmembers():
                if m.isfile() and STAGE.search(m.name) and keep(m.name):
                    stage, g = measure(tar.extractfile(m).read().decode().splitlines())
                    teams.setdefault(name, {})[stage] = g
    for archive in TALK:
        with tarfile.open(archive) as tar:
            for m in tar.getmembers():
                if m.isfile() and STAGE.search(m.name):
                    arm = "talk" if "-talk_" in m.name else "no talk"
                    stage, g = measure(tar.extractfile(m).read().decode().splitlines())
                    teams.setdefault(f"Haiku x2, talk test, {arm}", {})[stage] = g
    for r in map(json.loads, open(R / "2026-11-02-team/autopilot-team-35.jsonl")):
        teams.setdefault("game AI x2", {})[int(r["stage"])] = {
            "kills": r["kills"], "won": r["result"] == "won", "eagle": r["result"] == "eagle", "dead": r["result"] == "dead",
            "lives": r["lives_lost"], "seconds": r["game_seconds"],
            "clear": r["game_seconds"] if r["result"] == "won" else LIMIT, "k30": None, "k45": None,
            "capped": r["kills"] >= 19, "match": True, "both": None, "same": None, "chance": None}
    alone = {}
    for r in csv.DictReader(open(R / "paper/per_game.csv")):
        if r["table"] == "common105" and r["variation"] == "6":
            alone.setdefault(r["player"], {})[int(r["map"])] = float(r["kills"])
    return teams, alone


def boot(maps, fn, n=10_000):
    rnd = random.Random(1)
    xs = sorted(fn([maps[rnd.randrange(len(maps))] for _ in maps]) for _ in range(n))
    return xs[int(0.025 * n)], xs[int(0.975 * n) - 1]


def main(out=None):
    teams, alone = load()
    maps = list(range(1, 36))
    for name, t in teams.items():
        assert sorted(t) == maps, (name, sorted(t))
    L = ["Can the team score see coordination? Maps 1-35, variation 6; one game a map and team.", ""]
    mismatch = {n: sum(not g["match"] for g in t.values()) for n, t in teams.items()}
    L.append("Kills counted from the turn outcomes match each game's summary in every game: "
             + ("yes" if not any(mismatch.values()) else f"NO {mismatch}"))
    L += ["", "A2-A3. Each team's outcomes (35 games):",
          f"  {'team':30}{'kills':>6}{'won':>5}{'eagle lost':>11}{'both out':>9}{'lives lost':>11}{'s to clear*':>12}"
          f"{'kills by 30 s':>14}{'by 45 s':>9}{'at 19-20 kills':>15}{'won at 19-20':>13}"]
    mean = lambda xs: statistics.mean(xs)  # noqa: E731
    order = ["Haiku x2", "Haiku x2, talk test, no talk", "Haiku x2, talk test, talk", "Jev x2", "game AI x2",
             "careful scripts", "heeding scripts", "splitting scripts", "guard and hunt", "focus fire"]
    for name in [n for n in order if n in teams]:
        g = [teams[name][m] for m in maps]
        wins = [x for x in g if x["won"]]
        k30 = f"{mean([x['k30'] for x in g]):>14.2f}" if g[0]["k30"] is not None else f"{'-':>14}"
        k45 = f"{mean([x['k45'] for x in g]):>9.2f}" if g[0]["k45"] is not None else f"{'-':>9}"
        L.append(f"  {name:30}{mean([x['kills'] for x in g]):>6.2f}{sum(x['won'] for x in g):>5}{sum(x['eagle'] for x in g):>11}"
                 f"{sum(x['dead'] for x in g):>9}{mean([x['lives'] for x in g]):>11.2f}{mean([x['clear'] for x in g]):>12.1f}"
                 f"{k30}{k45}{100 * sum(x['capped'] for x in g) / 35:>14.0f}%"
                 f"{(100 * sum(x['capped'] for x in wins) / len(wins)) if wins else float('nan'):>12.0f}%")
    L.append("  * seconds to clear: the game's seconds if won, else 180 (the limit); lower is better.")

    L += ["", "Same target: on turns where both teammates go for an enemy, the share where it is the same one, against "
          "chance (each picking at random among the enemies its own text offers); above chance with its 95% interval:"]
    for name in [n for n in order if n in teams and teams[n][1]["both"] is not None]:
        g = [teams[name][m] for m in maps]
        both = sum(x["both"] for x in g)
        above = lambda ms, name=name: (100 * (sum(teams[name][m]["same"] for m in ms) - sum(teams[name][m]["chance"] for m in ms))  # noqa: E731
                                       / max(1, sum(teams[name][m]["both"] for m in ms)))
        lo, hi = boot(maps, above)
        L.append(f"  {name:30} same {100 * sum(x['same'] for x in g) / both:5.1f}%  chance {100 * sum(x['chance'] for x in g) / both:5.1f}%"
                 f"  above chance {above(maps):+5.1f} ({lo:+.1f} to {hi:+.1f})  turns {both}")

    L += ["", "A1. The second teammate's gain (team kills minus the same player alone on the map), Haiku x2 minus each "
          "reference, paired by map (95%; the upper end is the largest advantage over the reference not ruled out):"]
    gain = lambda name, m: teams[name][m]["kills"] - alone[ALONE[name]][m]  # noqa: E731
    for ref in ("careful scripts", "heeding scripts", "splitting scripts", "game AI x2"):
        d = lambda ms, ref=ref: mean([gain("Haiku x2", m) - gain(ref, m) for m in ms])  # noqa: E731
        lo, hi = boot(maps, d)
        sd = statistics.stdev([gain("Haiku x2", m) - gain(ref, m) for m in maps])
        L.append(f"  minus {ref:20} {d(maps):+.2f} ({lo:+.2f} to {hi:+.2f}) kills a game; detectable with 35 maps: "
                 f"{(1.96 + 0.84) * sd / 35 ** 0.5:.2f}")

    L += ["", "B and A4. Paired by map against the heeding scripts (the same base script), and Haiku x2 against them; "
          "95% intervals; the smallest difference 35 maps can detect:"]
    fields = (("team kills", "kills", 1), ("wins (share)", "won", 1), ("seconds to clear", "clear", 1),
              ("kills by 45 s", "k45", 1), ("eagle lost (share)", "eagle", 1), ("lives lost", "lives", 1))
    for name in ("guard and hunt", "focus fire", "splitting scripts", "careful scripts", "Haiku x2", "Haiku x2, talk test, talk"):
        if name not in teams:
            continue
        L.append(f"  {name} minus heeding scripts:")
        for label, key, _ in fields:
            diffs = [float(teams[name][m][key]) - float(teams["heeding scripts"][m][key]) for m in maps]
            d = lambda ms, key=key, name=name: mean([float(teams[name][m][key]) - float(teams["heeding scripts"][m][key]) for m in ms])  # noqa: E731
            lo, hi = boot(maps, d)
            mde = (1.96 + 0.84) * statistics.stdev(diffs) / 35 ** 0.5
            clear = "  CLEAR" if lo > 0 or hi < 0 else ""
            L.append(f"    {label:20}{d(maps):+8.2f}  ({lo:+.2f} to {hi:+.2f}); detectable: {mde:.2f}{clear}")
    text = "\n".join(L) + "\n"
    if out:
        Path(out).write_text(text)
    print(text)


if __name__ == "__main__":
    main(*sys.argv[1:2])
