"""Checks of the blind reviewers' points on saved data (plan: research_notes/review_checks_plan_2026-11-15.md).
Free: reads saved game records only; no model, no replay.

    python3 -I results/2026-11-15-review-checks/tools/review_checks.py SCRATCH_DIR [OUT]     # repo root

SCRATCH_DIR: an empty folder; the API Haiku pair's and the talk test's game records are unpacked there.
"""
import csv
import importlib.util
import json
import math
import random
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


TO = module("team_outcomes", R / "2026-11-15-team-control/tools/team_outcomes.py")
TR = TO.TR  # the talk report's measures
MAPS = list(range(1, 36))
HELD_OUT = list(range(13, 36))  # the talk test: measures chosen on maps 1-12, confirmed on 13-35


def boot(maps, fn, n=10_000):
    rnd = random.Random(1)
    xs = sorted(fn([maps[rnd.randrange(len(maps))] for _ in maps]) for _ in range(n))
    return xs[int(0.025 * n)], xs[int(0.975 * n) - 1]


def fmt(est, lo, hi, d=2):
    clear = "  CLEAR" if lo > 0 or hi < 0 else ""
    return f"{est:+.{d}f} ({lo:+.{d}f} to {hi:+.{d}f}){clear}"


def unpack(archive, dest, keep=lambda n: True):
    out = {}
    with tarfile.open(archive) as tar:
        for m in tar.getmembers():
            if m.isfile() and TO.STAGE.search(m.name) and keep(m.name):
                p = dest / Path(m.name).name
                p.write_bytes(tar.extractfile(m).read())
                out.setdefault(int(TO.STAGE.search(m.name).group(1)), []).append(p)
    return out


def play_measures(files):
    """Map -> the talk report's per-game measures (staying put, distances, same target, unusable answers)."""
    out = {}
    for m, paths in files.items():
        assert len(paths) == 1, (m, paths)
        out[m] = TR.game(str(paths[0]))
    return out


def still_share(gs, ms):
    return 100 * sum(gs[m]["still"] for m in ms) / sum(gs[m]["field"] for m in ms)


def nearer(gs, ms):
    xs = [d for m in ms for d in gs[m]["near"]]
    return sum(xs) / len(xs)


def above_chance(gs, ms):
    return 100 * (sum(gs[m]["same"] for m in ms) - sum(gs[m]["chance"] for m in ms)) / max(1, sum(gs[m]["both"] for m in ms))


def unusable(gs, ms):
    return 100 * sum(gs[m]["unusable"] for m in ms) / sum(gs[m]["answers"] for m in ms)


def compare_play(L, a, b, an, bn, maps):
    for label, f, d in (("staying put (points)", still_share, 1), ("nearer tank's distance from the base (cells)", nearer, 2),
                        ("same target above chance (points)", above_chance, 1), ("unusable answers (%)", unusable, 2)):
        est = f(a, maps) - f(b, maps)
        lo, hi = boot(maps, lambda ms, f=f: f(a, ms) - f(b, ms))
        L.append(f"    {label:46} {an} {f(a, maps):6.{d}f}  {bn} {f(b, maps):6.{d}f}  difference {fmt(est, lo, hi, d)}")


def floor_seconds(stage):
    """The earliest the 20th enemy can be on the field with two players: 19 arrival intervals plus its 56-frame flicker."""
    return (19 * (170 - 4 * min(stage, 35)) + 56) / 60


def win_ratio_point(a, b):
    """+1 if game a is better than game b, -1 if worse, 0 if neither: a win beats a loss; two wins, the faster;
    two losses, more kills, then the later end."""
    if a["won"] != b["won"]:
        return 1 if a["won"] else -1
    if a["won"]:
        return (a["seconds"] < b["seconds"]) - (a["seconds"] > b["seconds"])
    if a["kills"] != b["kills"]:
        return 1 if a["kills"] > b["kills"] else -1
    return (a["seconds"] > b["seconds"]) - (a["seconds"] < b["seconds"])


def main(scratch, out=None):
    scratch = Path(scratch)
    scratch.mkdir(parents=True, exist_ok=True)
    assert not any(scratch.iterdir()), "SCRATCH_DIR must be empty"
    teams, alone = TO.load()
    L = ["Checks of the blind reviewers' points on saved data (15 Nov 2026). Maps 1-35, variation 6, one game a map and team.",
         "Intervals: 95%, maps resampled (10,000 draws, seed 1). CLEAR: the interval excludes 0.", ""]

    # C1, C7: the API pair and the talk test's two arms, from their turn texts.
    api_dir, talk_dir, notalk_dir = scratch / "api", scratch / "talk", scratch / "notalk"
    for d in (api_dir, talk_dir, notalk_dir):
        d.mkdir()
    api = play_measures(unpack(R / "2026-11-02-team/logs/team-haiku.tar.xz", api_dir))
    talk_files, notalk_files = {}, {}
    for a in TO.TALK:
        for m, ps in unpack(a, talk_dir, lambda n: "-talk_" in n).items():
            talk_files.setdefault(m, []).extend(ps)
        for m, ps in unpack(a, notalk_dir, lambda n: "-notalk_" in n).items():
            notalk_files.setdefault(m, []).extend(ps)
    talk, notalk = play_measures(talk_files), play_measures(notalk_files)
    assert sorted(api) == sorted(talk) == sorted(notalk) == MAPS
    L.append("C1. The model route on measures of play: the talk test's no-talk arm (command line) against the API Haiku pair (2 Nov), paired by map:")
    compare_play(L, notalk, api, "no-talk", "API", MAPS)
    L.append("  Same check, talk arm against API pair (for reference):")
    compare_play(L, talk, api, "talk", "API", MAPS)
    L.append("")
    L.append("C7. The talk test on the 23 held-out maps alone (13-35), talk minus no talk:")
    compare_play(L, talk, notalk, "talk", "no-talk", HELD_OUT)
    L.append("  And on the 12 maps the measures were chosen on (1-12):")
    compare_play(L, talk, notalk, "talk", "no-talk", list(range(1, 13)))
    L.append("")

    # C2: the zero point of same target.
    L.append("C2. Same target above chance, the Haiku pair minus each script team (paired by map):")
    for ref in ("heeding scripts", "careful scripts", "splitting scripts", "focus fire", "guard and hunt"):
        f = lambda ms, t: 100 * (sum(teams[t][m]["same"] for m in ms) - sum(teams[t][m]["chance"] for m in ms)) / max(1, sum(teams[t][m]["both"] for m in ms))  # noqa: E731
        lo, hi = boot(MAPS, lambda ms, ref=ref: f(ms, "Haiku x2") - f(ms, ref))
        L.append(f"  minus {ref:18} Haiku {f(MAPS, 'Haiku x2'):+5.1f}, {ref} {f(MAPS, ref):+5.1f}: {fmt(f(MAPS, 'Haiku x2') - f(MAPS, ref), lo, hi, 1)}")
    L.append("")

    # C3: room captured.
    L.append("C3. Room captured by the second teammate: (team kills - alone) / (20 - alone), pooled over maps; Haiku pair minus each reference:")
    def room(t, ms):
        a = TO.ALONE[t]
        return sum(teams[t][m]["kills"] - alone[a][m] for m in ms) / sum(20 - alone[a][m] for m in ms)
    for t in ("Haiku x2", "careful scripts", "heeding scripts", "splitting scripts", "guard and hunt", "focus fire", "game AI x2", "Jev x2"):
        L.append(f"  {t:20} alone {sum(alone[TO.ALONE[t]][m] for m in MAPS) / 35:5.2f}  team {sum(teams[t][m]['kills'] for m in MAPS) / 35:5.2f}  room captured {room(t, MAPS):.3f}")
    for ref in ("careful scripts", "heeding scripts", "splitting scripts", "game AI x2"):
        lo, hi = boot(MAPS, lambda ms, ref=ref: room("Haiku x2", ms) - room(ref, ms))
        L.append(f"  Haiku pair minus {ref:18} {fmt(room('Haiku x2', MAPS) - room(ref, MAPS), lo, hi, 3)}")
    L.append("")

    # C4: clearing time against the arrival floor.
    L.append("C4. Won games: seconds to clear minus the arrival floor (19 intervals + flicker, two players), mean (games):")
    order = ["Haiku x2", "Haiku x2, talk test, no talk", "Haiku x2, talk test, talk", "Jev x2", "game AI x2", "careful scripts",
             "heeding scripts", "splitting scripts", "guard and hunt", "focus fire"]
    for t in order:
        parts = []
        for lo_m, hi_m in ((1, 10), (11, 20), (21, 35)):
            xs = [teams[t][m]["seconds"] - floor_seconds(m) for m in range(lo_m, hi_m + 1) if teams[t][m]["won"]]
            parts.append(f"maps {lo_m}-{hi_m}: {sum(xs) / len(xs):5.1f} s ({len(xs)})" if xs else f"maps {lo_m}-{hi_m}:   -   (0)")
        L.append(f"  {t:30} " + "   ".join(parts))
    fastest = {m: min(teams[t][m]["seconds"] for t in teams if teams[t][m]["won"]) for m in MAPS if any(teams[t][m]["won"] for t in teams)}
    L.append("  The fastest won game on each map, any team, minus the floor: "
             + ", ".join(f"{m}: {fastest[m] - floor_seconds(m):.1f}" for m in sorted(fastest)))
    L.append(f"  The arrival floor itself: map 1 {floor_seconds(1):.1f} s, map 10 {floor_seconds(10):.1f} s, map 20 {floor_seconds(20):.1f} s, map 35 {floor_seconds(35):.1f} s.")
    L.append("")

    # C5: the win ratio.
    L.append("C5. Win ratio, paired by map: net share of maps where the first team's game is better (a win beats a loss; two wins:"
             " the faster; two losses: more kills, then the later end); maps better / worse / neither:")
    pairs = [("game AI x2", "heeding scripts"), ("Haiku x2", "heeding scripts"), ("Haiku x2", "careful scripts"),
             ("guard and hunt", "heeding scripts"), ("focus fire", "heeding scripts"), ("splitting scripts", "heeding scripts"),
             ("careful scripts", "heeding scripts"), ("Haiku x2, talk test, talk", "Haiku x2, talk test, no talk"),
             ("Haiku x2, talk test, no talk", "Haiku x2")]
    for a, b in pairs:
        pts = {m: win_ratio_point(teams[a][m], teams[b][m]) for m in MAPS}
        net = lambda ms: sum(pts[m] for m in ms) / len(ms)  # noqa: E731
        lo, hi = boot(MAPS, net)
        L.append(f"  {a} vs {b}: {fmt(net(MAPS), lo, hi)}  ({sum(v > 0 for v in pts.values())} / {sum(v < 0 for v in pts.values())} / {sum(v == 0 for v in pts.values())})")
    L.append("")

    # C6: round-robin agreement.
    solo = {"opus": 15.69, "sol": 15.45, "sonnet": 10.53, "haiku": 10.43, "luna": 10.24, "glm5": 8.67, "jev": 4.67}
    keys = [("opus", "opus"), ("sol", "sol"), ("sonnet", "sonnet"), ("haiku", "haiku"), ("luna", "luna"), ("glm", "glm5"), ("jev", "jev")]
    norm = lambda x: next(v for k, v in keys if k in x.strip().lower())  # noqa: E731
    games = [(norm(r["p1"]), norm(r["p2"]), r["result"], int(r["map"])) for r in csv.DictReader(open(R / "2026-11-04-duel-diagnosis/per_game.csv"))]
    games += [(norm(r["p1"]), norm(r["p2"]), r["result"], int(r["stage"])) for r in map(json.loads, open(R / "2026-11-12-duels-unseen/outputs/diag_new.jsonl"))]
    assert len(games) == 1470
    decided = [g for g in games if g[2] in ("p1", "p2")]
    L.append("C6. Round robin: the agent with more solo kills wins (decided games):")
    for label, keep in (("all 21 pairs", lambda a, b: True), ("without the 6 pairs with Jev", lambda a, b: "jev" not in (a, b)),
                        ("the 10 pairs among the five above the turret", lambda a, b: not {a, b} & {"jev", "glm5"}),
                        ("the 17 pairs the solo screen calls clear", lambda a, b: {a, b} not in ({"sol", "opus"}, {"luna", "sonnet"}, {"luna", "haiku"}, {"sonnet", "haiku"})),
                        ("the 4 close pairs", lambda a, b: {a, b} in ({"sol", "opus"}, {"luna", "sonnet"}, {"luna", "haiku"}, {"sonnet", "haiku"}))):
        gs = [g for g in decided if keep(g[0], g[1])]
        by = {}
        for g in gs:
            by.setdefault(g[3], []).append(g)
        share = lambda ms: (sum((solo[a] > solo[b]) == (r == "p1") for m in ms for a, b, r, _ in by.get(m, []))  # noqa: E731
                            / max(1, sum(len(by.get(m, [])) for m in ms)))
        lo, hi = boot(MAPS, share)
        L.append(f"  {label:46} {100 * share(MAPS):5.1f}% ({100 * lo:.1f} to {100 * hi:.1f}), {len(gs)} games")
    L.append("")

    # C8: guard and hunt's base losses, exact paired test.
    b = sum(teams["guard and hunt"][m]["eagle"] and not teams["heeding scripts"][m]["eagle"] for m in MAPS)
    c = sum(teams["heeding scripts"][m]["eagle"] and not teams["guard and hunt"][m]["eagle"] for m in MAPS)
    n = b + c
    p = min(1.0, 2 * sum(math.comb(n, k) for k in range(0, min(b, c) + 1)) / 2 ** n) if n else 1.0
    b2 = sum(teams["guard and hunt"][m]["dead"] and not teams["heeding scripts"][m]["dead"] for m in MAPS)
    c2 = sum(teams["heeding scripts"][m]["dead"] and not teams["guard and hunt"][m]["dead"] for m in MAPS)
    p2 = min(1.0, 2 * sum(math.comb(b2 + c2, k) for k in range(0, min(b2, c2) + 1)) / 2 ** (b2 + c2)) if b2 + c2 else 1.0
    L.append(f"C8. Guard and hunt against heeding, exact paired test (McNemar): base lost on maps only the guard team lost it {b}, only the"
             f" heeding team {c}: p = {p:.3f}. Both tanks out: only the guard team {b2}, only the heeding team {c2}: p = {p2:.3f}.")
    text = "\n".join(L) + "\n"
    if out:
        Path(out).write_text(text)
    print(text)


if __name__ == "__main__":
    main(*sys.argv[1:3])
