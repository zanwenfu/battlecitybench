"""A10 (plan sections 4-6): the counted report. Free, no model. Written and tested before any counted game.

    pc_report.py COUNTED_DIR [COUNTED_DIR ...] --commit SHA [--size 210|105] [--json OUT] [--dry --maps 3,7 --variations 26]

Each COUNTED_DIR holds rows.jsonl (pc_teams.py rows), runs/ (the game logs) and COMMIT.txt (the commit that played them).
The report refuses to report (exit 2, with the reason) unless every team below has every game exactly once, on the
counted variations (29-34 at --size 210, the plan's size and the default; 29-31 at --size 105) and maps 1-35 (only --dry
may name others), each with an empty replay check, an ended result, a log whose settings are the plan's (two tanks, turn
mode, 30 frames an answer, 180 s, hints on, the team's own players) and every COMMIT.txt naming SHA.

Teams: sp-AB, sp-BA, sp-AA, sp-BB (the strict letter specialists, P1's set first), heed, ff, and half-LR, half-RL,
half-LL, half-RR (November's soft-split players, P1's half first).
Tests, fixed in plan section 4 (per game; summed over the games; a game's statistic in whole or half games):
  C1  the strict letter split's gain, matched minus doubled strict pairings: (W_AB + W_BA - W_AA - W_BB) / 2;
      predicted above 0. Read in a fixed order (read_c1). Its margin is the joint search's 15 Nov gain at the weaker
      level, 13 games of 105 (+12.38 points): a gain that large is ruled out only when the interval's upper end is
      strictly below it.
  C2  the harmful-teammate control, ff minus heed: W_ff - W_heed; predicted below 0.
  C1 and C2 are the family: Holm over the two.
  H   secondary, outside the family (unadjusted p): the soft half split's gain, matched minus doubled halves,
      (W_LR + W_RL - W_LL - W_RR) / 2; predicted small: the interval's upper end below the same margin (read_h).
      Read with C1 (read_dose; the code's name only: it is not read as a dose of anything). The two splits differ in two
      ways, letters against halves and the strict rule against none, so no reading credits a difference to one of them.
  C1 minus H  secondary, outside the family (unadjusted p): the two splits' gains compared on the same games,
      per game (W_AB + W_BA - W_AA - W_BB) / 2 - (W_LR + W_RL - W_LL - W_RR) / 2; predicted above 0 (read_d).
  Each: the exact two-sided sign-flip test by map; the A3b interval (pc_stats.interval, a fresh random.Random(20261213)
  per contrast).
Planned, outside the family (unadjusted p): R1 COORD - DOUBLED and R2 COORD - INDEP, the realized teams of pc_draws.py,
each one run of 105 paired games (variations 29-31 at either size), with the teams' wins.
Descriptive (no test): every team's outcomes, teammate freezes and held answers; the enemies of each set destroyed a game
(set A: the letters A, C, E ...; set B: B, D, F ... The turn text gives letters in the order enemies first appear in a
turn text, so an enemy destroyed before any turn text listed it gets no letter, and the enemies after it take the
letters one place earlier: in 140 practice games, 9 of 2,201 enemies, 0.4%), by team and for the matched and doubled
strict pairings,
with the two differences the plan's pre-registered description reads (doubled: unhunted minus hunted, expected below 0;
matched: set A minus set B, expected about 0); and how long each set's enemies stay on the field (kept as a description
only: it does not separate the arms and is not a mechanism check).
"""
import collections
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pc_draws as D  # noqa: E402
import pc_stats as S  # noqa: E402

SEED = 20261213
PAIRINGS = ("AB", "BA", "AA", "BB")
HALF_PAIRINGS = ("LR", "RL", "LL", "RR")
TEAMS = tuple(f"sp-{p}" for p in PAIRINGS) + ("heed", "ff") + tuple(f"half-{p}" for p in HALF_PAIRINGS)
MODELS = {"heed": ("script-heed", "script-heed"), "ff": ("script-ff", "script-ff")}
MODELS.update({f"sp-{p}": (f"script-strict-parity-{p[0]}", f"script-strict-parity-{p[1]}") for p in PAIRINGS})
MODELS.update({f"half-{p}": ("script-split", "script-split") for p in HALF_PAIRINGS})  # November's names (see pc_teams)
COUNTED_MAPS = tuple(range(1, 36))
SIZES = {105: (29, 30, 31), 210: (29, 30, 31, 32, 33, 34)}
COUNTED_VARIATIONS = SIZES[210]
ENDED = ("won", "eagle", "dead", "timeout")
MARGIN_POINTS = S.points(13)  # the joint search's 15 Nov gain at the weaker level: 13 of 105 games (+12.38 points)
ENEMY = re.compile(r"^\s+([A-Z]+): \w+, \d+ hp,")


class Refuse(Exception):
    pass


def numbers(text):
    out = []
    for part in str(text).split(","):
        a, _, b = part.partition("-")
        out += list(range(int(a), int(b) + 1)) if b else [int(a)]
    return out


def first_line(path):
    with open(path, encoding="utf-8") as f:
        return json.loads(f.readline())


def load(dirs, commit, maps, variations):
    """{team: {(map, variation): row}}, after every check in the docstring; raises Refuse."""
    games = collections.defaultdict(dict)
    for d in map(Path, dirs):
        c = (d / "COMMIT.txt").read_text().split()[0] if (d / "COMMIT.txt").exists() else None
        if c != commit:
            raise Refuse(f"{d}: COMMIT.txt names {c}, not {commit}")
        with open(d / "rows.jsonl", encoding="utf-8") as f:
            rows = [json.loads(line) for line in f if line.strip()]
        for r in rows:
            team, key = r["team"], (int(r["stage"]), int(r["seed"]))
            if team not in TEAMS:
                raise Refuse(f"unknown team {team}")
            if key[1] not in variations or key[0] not in maps:
                raise Refuse(f"{team} map {key[0]} variation {key[1]} is not a counted game")
            if key in games[team]:
                raise Refuse(f"{team} map {key[0]} variation {key[1]} appears twice")
            if r["replay_problems"]:
                raise Refuse(f"{r['log']}: replay problems {r['replay_problems'][:2]}")
            if r["result"] not in ENDED:
                raise Refuse(f"{r['log']}: result {r['result']!r} is not an ended game")
            log = d / "runs" / r["log"]
            if not log.exists():
                raise Refuse(f"{r['log']}: no log in {d / 'runs'}")
            cfg = first_line(log)
            want = {"type": "config", "mode": "turn", "stage": str(key[0]), "seed": key[1], "players": ["agent", "agent"],
                    "decision_ticks": 30, "max_seconds": 180, "assist": True, "model": MODELS[team][0]}
            bad = {k: cfg.get(k) for k, v in want.items() if cfg.get(k) != v}
            if (cfg.get("p2") or {}).get("model") != MODELS[team][1]:
                bad["p2.model"] = (cfg.get("p2") or {}).get("model")
            if bad:
                raise Refuse(f"{r['log']}: settings differ from the plan's: {bad}")
            r["_log"] = str(log)
            games[team][key] = r
    want_keys = {(m, v) for m in maps for v in variations}
    for team in TEAMS:
        have = set(games[team])
        if have != want_keys:
            missing = sorted(want_keys - have)
            raise Refuse(f"{team}: {len(missing)} games missing, first {missing[:3]}")
    return games


def won(r):
    return int(r["result"] == "won")


def per_map(values, maps):
    m = collections.defaultdict(lambda: 0)
    for (stage, _), v in values.items():
        m[stage] += v
    return [m[k] for k in maps]


def contrast(values, maps, scale, n):
    stats = per_map(values, maps)
    lo, hi = S.interval(stats, SEED, scale=scale)
    total = sum(values.values())
    return {"games": float(total), "points": S.points(total, n), "p": S.exact_p(stats, scale),
            "interval_games": [float(lo), float(hi)], "interval_points": [S.points(lo, n), S.points(hi, n)]}


def read_c1(res, p_holm):
    """C1's reading, the first that applies (plan section 4)."""
    if p_holm < 0.05 and res["games"] > 0:
        return "(a) found: the matched strict pairings win more than the doubled ones"
    if p_holm < 0.05 and res["games"] < 0:
        return "(b) reversed: the doubled pairings win more (held until the players are checked)"
    if res["interval_points"][1] < MARGIN_POINTS:
        return "(c) not found, and a gain as large as the joint search's 15 Nov gain (+12.4 points) is ruled out for this team"
    return "(d) inconclusive"


def read_c2(res, p_holm):
    if p_holm < 0.05 and res["games"] < 0:
        return "(a) found: team wins catch the harm a teammate does"
    if p_holm < 0.05 and res["games"] > 0:
        return "(b) reversed: the harmful team wins more"
    return "(c) not found"


def read_h(res):
    """H's reading, the first that applies (plan section 4); unadjusted p, outside the family."""
    if res["interval_points"][1] < MARGIN_POINTS:
        sign = ""
        if res["p"] < 0.05:
            sign = "; and above 0 (exact p below 0.05)" if res["games"] > 0 else "; and below 0 (exact p below 0.05)"
        return "(a) small, as predicted: a soft-split gain as large as the margin (+12.4 points) is ruled out" + sign
    if res["p"] < 0.05 and res["games"] > 0:
        return "(b) found, and a gain of the margin's size is not ruled out"
    return "(c) inconclusive"


def read_dose(c1, h):
    """C1 and H read together (plan section 4), the first that applies. The two splits differ in two ways (letters
    against halves; the strict rule against none), so no reading says which difference matters."""
    if not c1["reading"].startswith("(a)"):
        return "not shown: C1 was not found"
    if h["reading"].startswith("(a)"):
        return ("shown: wins catch the strict letter split (C1), and a gain of the margin's size is ruled out for the "
                "soft half split (H); the splits differ in two ways (letters or halves, the strict rule or none)")
    if h["reading"].startswith("(b)"):
        return "not shown: wins catch both the strict letter split and the soft half split"
    return "not shown: wins catch the strict letter split; the soft half split's size is left open"


def read_d(res):
    """C1 minus H (plan section 4), unadjusted p, outside the family; the first reading that applies."""
    if res["p"] < 0.05 and res["games"] > 0:
        return ("(a) found: the strict letter split gains more than the soft half split (they differ in two ways: "
                "letters or halves, the strict rule or none)")
    if res["p"] < 0.05 and res["games"] < 0:
        return "(b) reversed: the soft half split gains more than the strict letter split"
    return "(c) not found: the two splits' gains are not told apart"


def family(c1, c2):
    """Holm over C1 and C2, then each reading on its Holm-adjusted p (plan section 4)."""
    h1, h2 = S.holm([c1["p"], c2["p"]])
    c1.update(p_holm=h1, reading=read_c1(c1, h1))
    c2.update(p_holm=h2, reading=read_c2(c2, h2))
    return c1, c2


def read_r(res):
    if res["p"] < 0.05 and res["games"] > 0:
        return "found in this one run of 105 paired games"
    if res["p"] < 0.05 and res["games"] < 0:
        return "reversed in this one run of 105 paired games"
    return "not found in this one run of 105 paired games"


def parity(letter):
    return "A" if (ord(letter[-1]) - ord("A")) % 2 == 0 else "B"


def read_records(log):
    with open(log, encoding="utf-8") as f:
        return [json.loads(line) for line in f]


def field_lists(records):
    """[(turn, set of letters on the field)] from the turn texts (P1's, or P2's when P1's is absent), in order. A turn
    with no turn text is left out."""
    out = []
    for r in records:
        if r.get("type") != "turn":
            continue
        text = r.get("prompt") or (r.get("p2") or {}).get("prompt") or ""
        inside, cur = False, None
        for l in text.split("\n"):
            if l.startswith("ENEMIES ON THE FIELD"):
                inside, cur = True, set()
                continue
            if inside:
                if not l.strip():
                    break
                if m := ENEMY.match(l):
                    cur.add(m.group(1))
        if cur is not None:
            out.append((r["turn"], cur))
    return out


def field_times(fields):
    """{letter: turns on the field}: from the first turn text that lists it to the last."""
    first, last = {}, {}
    for turn, cur in fields:
        for x in cur:
            first.setdefault(x, turn)
            last[x] = turn
    return {k: last[k] - first[k] + 1 for k in first}


def destroyed_by_set(fields, result):
    """{'A': n, 'B': n}, the enemies of each set destroyed in one game. An enemy is counted as destroyed when its letter
    was on the field in some turn text and is not on the field in the last one; in a won game every enemy seen was
    destroyed. Not counted, in every team alike: an enemy destroyed during the last answer of a game that was not won,
    and one that never appeared in a turn text."""
    seen = set().union(*(cur for _, cur in fields)) if fields else set()
    gone = seen if result == "won" else seen - (fields[-1][1] if fields else set())
    return {"A": sum(parity(x) == "A" for x in gone), "B": sum(parity(x) == "B" for x in gone)}


def descriptive(games, n):
    out = {}
    times = {"matched": [], "doubled, hunted set": [], "doubled, unhunted set": []}
    by_set = {"matched, set A": 0, "matched, set B": 0, "doubled, hunted set": 0, "doubled, unhunted set": 0}
    for team in TEAMS:
        rows = list(games[team].values())
        freezes = held_mate = held_mine = 0
        killed = {"A": 0, "B": 0}
        for r in rows:
            records = read_records(r["_log"])  # each log is read once
            for rec in records:
                if rec.get("type") != "turn":
                    continue
                for o, d in ((rec.get("outcome", ""), rec.get("decision") or {}), ((rec.get("p2") or {}).get("outcome", ""), (rec.get("p2") or {}).get("decision") or {})):
                    freezes += o.count("froze it")
                    held_mate += "Held: teammate" in (d.get("plan") or "")
                    held_mine += "Held: not mine" in (d.get("plan") or "")
            fields = field_lists(records)
            k = destroyed_by_set(fields, r["result"])
            killed["A"] += k["A"]
            killed["B"] += k["B"]
            if team.startswith("sp-"):
                p = team[3:]
                if p[0] != p[1]:
                    by_set["matched, set A"] += k["A"]
                    by_set["matched, set B"] += k["B"]
                else:
                    by_set["doubled, hunted set"] += k[p[0]]
                    by_set["doubled, unhunted set"] += k["B" if p[0] == "A" else "A"]
                # How long each set's enemies stay on the field: hunted by someone (matched pairings, and the doubled
                # pairings' own set) or by nobody (the doubled pairings' other set). It does not separate the arms.
                for letter, t in field_times(fields).items():
                    if p[0] != p[1]:
                        times["matched"].append(t)
                    else:
                        times["doubled, hunted set" if parity(letter) == p[0] else "doubled, unhunted set"].append(t)
        out[team] = {"won": sum(won(r) for r in rows), "base_lost": sum(r["result"] == "eagle" for r in rows),
                     "both_out": sum(r["result"] == "dead" for r in rows), "timeout": sum(r["result"] == "timeout" for r in rows),
                     "team_kills_a_game": sum(r["kills_p1"] + r["kills_p2"] for r in rows) / n,
                     "teammate_freezes_a_game": freezes / n, "held_for_teammate_a_game": held_mate / n,
                     "held_not_mine_a_game": held_mine / n,
                     "set_A_destroyed_a_game": killed["A"] / n, "set_B_destroyed_a_game": killed["B"] / n}
    # The matched and the doubled strict pairings each played 2n games.
    out["enemies_destroyed_a_game_by_set"] = {k: v / (2 * n) for k, v in by_set.items()}
    out["field_turns_a_enemy"] = {k: (sum(v) / len(v) if v else None) for k, v in times.items()}
    return out


def report(dirs, commit, maps=COUNTED_MAPS, variations=COUNTED_VARIATIONS):
    games = load(dirs, commit, set(maps), set(variations))
    keys = sorted({(m, v) for m in maps for v in variations})
    n = len(keys)
    maps = sorted(set(maps))
    w = {t: {k: won(games[t][k]) for k in keys} for t in TEAMS}
    c1_vals = {k: S.Fraction(w["sp-AB"][k] + w["sp-BA"][k] - w["sp-AA"][k] - w["sp-BB"][k], 2) for k in keys}
    c2_vals = {k: w["ff"][k] - w["heed"][k] for k in keys}
    h_vals = {k: S.Fraction(w["half-LR"][k] + w["half-RL"][k] - w["half-LL"][k] - w["half-RR"][k], 2) for k in keys}
    c1, c2 = family(contrast(c1_vals, maps, 2, n), contrast(c2_vals, maps, 1, n))
    h = contrast(h_vals, maps, 2, n)
    h["reading"] = read_h(h)
    d = contrast({k: c1_vals[k] - h_vals[k] for k in keys}, maps, 2, n)
    d["reading"] = read_d(d)
    out = {"games_a_team": n, "variations": sorted(set(variations)), "maps": maps, "commit": commit,
           "wins": {t: sum(w[t].values()) for t in TEAMS}, "C1": c1, "C2": c2, "H": h, "dose": read_dose(c1, h),
           "C1_minus_H": d}
    if set(D.draws()) <= set(keys):  # the realized teams on the 105 games of variations 29-31
        realized = D.teams(D.draws())
        rk = sorted(realized)
        pw = lambda k, team: w[f"sp-{realized[k][team]}"][k]  # noqa: E731
        r1 = contrast({k: pw(k, "COORD") - pw(k, "DOUBLED") for k in rk}, maps, 1, len(rk))
        r2 = contrast({k: pw(k, "COORD") - pw(k, "INDEP") for k in rk}, maps, 1, len(rk))
        r1["reading"], r2["reading"] = read_r(r1), read_r(r2)
        out["R1"], out["R2"] = r1, r2
        out["realized_wins"] = {t: sum(pw(k, t) for k in rk) for t in ("COORD", "DOUBLED", "INDEP")}
        out["draws_sha256"] = D.digest(D.draws())
    out["descriptive"] = descriptive(games, n)
    return out


def text(out):
    n = out["games_a_team"]
    lines = [f"A10 report: {n} games a team (maps {out['maps'][0]}-{out['maps'][-1]}, variations "
             f"{', '.join(map(str, out['variations']))}), commit {out['commit'][:12]}",
             f"wins of {n}: " + ", ".join(f"{t} {v}" for t, v in out["wins"].items())]
    for name, label, fmt in (
            ("C1", f"strict letter specialists, matched minus doubled ({2 * n} matched games against {2 * n} doubled)", "+.1f"),
            ("C2", f"ff minus heed ({n} games against {n})", "+.0f"),
            ("H", f"secondary, outside the family: soft halves, matched minus doubled ({2 * n} against {2 * n})", "+.1f"),
            ("C1_minus_H", f"secondary, outside the family: C1's gain minus H's, on the same {n} games", "+.1f")):
        c = out[name]
        holm = f"; Holm {c['p_holm']:.4g}" if "p_holm" in c else "; unadjusted"
        lines.append(f"{name.replace('_', ' ')} {label}: {format(c['games'], fmt)} games of {n} = {c['points']:+.1f} points (95% interval "
                     f"{c['interval_points'][0]:+.1f} to {c['interval_points'][1]:+.1f}; exact p {c['p']:.4g}{holm}) "
                     f"-> {c['reading']}")
    lines.append(f"C1 read with H: {out['dose']}")
    if "R1" in out:
        rw = out["realized_wins"]
        lines.append("realized teams, one run of 105 paired games (variations 29-31), wins of 105: "
                     + ", ".join(f"{t} {rw[t]} ({100 * rw[t] / 105:.1f}%)" for t in ("COORD", "DOUBLED", "INDEP"))
                     + "; how often such a run catches a gain is the plan's power (section 5), not this run")
        for name, label in (("R1", "COORD minus DOUBLED"), ("R2", "COORD minus INDEP")):
            c = out[name]
            lines.append(f"{name} {label}: {c['games']:+.0f} games of 105 = {c['points']:+.1f} points "
                         f"({c['interval_points'][0]:+.1f} to {c['interval_points'][1]:+.1f}; exact p {c['p']:.4g}) "
                         f"-> {c['reading']}")
    dsc = out["descriptive"]
    lines.append("descriptive, per team (counts a game):")
    for t in TEAMS:
        lines.append(f"  {t}: {json.dumps({k: round(v, 3) for k, v in dsc[t].items()})}")
    s = dsc["enemies_destroyed_a_game_by_set"]
    lines.append("enemies of each set destroyed a game (strict pairings; described, not tested): "
                 + ", ".join(f"{k} {v:.2f}" for k, v in s.items())
                 + f"; doubled, unhunted minus hunted {s['doubled, unhunted set'] - s['doubled, hunted set']:+.2f}"
                 + f"; matched, set A minus set B {s['matched, set A'] - s['matched, set B']:+.2f}")
    lines.append("  expected (plan section 4): in the doubled pairings, fewer of the unhunted set than of the hunted set; in "
                 "the matched pairings, the two sets about equally (practice variation 26: 4.17 against 5.69; 6.86 and 6.36)")
    f = dsc["field_turns_a_enemy"]
    lines.append("turns an enemy stays on the field (strict pairings; a description only, it does not separate the arms and "
                 "is not a mechanism check): " + ", ".join(f"{k} {v:.1f}" if v is not None else f"{k} none" for k, v in f.items()))
    return "\n".join(lines)


def main(argv):
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("dirs", nargs="+")
    ap.add_argument("--commit", required=True)
    ap.add_argument("--json")
    ap.add_argument("--dry", action="store_true")
    ap.add_argument("--maps")
    ap.add_argument("--variations")
    ap.add_argument("--size", type=int, choices=sorted(SIZES), default=210)
    a = ap.parse_args(argv)
    if (a.maps or a.variations) and not a.dry:
        print("REFUSED: only --dry may name maps or variations; the counted report uses maps 1-35 and the size's variations")
        return 2
    maps = numbers(a.maps) if a.maps else COUNTED_MAPS
    variations = numbers(a.variations) if a.variations else SIZES[a.size]
    try:
        out = report(a.dirs, a.commit, maps, variations)
    except Refuse as e:
        print(f"REFUSED: {e}")
        return 2
    if a.dry:
        out["dry"] = True
    print(("DRY RUN (practice games; not a result)\n" if a.dry else "") + text(out))
    if a.json:
        Path(a.json).write_text(json.dumps(out, indent=1, default=float) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
