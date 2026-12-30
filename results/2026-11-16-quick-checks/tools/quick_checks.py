"""Quick checks on saved games that decide the wording (plan: research_notes/quick_checks_plan_2026-11-16.md). Free: reads
saved game records only; no model, no replay.

    python3 -I results/2026-11-16-quick-checks/tools/quick_checks.py SCRATCH_DIR [OUT]      # repo root
"""
import csv
import importlib.util
import json
import re
import statistics
import sys
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
R = ROOT / "results"


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


HP = module("haiku_power", R / "2026-11-15-haiku-team-power/tools/haiku_power.py")
TALK = [R / "2026-11-14-talk-test/outputs" / f for f in ("sample_runs.tar.xz", "b1_runs.tar.xz", "b2_runs.tar.xz")]
YOU = re.compile(r"^YOU \(P[12]\): (.*)$", re.M)
SOLO = {"opus": 15.69, "sol": 15.45, "sonnet": 10.53, "haiku": 10.43, "luna": 10.24, "glm5": 8.67, "jev": 4.67}
KEYS = [("opus", "opus"), ("sol", "sol"), ("sonnet", "sonnet"), ("haiku", "haiku"), ("luna", "luna"), ("glm", "glm5"), ("jev", "jev")]
CLOSE = ({"sol", "opus"}, {"luna", "sonnet"}, {"luna", "haiku"}, {"sonnet", "haiku"})
DUEL_ARCHIVES = ["2026-11-04-duel-35-maps/logs/duel-cheap-27-maps.tar.xz", "2026-11-04-duel-35-maps/logs/duel-jev-reruns.tar.xz",
                 "2026-11-04-duel-35-maps/logs/duel-opus.tar.xz", "2026-11-04-duel-35-maps/logs/duel-sol.tar.xz",
                 "2026-11-03-versus/logs/duel-versus-4-mirrored.tar.xz", "2026-11-04-duel-cut8/logs/duel-cut8.tar.xz"]
mean = statistics.mean


def norm(x):
    return next(v for k, v in KEYS if k in x.strip().lower())


def fmt(est, lo, hi, d=1):
    return f"{est:+.{d}f} ({lo:+.{d}f} to {hi:+.{d}f}){'  CLEAR' if lo > 0 or hi < 0 else ''}"


def per_turn_stay(archives, keep):
    """Map -> list of (turn number, stayed) for both tanks on the field."""
    out = {}
    for archive in archives:
        with tarfile.open(archive) as tar:
            for m in tar.getmembers():
                hit = HP.SEED.search(m.name)
                if not (m.isfile() and hit and keep(m.name)):
                    continue
                rows = []
                for line in tar.extractfile(m).read().decode().splitlines():
                    r = json.loads(line)
                    if r.get("type") != "turn":
                        continue
                    for part in (r, r["p2"]):
                        y = YOU.search(part.get("prompt") or "")
                        if y and not y.group(1).startswith("DESTROYED"):
                            rows.append((r["turn"], (part.get("decision") or {}).get("move") == "stop"))
                out[int(hit.group(1))] = rows
    return out


def duels():
    """Every one of the 1,470 duel games: (agent a, agent b, winner or None, map, how it ended)."""
    want = {r["log"]: r for r in csv.DictReader(open(R / "2026-11-04-duel-diagnosis/per_game.csv"))}
    games = []
    found = set()
    for a in DUEL_ARCHIVES:
        with tarfile.open(R / a) as tar:
            for m in tar.getmembers():
                name = Path(m.name).name
                if m.isfile() and name in want and not name.startswith("._"):
                    lines = tar.extractfile(m).read().decode().splitlines()
                    s = next(json.loads(x) for x in reversed(lines) if '"type": "summary"' in x)
                    row = want[name]
                    found.add(name)
                    games.append(ending(norm(row["p1"]), norm(row["p2"]), row["result"], int(row["map"]), s.get("eagles"),
                                        [s.get("deaths"), (s.get("p2") or {}).get("deaths")]))
    assert found == set(want), ("duel records missing", len(set(want) - found))
    for r in map(json.loads, open(R / "2026-11-12-duels-unseen/outputs/diag_new.jsonl")):
        games.append(ending(norm(r["p1"]), norm(r["p2"]), r["result"], int(r["stage"]), r.get("eagles"), r.get("deaths")))
    assert len(games) == 1470, len(games)
    return games


def ending(p1, p2, result, map_, eagles, deaths):
    winner = p1 if result == "p1" else p2 if result == "p2" else None
    if winner is None:
        how = "draw"
    elif eagles and (eagles.get("p1") or eagles.get("p2")):
        how = "base hit"
    elif deaths and max(d or 0 for d in deaths) >= 3:
        how = "lives used up"
    else:
        how = "other"
    return p1, p2, winner, map_, how


def main(scratch, out=None):
    scratch = Path(scratch)
    assert not scratch.exists() or not any(scratch.iterdir()), "SCRATCH_DIR must be empty"
    L = ["Quick checks on saved games (16 Nov 2026). Intervals 95%, maps resampled (10,000 draws, seed 1).", ""]

    # QC1. Talk on the planned team outcomes.
    talk = HP.load(TALK, lambda n: "-talk_" in n, scratch / "talk")
    notalk = HP.load(TALK, lambda n: "-notalk_" in n, scratch / "notalk")
    maps35 = sorted(m for m, _ in talk)
    for arm, g in (("talk", talk), ("notalk", notalk)):  # the loader keeps no distances; read them from the same files
        for (m, v) in g:
            path = next((scratch / arm).glob(f"{m}_{v}_*.jsonl"))
            g[(m, v)]["near"] = HP.TR.game(str(path))["near"]
    L.append("QC1. Talk minus no talk on the outcomes planned for teams (paired by map, variation 6):")
    for label, maps in (("all 35 maps", maps35), ("held-out maps 13-35", [m for m in maps35 if m >= 13])):
        wins = lambda ms: 100 * mean([talk[(m, 6)]["won"] - notalk[(m, 6)]["won"] for m in ms])  # noqa: E731
        nb = lambda ms: mean([HP.win_ratio_point(talk[(m, 6)], notalk[(m, 6)]) for m in ms])  # noqa: E731
        (a, b, _), (c, d, _) = HP.boot(maps, wins), HP.boot(maps, nb)
        L.append(f"  {label}: wins {sum(talk[(m, 6)]['won'] for m in maps)} against {sum(notalk[(m, 6)]['won'] for m in maps)}, "
                 f"{fmt(wins(maps), a, b)} points; net benefit {fmt(nb(maps), c, d, 2)}")
    L.append("")

    # QC2. Standing still before any message is read.
    st_t = per_turn_stay(TALK, lambda n: "-talk_" in n)
    st_n = per_turn_stay(TALK, lambda n: "-notalk_" in n)
    L.append("QC2. Staying put, talk minus no talk, by turn (at turn 1 no message has been read yet):")
    for label, lo_t, hi_t in (("turn 1", 1, 1), ("turns 2-10", 2, 10), ("turns 11-40", 11, 40), ("turns 41 on", 41, 10_000)):
        def share(d, ms):
            xs = [s for m in ms for t, s in d[m] if lo_t <= t <= hi_t]
            return 100 * sum(xs) / len(xs) if xs else float("nan")
        f = lambda ms: share(st_t, ms) - share(st_n, ms)  # noqa: E731
        a, b, _ = HP.boot(maps35, f)
        n_t = sum(1 for m in maps35 for t, s in st_t[m] if lo_t <= t <= hi_t)
        L.append(f"  {label:12} talk {share(st_t, maps35):5.1f}%  no talk {share(st_n, maps35):5.1f}%  difference {fmt(f(maps35), a, b)}"
                 f"  ({n_t} talk tank-answers)")
    L.append("")

    # QC3. Without maps 1-4.
    L.append("QC3. Headline numbers without maps 1-4 (the maps the text was tuned on), against all 35:")
    ft = module("four_teams", R / "2026-11-16-four-teams/tools/four_teams.py")
    pc = R / "2026-11-15-positive-control/outputs/runs.tar.xz"
    sep = HP.load([pc], lambda n: "search-team-separate" in n, scratch / "sep")
    joint = HP.load([pc], lambda n: "search-team-joint" in n, scratch / "joint")
    heed = {**HP.load([R / "2026-11-14-team-fixes/outputs/team_runs_new.tar.xz"], lambda n: n.startswith("team_runs_heed/"), scratch / "h6"),
            **HP.load([R / "2026-11-15-haiku-team-power/outputs/heed78_runs.tar.xz"], lambda n: True, scratch / "h78")}
    haiku = {**HP.load(TALK, lambda n: "-notalk_" in n and "_seed6." in n, scratch / "k6"),
             **HP.load([R / "2026-11-15-haiku-team-power/outputs/haiku78_runs.tar.xz"], lambda n: "_seed7." in n or "_seed8." in n, scratch / "k78")}
    del ft
    keys = sorted(haiku)
    for label, a_, b_ in (("planner, joint minus separate (wins, points)", joint, sep), ("Haiku minus heeding scripts (wins, points)", haiku, heed)):
        for maps_label, ms_all in (("all 35", list(range(1, 36))), ("maps 5-35", list(range(5, 36)))):
            by = {m: [k for k in keys if k[0] == m] for m in ms_all}
            f = lambda ms, a_=a_, b_=b_, by=by: 100 * mean([a_[k]["won"] - b_[k]["won"] for m in ms for k in by[m]])  # noqa: E731
            lo, hi, _ = HP.boot(ms_all, f)
            L.append(f"  {label:48} {maps_label:9} {fmt(f(ms_all), lo, hi)}")
    for label, field in (("talk, staying put (points)", "still"), ("talk, nearer tank's distance from the base (cells)", "near")):
        for maps_label, ms_all in (("all 35", maps35), ("maps 5-35", [m for m in maps35 if m >= 5])):
            def f(ms, field=field):
                if field == "still":
                    sh = lambda g: 100 * sum(g[(m, 6)]["still"] for m in ms) / sum(g[(m, 6)]["field"] for m in ms)  # noqa: E731
                    return sh(talk) - sh(notalk)
                return mean([d for m in ms for d in talk[(m, 6)]["near"]]) - mean([d for m in ms for d in notalk[(m, 6)]["near"]])
            lo, hi, _ = HP.boot(ms_all, f)
            L.append(f"  {label:48} {maps_label:9} {fmt(f(ms_all), lo, hi, 2)}")
    D = duels()
    for maps_label, ms_all in (("all 35", list(range(1, 36))), ("maps 5-35", list(range(5, 36)))):
        for which, keep in (("all pairs", lambda a, b: True), ("4 close pairs", lambda a, b: {a, b} in CLOSE)):
            by = {}
            for g in D:
                if g[2] is not None and g[3] in ms_all and keep(g[0], g[1]):
                    by.setdefault(g[3], []).append(g)
            f = lambda ms, by=by: 100 * sum((SOLO[a] > SOLO[b]) == (w == a) for m in ms for a, b, w, _, _ in by.get(m, [])) / max(1, sum(len(by.get(m, [])) for m in ms))  # noqa: E731
            lo, hi, _ = HP.boot(ms_all, f)
            L.append(f"  {'head-to-head, solo-better wins (' + which + ', %)':48} {maps_label:9} {f(ms_all):.1f} ({lo:.1f} to {hi:.1f})")
    L.append("")

    # QC4. How decided duels end.
    decided = [g for g in D if g[2] is not None]
    hows = {h: sum(g[4] == h for g in decided) for h in ("base hit", "lives used up", "other")}
    L.append(f"QC4. How the {len(decided)} decided duels (of 1,470) end: base hit {hows['base hit']} ({100 * hows['base hit'] / len(decided):.1f}%), "
             f"lives used up {hows['lives used up']} ({100 * hows['lives used up'] / len(decided):.1f}%), other {hows['other']}; "
             f"draws {sum(g[2] is None for g in D)}.")
    L.append("")

    # QC5. Maps or games: does the same agent win both games of a map?
    pairs = {}
    for a, b, w, m, _ in D:
        pairs.setdefault((frozenset((a, b)), m), []).append(w)
    share_by_pair = {}
    for (pair, m), ws in pairs.items():
        x = sorted(pair)[0]
        share_by_pair.setdefault(pair, []).extend([w == x for w in ws if w is not None])
    same = expected = n = 0
    same_close = expected_close = n_close = 0
    for (pair, m), ws in pairs.items():
        dec = [w for w in ws if w is not None]
        if len(ws) == 2 and len(dec) == 2:
            p = mean(share_by_pair[pair])
            e = p * p + (1 - p) * (1 - p)
            s = dec[0] == dec[1]
            same += s
            expected += e
            n += 1
            if set(pair) in CLOSE:
                same_close += s
                expected_close += e
                n_close += 1
    L.append(f"QC5. Pair-maps where both games (one from each side) are decided: {n}. The same agent wins both on {100 * same / n:.1f}% "
             f"(independent games would give {100 * expected / n:.1f}%). In the 4 close pairs: {100 * same_close / max(1, n_close):.1f}% of "
             f"{n_close} (independent {100 * expected_close / max(1, n_close):.1f}%).")
    text = "\n".join(L) + "\n"
    if out:
        Path(out).parent.mkdir(parents=True, exist_ok=True)
        Path(out).write_text(text)
    print(text)


if __name__ == "__main__":
    main(*sys.argv[1:3])
