"""A3b's analysis tool (plan: results/2026-12-08-team-gap-repeat/plan.md, sections 4, 5 and 9; Amendment 1). Free: reads
game rows, search plans and game logs only; no model, no replay, no network.

  team_gap_report.py report DIR [DIR ...] [--json OUT] [--november REPO] [--commit SHA]
      The counted games: maps 1-35 x variations 17, 18 and 19, all five arms (HEED, SEP3, JNT3, SEP5, JNT5), from the
      counted folders of every batch (rows_<ARM>.jsonl, plans_<ARM>.jsonl and runs_<ARM>/ in each). Each DIR is a
      batch's out/job/counted, with that batch's COMMIT.txt beside it (out/job/COMMIT.txt); every folder must name the
      same 40-hex commit (and SHA, if given), or the tool refuses. It also refuses to report (exit 2, no test run) if any
      game is missing, doubled, outside the plan, not ended, not as the search predicted, or not of its arm (the row's
      kind of team, and the plan's number of futures). --november adds the descriptive pooling of November and December
      (210 pairs a contrast, each map with its six variations). The record (plan section 11), at low priority:
        nice -n 10 python3 -I tools/team_gap_report.py report B1/out/job/counted B2/out/job/counted --november REPO \
          --commit SHA --json outputs/team_gap_report.json > outputs/team_gap_report.txt 2>&1
  team_gap_report.py report --practice --arms "A B .." --maps 3,7 --variations 6 DIR [DIR ...]
      Practice only (the identity games on the machine, the laptop dry run): any maps, variations and arms; rows outside
      them are left out and counted; the number of futures is printed, not required; every line says PRACTICE.
  team_gap_report.py november REPO
      November's four contrasts from the saved games, printed exactly as tools/power_check.py prints them, then Holm and
      the tie's reading on them.

The rules, fixed before any A3b game (plan section 4; the user's decisions of Amendment 1: JNT3 runs and the margin
reading is used):
- Contrasts, first arm minus second, paired by map and variation: G = HEED - SEP3, T = JNT5 - SEP5, E = SEP5 - JNT3.
  Descriptive: JNT3 - SEP3.
- Each map's statistic: the sum over its variations of (first arm won) - (second arm won). The estimate in games is their
  sum; in points, 100 x games / 105. Every rule compares whole games.
- The test: the exact two-sided sign-flip test by map (exact_p of tools/power_check.py, loaded from that file unchanged).
- The interval: interval_games of tools/power_check.py, loaded unchanged: 10,000 resamples of the 35 maps with a fresh
  random.Random(20261208) per contrast; the totals at positions 250 and 9,749 of the sorted resamples.
- Holm (holm of tools/power_check.py) over G and E. G and E hold when the Holm-adjusted p is below 0.05 and the estimate is
  above 0. G is "reversed" when the adjusted p is below 0.05 and the estimate is below 0 (section 5). E has two readings
  in section 5, holds and not found; an E below 0 with adjusted p below 0.05 is "not found", and the line says it went
  the other way.
- The tie T, in this order, the first that applies: (a) the unadjusted p is below 0.05; (b) the interval lies inside
  -10.5 to +10.5 points, ends counting as inside: each end within 11 games of 0; (c) the margin reading: the upper end
  is 12 games or fewer (the margin is 13 games of 105, +12.38 points; exactly 13 does not rule it out); (d) inconclusive.
"""
import argparse
import ast
import collections
import json
import random
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SEED = 20261208
ALPHA = 0.05
WITHIN_GAMES = 11          # inside -10.5 to +10.5 points, ends inside: 11 games is 10.48 points, 12 is 11.43
MARGIN_GAMES = 13          # the tie's margin: 13 of 105 games (+12.38 points); ruled out only at an upper end of 12 or fewer
JNT3_RUNS = True           # Amendment 1: the user's yes to the optional arm JNT3, so E is tested, with Holm over G and E
MARGIN_READING = True      # Amendment 1: the user's yes to the margin reading (c)
ARMS = ("HEED", "SEP3", "JNT3", "SEP5", "JNT5")
MAPS = tuple(range(1, 36))
VARIATIONS = (17, 18, 19)
NOV_VARIATIONS = (6, 7, 8)
CONTRASTS = (("G", "the gap", "HEED", "SEP3"), ("T", "the tie", "JNT5", "SEP5"), ("E", "equal computation", "SEP5", "JNT3"))
DESCRIPTIVE = (("JNT3 - SEP3", "JNT3", "SEP3"),)
KIND = {"HEED": ("HEED", None), "SEP3": ("separate", 3), "JNT3": ("joint", 3), "SEP5": ("separate", 5), "JNT5": ("joint", 5)}
ENDED = {"won", "eagle", "dead", "timeout"}
LIMIT = 180.0              # seconds to clear: the game's seconds if won, else the 180 s limit
FF = "YOUR BULLET HIT YOUR TEAMMATE"


def _from_power_check(names=("exact_p", "interval_games", "holm", "tie_reading")):
    """The plan's functions, taken from tools/power_check.py without running that file's own code: its source is parsed
    and only these function definitions are compiled (plan section 4: "the analysis tool uses it unchanged")."""
    path = HERE / "power_check.py"
    tree = ast.parse(path.read_text(encoding="utf-8"))
    defs = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name in names]
    if sorted(d.name for d in defs) != sorted(names):
        raise SystemExit(f"tools/power_check.py lacks one of {names}")
    ns = {"collections": collections, "WITHIN_GAMES": WITHIN_GAMES, "MARGIN_GAMES": MARGIN_GAMES}
    exec(compile(ast.Module(body=defs, type_ignores=[]), str(path), "exec"), ns)
    return {n: ns[n] for n in names}


_PC = _from_power_check()
exact_p, interval_games, holm = _PC["exact_p"], _PC["interval_games"], _PC["holm"]


def nums(text):
    out = []
    for p in str(text).split(","):
        a, _, b = p.strip().partition("-")
        out += list(range(int(a), int(b) + 1)) if b else [int(a)]
    return out


def pts(games, n):
    return 100 * games / n


# ---------------------------------------------------------------- the tests and readings (plan sections 4 and 5)

def per_map(wins, a, b, maps, variations):
    """Each map's statistic: the sum over its variations of (a won) - (b won), maps in order."""
    return [sum(wins[a][(m, v)] - wins[b][(m, v)] for v in variations) for m in maps]


def contrast(d):
    """Estimate (whole games), exact two-sided p, and the interval in whole games (a fresh generator)."""
    lo, hi = interval_games(d, random.Random(SEED))
    return {"games": sum(d), "p": exact_p(d), "lo": lo, "hi": hi}


def read_difference(adj_p, games):
    """G's readings (section 5): holds, reversed, or not found. E uses holds and not found only (read_e)."""
    if adj_p < ALPHA and games > 0:
        return "holds"
    if adj_p < ALPHA and games < 0:
        return "reversed"
    return "not found"


def read_e(adj_p, games):
    r = read_difference(adj_p, games)
    return ("not found", True) if r == "reversed" else (r, False)


def inside(lo, hi):
    """The paper plan's check: the interval inside -10.5 to +10.5 points, both ends counting as inside (whole games)."""
    return lo >= -WITHIN_GAMES and hi <= WITHIN_GAMES


def read_tie(p, lo, hi, margin=MARGIN_READING):
    """The tie's reading in the fixed order of section 5; the first that applies is the result."""
    if p < ALPHA:
        return "a"
    if inside(lo, hi):
        return "b"
    if margin and hi <= MARGIN_GAMES - 1:
        return "c"
    return "d"


TIE_TEXT = {
    "a": "(a) a detectable difference: the tie does not repeat",
    "b": "(b) the paper plan's check holds: the interval is inside -10.5 to +10.5 points; the tie repeats as stated",
    "c": "(c) the margin reading holds: the upper end is 12 games or fewer, so a joint gain as large as the weaker level's "
         "(13 of 105 games) is ruled out; the tie repeats in the weaker sense",
    "d": "(d) inconclusive: a gain of the weaker level's size is not ruled out",
}


def analyse(wins, maps, variations, arms, jnt3=JNT3_RUNS, margin=MARGIN_READING):
    """Every contrast whose two arms are present; Holm over the difference tests (G and E when JNT3 runs, G alone if not);
    the readings. Returns a dict of results (whole games, unrounded p values)."""
    n = len(maps) * len(variations)
    out = {"n_pairs": n, "contrasts": {}, "descriptive": {}}
    for key, name, a, b in CONTRASTS:
        if a in arms and b in arms and (key != "E" or jnt3):
            out["contrasts"][key] = {"name": name, "first": a, "second": b,
                                     **contrast(per_map(wins, a, b, maps, variations))}
    for name, a, b in DESCRIPTIVE:
        if a in arms and b in arms:
            out["descriptive"][name] = {"first": a, "second": b, **contrast(per_map(wins, a, b, maps, variations))}
    diff = [k for k in ("G", "E") if k in out["contrasts"]]
    adj = holm([out["contrasts"][k]["p"] for k in diff]) if len(diff) > 1 else [out["contrasts"][k]["p"] for k in diff]
    for k, a in zip(diff, adj):
        c = out["contrasts"][k]
        c["holm_over"] = diff
        c["adj_p"] = a
        if k == "G":
            c["reading"] = read_difference(a, c["games"])
        else:
            c["reading"], c["other_way"] = read_e(a, c["games"])
    if "T" in out["contrasts"]:
        c = out["contrasts"]["T"]
        c["reading"] = read_tie(c["p"], c["lo"], c["hi"], margin)
        c["inside"] = inside(c["lo"], c["hi"])
        c["upper_at_most_12"] = c["hi"] <= MARGIN_GAMES - 1
        c["margin_reading_used"] = margin
    return out


# ---------------------------------------------------------------- reading and checking the games

def load(dirs, arms):
    """rows_<ARM>.jsonl and plans_<ARM>.jsonl of every folder, each item with the file it came from."""
    rows, plans = {a: [] for a in arms}, {a: [] for a in arms}
    for d in dirs:
        for a in arms:
            for kind, store in (("rows", rows), ("plans", plans)):
                p = Path(d) / f"{kind}_{a}.jsonl"
                if p.exists():
                    with open(p, encoding="utf-8") as f:
                        for i, line in enumerate(f, 1):
                            if line.strip():
                                store[a].append((f"{p}:{i}", Path(d), json.loads(line)))
    return rows, plans


def batch_commits(dirs, want=None):
    """Real report: each counted folder sits in its batch's job folder, beside the COMMIT.txt the job saved there (plan
    section 6). Every folder must name the same 40-hex commit, and `want` if given. Returns (commit or None, problems)."""
    found, problems = {}, []
    for d in dirs:
        p = Path(d).resolve().parent / "COMMIT.txt"
        try:
            c = p.read_text(encoding="utf-8").strip()
        except OSError:
            problems.append(f"no COMMIT.txt beside the counted folder {d} (looked for {p})")
            continue
        if not re.fullmatch(r"[0-9a-f]{40}", c):
            problems.append(f"{p} does not name a commit: {c[:60]!r}")
            continue
        found[str(d)] = c
    if len(set(found.values())) > 1:
        problems.append("the batch folders ran different commits: " + "; ".join(f"{d}: {c}" for d, c in found.items()))
    if want is not None and any(c != want for c in found.values()):
        problems.append(f"a batch folder ran another commit than {want}: " + "; ".join(f"{d}: {c}" for d, c in found.items()))
    commit = next(iter(found.values())) if found and not problems else None
    return commit, problems


def check(rows, plans, maps, variations, arms, practice):
    """Every arm has every planned game exactly once, ended, of its own kind, as the search predicted (search arms), and
    with its plan (same result, its number of futures). Returns (wins, kept rows, problems, notes)."""
    want = {(m, v) for m in maps for v in variations}
    wins, kept, problems, notes = {}, {}, [], []
    for arm in arms:
        kind, k = KIND[arm]
        wins[arm], kept[arm] = {}, {}
        if not rows.get(arm):
            problems.append(f"{arm}: no rows (no rows_{arm}.jsonl, or an empty one)")
            continue
        seen, dropped = {}, 0
        for src, folder, r in rows[arm]:
            try:
                key = (int(r["stage"]), int(r["seed"]))
            except (KeyError, TypeError, ValueError):
                problems.append(f"{arm}: a row without a map and variation ({src})")
                continue
            if key not in want:
                if practice:
                    dropped += 1
                    continue
                problems.append(f"{arm}: a game outside the plan, map {key[0]} variation {key[1]} ({src})")
                continue
            if key in seen:
                problems.append(f"{arm}: a doubled game, map {key[0]} variation {key[1]} ({seen[key]} and {src})")
                continue
            seen[key] = src
            tag = f"{arm} map {key[0]} variation {key[1]}"
            if r.get("arm") != kind:
                problems.append(f"{tag}: the row is of arm {r.get('arm')!r}, not {kind!r} ({src})")
            if r.get("result") not in ENDED:
                problems.append(f"{tag}: not ended ({r.get('result')!r})")
            if arm != "HEED" and (r.get("as_predicted") is not True or r.get("problems") != 0 or "error" in r):
                problems.append(f"{tag}: harness check failed (as predicted {r.get('as_predicted')}, problems {r.get('problems')})")
            wins[arm][key] = int(r.get("result") == "won")
            kept[arm][key] = (folder, r)
        missing = sorted(want - set(seen))
        if missing:
            problems.append(f"{arm}: {len(missing)} of {len(want)} games missing, e.g. {missing[:5]}")
        if dropped:
            notes.append(f"{arm}: {dropped} rows outside the practice maps and variations left out")
        if arm == "HEED":
            continue
        by_key = collections.defaultdict(list)
        for src, folder, p in plans.get(arm, []):
            by_key[(folder, int(p["stage"]), int(p["seed"]))].append(p)
        ks = collections.Counter()
        for key, (folder, r) in kept[arm].items():
            ps = by_key.get((folder,) + key, [])
            tag = f"{arm} map {key[0]} variation {key[1]}"
            if len(ps) != 1:
                problems.append(f"{tag}: {len(ps)} search plans beside its row (want 1)")
                continue
            p = ps[0]
            ks[p.get("settings", {}).get("k")] += 1
            if p.get("arm") != kind:
                problems.append(f"{tag}: the plan is of arm {p.get('arm')!r}, not {kind!r}")
            if p.get("result") != r.get("result"):
                problems.append(f"{tag}: the plan's result {p.get('result')!r} is not the row's {r.get('result')!r}")
            if not practice and p.get("settings", {}).get("k") != k:
                problems.append(f"{tag}: the plan has k = {p.get('settings', {}).get('k')} futures, not {k}")
        if practice and ks:
            notes.append(f"{arm}: futures in its plans {dict(sorted(ks.items(), key=str))} (practice: not required to be {k})")
    return wins, kept, problems, notes


def describe(kept, arms, logs=True):
    """Per arm, no test: wins, team kills, base lost, both tanks out, out of time, seconds to clear, hits on the teammate
    (turn outcomes in the game logs), and for the joint arms the share of turns in which the joint pair differs from the
    separate pair."""
    out = {}
    for arm in arms:
        g = list(kept[arm].values())
        if not g:
            continue
        n = len(g)
        kills = [sum(r["kills"]) if isinstance(r.get("kills"), list) else r.get("kills_p1", 0) + r.get("kills_p2", 0)
                 for _, r in g]
        clear = [r.get("game_seconds") if r.get("result") == "won" else LIMIT for _, r in g]
        d = {"games": n, "won": sum(r["result"] == "won" for _, r in g), "base_lost": sum(r["result"] == "eagle" for _, r in g),
             "both_out": sum(r["result"] == "dead" for _, r in g), "timeout": sum(r["result"] == "timeout" for _, r in g),
             "team_kills_mean": sum(kills) / n,
             "seconds_to_clear_mean": (sum(clear) / n) if None not in clear else None}
        if KIND[arm][0] == "joint":
            t = sum(r.get("turns") or 0 for _, r in g)
            d["joint_differs_share"] = (sum(r.get("joint_differs") or 0 for _, r in g) / t) if t else None
        if logs:
            hits, missing = 0, 0
            for folder, r in g:
                p = folder / f"runs_{arm}" / r["log"]
                if not p.exists():
                    missing += 1
                    continue
                with open(p, encoding="utf-8") as f:
                    for line in f:
                        if '"turn"' not in line or FF not in line:
                            continue
                        t = json.loads(line)
                        if t.get("type") == "turn":
                            hits += sum(FF in ((part or {}).get("outcome") or "") for part in (t, t.get("p2")))
            d["hits_on_teammate_mean"] = hits / (n - missing) if n > missing else None
            d["logs_missing"] = missing
        out[arm] = d
    return out


# ---------------------------------------------------------------- November's saved games (as tools/power_check.py)

def november_wins(repo):
    def load_rows(p):
        with open(Path(repo) / p, encoding="utf-8") as f:
            return [json.loads(line) for line in f]

    def w(rows, arm=None):
        return {(int(x["stage"]), int(x["seed"])): int(x["result"] == "won") for x in rows if arm is None or x.get("arm") == arm}

    pc = load_rows("results/2026-11-15-positive-control/outputs/games.jsonl")
    sc = load_rows("results/2026-11-16-strong-control/outputs/games.jsonl")
    heed = load_rows("results/2026-11-14-team-fixes/outputs/team_pairs_heed.jsonl") + \
        load_rows("results/2026-11-15-haiku-team-power/outputs/heed78.jsonl")
    out = {"HEED": w(heed), "SEP3": w(pc, "separate"), "JNT3": w(pc, "joint"), "SEP5": w(sc, "separate"), "JNT5": w(sc, "joint")}
    for arm, ws in out.items():
        assert sorted(ws) == [(m, v) for m in MAPS for v in NOV_VARIATIONS], arm
    return out


def november_lines(repo):
    """November's four contrasts, in tools/power_check.py's own words and format, then Holm and the readings."""
    wins = november_wins(repo)
    L = [f"November, reproduced (95% interval, 10,000 resamples of maps, a fresh random.Random({SEED}) per contrast):"]
    res = {}
    for a, b in (("HEED", "SEP3"), ("JNT5", "SEP5"), ("SEP5", "JNT3"), ("JNT3", "SEP3")):
        c = contrast(per_map(wins, a, b, MAPS, NOV_VARIATIONS))
        res[(a, b)] = c
        L.append(f"  {a} - {b}: {c['games']:+d} games, {pts(c['games'], 105):+.1f} points, exact p {c['p']:.4f}, "
                 f"interval {c['lo']:+d} to {c['hi']:+d} games ({pts(c['lo'], 105):+.1f} to {pts(c['hi'], 105):+.1f} points)")
    t = res[("JNT5", "SEP5")]
    L.append(f"  the tie's reading on November's own games: ({read_tie(t['p'], t['lo'], t['hi'])})")
    r = analyse(wins, MAPS, NOV_VARIATIONS, ARMS)
    L.append("")
    L.append("The A3b rules applied to November's games (for checking the tool only; November is not the test):")
    L += lines(r, practice=False, label="November")[1:]
    return L, r


# ---------------------------------------------------------------- printing

def fmt_contrast(key, c, n):
    s = (f"{c['first']} - {c['second']}: {c['games']:+d} games of {n} ({pts(c['games'], n):+.2f} points); exact two-sided p "
         f"{c['p']:.4f}")
    if "adj_p" in c:
        s += f" (Holm over {' and '.join(c['holm_over'])}: {c['adj_p']:.4f})" if len(c["holm_over"]) > 1 else " (no correction: G alone)"
    s += (f"; 95% interval {c['lo']:+d} to {c['hi']:+d} games ({pts(c['lo'], n):+.2f} to {pts(c['hi'], n):+.2f} points)")
    return s


def lines(r, practice, label):
    n = r["n_pairs"]
    head = "PRACTICE (not a result): " if practice else ""
    L = [f"{head}{label}: {n} pairs a contrast. Decisions (Amendment 1): JNT3 runs; the margin reading is used."]
    for key, name, _, _ in CONTRASTS:
        c = r["contrasts"].get(key)
        if c is None:
            L.append(f"  {key}, {name}: not computed (an arm is absent)")
            continue
        L.append(f"  {key}, {name}: {fmt_contrast(key, c, n)}")
        if key == "G":
            L.append(f"     reading: {c['reading']}")
        elif key == "E":
            L.append(f"     reading: {c['reading']}" + (" (the difference is detectable in the other direction: SEP5 won "
                                                       "fewer games than JNT3)" if c.get("other_way") else ""))
        else:
            txt = TIE_TEXT[c["reading"]]
            if c["reading"] == "a":
                txt += "; the joint team (JNT5) wins more" if c["games"] > 0 else "; the separate team (SEP5) wins more"
                if c["inside"]:
                    txt += "; the interval also lies inside -10.5 to +10.5 points, so the plan's check holds as written, but the result is (a)"
            L.append(f"     reading: {txt}")
            L.append(f"     (also: inside +-10.5 {'yes' if c['inside'] else 'no'}; upper end 12 games or fewer "
                     f"{'yes' if c['upper_at_most_12'] else 'no'}; upper end {c['hi']:+d} games)")
    for name, c in r["descriptive"].items():
        L.append(f"  descriptive, no test: {c['first']} - {c['second']}: {c['games']:+d} games ({pts(c['games'], n):+.2f} points); "
                 f"exact p {c['p']:.4f}; interval {c['lo']:+d} to {c['hi']:+d} games")
    return L


def describe_lines(d, practice):
    head = "PRACTICE " if practice else ""
    L = [f"{head}Each arm, no test (seconds to clear: the game's seconds if won, else {LIMIT:.0f}):",
         f"  {'arm':6}{'games':>6}{'won':>5}{'base lost':>10}{'both out':>9}{'time':>5}{'kills':>7}{'s to clear':>11}"
         f"{'hits on mate':>13}{'joint differs':>14}"]
    for arm, x in d.items():
        hm = x.get("hits_on_teammate_mean")
        jd = x.get("joint_differs_share")
        sc = x.get("seconds_to_clear_mean")
        L.append(f"  {arm:6}{x['games']:>6}{x['won']:>5}{x['base_lost']:>10}{x['both_out']:>9}{x['timeout']:>5}"
                 f"{x['team_kills_mean']:>7.2f}{('n/a' if sc is None else format(sc, '.1f')):>11}"
                 f"{('n/a' if hm is None else format(hm, '.2f')):>13}{('' if jd is None else format(100 * jd, '.1f') + '%'):>14}"
                 + (f"  ({x['logs_missing']} logs missing)" if x.get("logs_missing") else ""))
    return L


def pooled_lines(wins_dec, repo):
    """Descriptive, no test: each contrast pooled over November and December, each map with its six variations."""
    nov = november_wins(repo)
    both = {a: {**nov[a], **wins_dec[a]} for a in ARMS}
    var6 = NOV_VARIATIONS + VARIATIONS
    L = ["Pooled over November and December (descriptive, no test; 210 pairs, each map with its six variations):"]
    for key, name, a, b in CONTRASTS + tuple(("-", n, a, b) for n, a, b in DESCRIPTIVE):
        c = contrast(per_map(both, a, b, MAPS, var6))
        L.append(f"  {a} - {b}: {c['games']:+d} games of 210 ({pts(c['games'], 210):+.2f} points); exact p {c['p']:.4f}; "
                 f"interval {c['lo']:+d} to {c['hi']:+d} games ({pts(c['lo'], 210):+.2f} to {pts(c['hi'], 210):+.2f} points)")
    return L


# ---------------------------------------------------------------- main

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    rp = sub.add_parser("report")
    rp.add_argument("dirs", nargs="+")
    rp.add_argument("--practice", action="store_true")
    rp.add_argument("--arms", default=" ".join(ARMS))
    rp.add_argument("--maps", default="1-35")
    rp.add_argument("--variations", default="17,18,19")
    rp.add_argument("--json")
    rp.add_argument("--november", help="the repo, for the pooled November and December lines (real report only)")
    rp.add_argument("--no-logs", action="store_true", help="skip the hits on the teammate (reads every game log)")
    rp.add_argument("--commit", help="the pinned commit every batch folder's COMMIT.txt must name (real report only)")
    nv = sub.add_parser("november")
    nv.add_argument("repo")
    a = ap.parse_args(argv)

    if a.cmd == "november":
        L, _ = november_lines(a.repo)
        print("\n".join(L))
        return 0

    arms = a.arms.split()
    try:
        maps, variations = nums(a.maps), nums(a.variations)
    except ValueError:
        print(f"REFUSED: maps {a.maps!r} or variations {a.variations!r} are not numbers")
        return 2
    if not a.practice:
        bad = []
        if tuple(arms) != ARMS:
            bad.append(f"the arms must be {' '.join(ARMS)} (Amendment 1: JNT3 runs), not {' '.join(arms)}")
        if tuple(maps) != MAPS or tuple(variations) != VARIATIONS:
            bad.append("the counted games are maps 1-35 x variations 17, 18 and 19; other maps or variations only with --practice")
        if bad:
            print("REFUSED: " + "; ".join(bad))
            return 2
    elif not arms or any(x not in ARMS for x in arms) or len(set(arms)) != len(arms):
        print(f"REFUSED: unknown or repeated arms {arms}")
        return 2
    if a.practice and (a.november or a.commit):
        print("REFUSED: --november and --commit belong to the real report")
        return 2
    commit = None
    if not a.practice:
        commit, bad = batch_commits(a.dirs, a.commit)
        if bad:
            for x in bad:
                print(f"PROBLEM {x}")
            print("REFUSED: the batch folders do not all name the same commit; no test was run")
            return 2

    rows, plans = load(a.dirs, arms)
    wins, kept, problems, notes = check(rows, plans, maps, variations, arms, a.practice)
    head = "PRACTICE " if a.practice else ""
    for x in notes:
        print(f"{head}note: {x}")
    if problems:
        for x in problems[:60]:
            print(f"PROBLEM {x}")
        print(f"REFUSED: {len(problems)} problems in the games; no test was run")
        return 2
    r = analyse(wins, maps, variations, arms)
    L = lines(r, a.practice, f"{len(arms)} arms, maps {a.maps}, variations {a.variations}, from {len(a.dirs)} folder(s)"
              + (f", all of commit {commit}" if commit else ""))
    d = describe(kept, arms, logs=not a.no_logs)
    L += [""] + describe_lines(d, a.practice)
    if a.november:
        L += [""] + pooled_lines(wins, a.november)
    summary = "; ".join(f"{k}: {c['reading']}" if k != "T" else f"T: ({c['reading']})"
                        for k, c in r["contrasts"].items() if "reading" in c)
    L.append(("PRACTICE REPORT OK (not a result): " if a.practice else "RESULT: ") + summary)
    print("\n".join(L))
    if a.json:
        Path(a.json).write_text(json.dumps({"practice": a.practice, "arms": arms, "maps": maps, "variations": variations,
                                            "dirs": a.dirs, "commit": commit, "analysis": r, "descriptive": d,
                                            "notes": notes},
                                           indent=1) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())
