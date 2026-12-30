"""Checks asked for by the second round of blind reviews of the workshop paper (16-17 Nov 2026; free; saved data only).

    python3 -I results/2026-11-16-review2-checks/tools/review2_checks.py SCRATCH_DIR [OUT]      # repo root

1. The planned family: every claim the paper labels planned or held out that is a test (22 since the authorship
   re-ask of 17 Nov added four; 25 since the talk replication of 17 Nov added three and widened the talk wins test to all
   105 games; 40 since the content re-ask of 17 Nov added PC1-PC4; 42 since the coordination control of 18 Nov added
   CC1-CC2), with a two-sided sign-flip
   p-value by map (exact where the per-map statistic is a whole number, else 200,000 random flips), then Holm's and
   Benjamini and Hochberg's corrections across the family. Two nulls whose statistic is not a difference of per-map
   sums use a normal approximation from their interval; one comparison of two groups uses Fisher's exact test.
2. The joint team's gain at the two search levels: the difference between the gains, with its interval and p.
3. Test-retest: the no-talk Haiku pair played twice on the same 35 games (through the Messages API, 2 Nov, and through
   the Claude subscription in the talk test, 14 Nov).
4. Draws in the round robin: who draws, and the head-to-head shares with a draw counted as half a game.
5. Games needed with fresh maps: two arenas whose maps are each drawn with replacement from the 35, against the
   paper's two disjoint halves of the 35; up to 200 maps (400 games) an arena.
6. The smallest effect each planned null result could detect (80% power, two-sided 5%), from its interval.
No game is played and no model is called.
"""
import collections
import contextlib
import csv
import importlib.util
import io
import json
import math
import random
import statistics
import sys
import tarfile
from fractions import Fraction
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
R = ROOT / "results"
FLIPS = 200_000


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


HP = module("haiku_power", R / "2026-11-15-haiku-team-power/tools/haiku_power.py")
QC = module("quick_checks", R / "2026-11-16-quick-checks/tools/quick_checks.py")
RC = module("route_check", R / "2026-11-14-talk-test/tools/route_check.py")
P2 = module("probe2", R / "2026-11-16-listening-probes/tools/probe2.py")
TALK = QC.TALK


# ---------------------------------------------------------------------------------------------------------------- tests
def sign_flip_exact(values):
    """Exact two-sided sign-flip p for the sum of per-map sums (whole numbers), by convolution (as compare.py does)."""
    d = [abs(round(v)) for v in values if round(v) != 0]
    assert all(abs(v - round(v)) < 1e-9 for v in values), "exact test needs whole-number per-map sums"
    dist = {0: 1}
    for x in d:
        nxt = collections.defaultdict(int)
        for s, c in dist.items():
            nxt[s + x] += c
            nxt[s - x] += c
        dist = nxt
    obs = abs(round(sum(values)))
    return sum(c for s, c in dist.items() if abs(s) >= obs) / 2 ** len(d)


def sign_flip_mc(values, n=FLIPS, seed=1):
    rnd = random.Random(seed)
    obs = abs(sum(values)) - 1e-9
    hit = sum(abs(sum(v if rnd.random() < 0.5 else -v for v in values)) >= obs for _ in range(n))
    return (hit + 1) / (n + 1)


def swap_pooled(per_map, n=FLIPS, seed=1):
    """Pooled difference (sum a / count a - sum b / count b over the maps) and its two-sided p from swapping the two arms'
    labels within each map at random."""
    def stat(flips):
        sa = ca = sb = cb = 0.0
        for (a, b), f in zip(per_map.values(), flips):
            (x, nx), (y, ny) = (b, a) if f else (a, b)
            sa, ca, sb, cb = sa + x, ca + nx, sb + y, cb + ny
        return sa / ca - sb / cb
    obs = stat([False] * len(per_map))
    rnd = random.Random(seed)
    hit = sum(abs(stat([rnd.random() < 0.5 for _ in per_map])) >= abs(obs) - 1e-12 for _ in range(n))
    return obs, (hit + 1) / (n + 1)


def normal_p(est, lo, hi):
    se = (hi - lo) / 3.92
    return math.erfc(abs(est) / se / math.sqrt(2))


def fisher_two_sided(k1, n1, k2, n2):
    """Fisher's exact test, two-sided (sum of tables no more likely than the observed), exact rationals."""
    k, n = k1 + k2, n1 + n2
    total = math.comb(n, k)
    prob = lambda x: Fraction(math.comb(n1, x) * math.comb(n2, k - x), total)  # noqa: E731
    obs = prob(k1)
    lo, hi = max(0, k - n2), min(k, n1)
    return float(sum(p for p in (prob(x) for x in range(lo, hi + 1)) if p <= obs))


def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    out, worst = [0.0] * len(ps), 0.0
    for rank, i in enumerate(order):
        worst = max(worst, min(1.0, ps[i] * (len(ps) - rank)))
        out[i] = worst
    return out


def bh(ps):
    m = len(ps)
    order = sorted(range(m), key=lambda i: ps[i], reverse=True)
    out, best = [0.0] * m, 1.0
    for j, i in enumerate(order):
        rank = m - j
        best = min(best, ps[i] * m / rank)
        out[i] = best
    return out


def boot_maps(per_map, n=10_000, seed=1):
    """Mean of per-map values over the maps, 95% interval with the maps resampled (as the paper's tools do)."""
    maps = sorted(per_map)
    rnd = random.Random(seed)
    xs = sorted(statistics.mean(per_map[maps[rnd.randrange(len(maps))]] for _ in maps) for _ in range(n))
    return statistics.mean(per_map[m] for m in maps), xs[int(0.025 * n)], xs[int(0.975 * n) - 1]


# --------------------------------------------------------------------------------------------------------------- loaders
def search_games(path):
    out = {}
    for r in map(json.loads, open(path)):
        out[(r["arm"], r["stage"], r["seed"])] = r["result"] == "won"
    return out


def duels():
    G = []
    for r in csv.DictReader(open(R / "2026-11-04-duel-diagnosis" / "per_game.csv")):
        G.append({"map": int(r["map"]), "p1": r["p1"], "p2": r["p2"], "result": r["result"]})
    for line in open(R / "2026-11-12-duels-unseen" / "outputs" / "diag_new.jsonl"):
        r = json.loads(line)
        G.append({"map": r["stage"], "p1": r["p1"], "p2": r["p2"], "result": r["result"]})
    assert len(G) == 1470
    return G


SOLO = {"Claude Opus 5.5": "opus", "gpt-6.1-sol": "sol", "Claude Sonnet 5.5": "sonnet", "Claude Haiku 5.5": "haiku",
        "gpt-6-luna": "luna", "GLM 5 (open weights)": "glm5", "TypeSafe Jev 1.14": "jev"}
CLOSE = [("sol", "opus"), ("luna", "sonnet"), ("luna", "haiku"), ("sonnet", "haiku")]


def solo_kills():
    k = collections.defaultdict(list)
    for r in csv.DictReader(open(R / "paper" / "per_game.csv")):
        if r["table"] == "common105" and r["player"] in SOLO:
            k[SOLO[r["player"]]].append(int(r["kills"]))
    assert all(len(v) == 105 for v in k.values()) and len(k) == 7
    return {p: sum(v) / 105 for p, v in k.items()}


def games_planning():
    """The fitting code and records of results/2026-11-15-games-planning (run up to its Check 1, output hidden)."""
    path = R / "2026-11-15-games-planning/tools/games_planning.py"
    src = path.read_text().split("# ---- Check 1", 1)[0]
    ns = {"__name__": "games_planning_part", "__file__": str(path)}
    with contextlib.redirect_stdout(io.StringIO()):
        exec(compile(src, str(path), "exec"), ns)  # noqa: S102 (our own committed analysis code)
    return ns


# ------------------------------------------------------------------------------------------------------------------ main
def main(scratch, out=None):
    scratch = Path(scratch)
    assert not scratch.exists() or not any(scratch.iterdir()), "SCRATCH_DIR must be empty"
    L = ["Checks for the second round of blind reviews (16-17 Nov 2026). Saved data only; no game, no model.", ""]
    fam = []  # (section, claim, paper number, reproduced estimate text, p, method)

    # --- teams: the two search levels
    weak = search_games(R / "2026-11-15-positive-control/outputs/games.jsonl")
    strong = search_games(R / "2026-11-16-strong-control/outputs/games.jsonl")
    keys = sorted({(s, v) for _, s, v in weak})
    assert len(keys) == 105 and sorted({(s, v) for _, s, v in strong}) == keys
    maps = sorted({s for s, _ in keys})

    def per_map(fn):
        return {m: sum(fn(m, v) for (s, v) in keys if s == m) for m in maps}
    d_weak = per_map(lambda m, v: weak[("joint", m, v)] - weak[("separate", m, v)])
    d_strong = per_map(lambda m, v: strong[("joint", m, v)] - strong[("separate", m, v)])
    fam.append(("teams", "Joint search beats separate search", "+12.4", f"{100 * sum(d_weak.values()) / 105:+.1f}",
                sign_flip_exact(list(d_weak.values())), "sign-flip, exact"))
    fam.append(("teams", "Stronger search: joint gains nothing", "0.0", f"{100 * sum(d_strong.values()) / 105:+.1f}",
                sign_flip_exact(list(d_strong.values())), "sign-flip, exact"))

    # --- teams: Haiku pair against the heeding scripts (as results/2026-11-16-four-teams loads them)
    heed = {**HP.load([R / "2026-11-14-team-fixes/outputs/team_runs_new.tar.xz"], lambda n: n.startswith("team_runs_heed/"), scratch / "h6"),
            **HP.load([R / "2026-11-15-haiku-team-power/outputs/heed78_runs.tar.xz"], lambda n: True, scratch / "h78")}
    haiku = {**HP.load(TALK, lambda n: "-notalk_" in n and "_seed6." in n, scratch / "k6"),
             **HP.load([R / "2026-11-15-haiku-team-power/outputs/haiku78_runs.tar.xz"], lambda n: "_seed7." in n or "_seed8." in n, scratch / "k78")}
    assert sorted(heed) == keys and sorted(haiku) == keys
    d_hh = per_map(lambda m, v: haiku[(m, v)]["won"] - heed[(m, v)]["won"])
    fam.append(("teams", "Haiku pair ties the heeding scripts", "0.0", f"{100 * sum(d_hh.values()) / 105:+.1f}",
                sign_flip_exact(list(d_hh.values())), "sign-flip, exact"))
    fam.append(("teams", "Same target, Haiku against heeding", "+0.8", "+0.8 (-1.3 to +2.9)", normal_p(0.8, -1.3, 2.9),
                "normal, from the interval"))
    fam.append(("teams", "Haiku obeys the teammate warning", "0 of 376", "0 of 376 against 390 of 696",
                fisher_two_sided(0, 376, 390, 696), "Fisher's exact"))

    # --- talk: whole games
    talk = HP.load(TALK, lambda n: "-talk_" in n, scratch / "talk")
    notalk = HP.load(TALK, lambda n: "-notalk_" in n, scratch / "notalk")
    for arm, g in (("talk", talk), ("notalk", notalk)):
        for (m, v) in g:
            g[(m, v)]["near"] = HP.TR.game(str(next((scratch / arm).glob(f"{m}_{v}_*.jsonl"))))["near"]
    tm = sorted(m for m, _ in talk)
    assert len(tm) == 35 and sorted(m for m, _ in notalk) == tm
    # The talk replication (17 Nov; results/2026-11-17-talk-replication, plan research_notes/talk_replication_plan_2026-11-17.md):
    # 70 new games with the channel (variations 7-8) against the Haiku pair's games without it. Its three planned tests
    # join the family, and the wins test covers all 105 games (it replaces the 35-game test, which the 105 contain).
    RR = module("replication_report", R / "2026-11-17-talk-replication/tools/replication_report.py")
    rt = RR.load([R / "2026-11-17-talk-replication/outputs/rep_runs.tar.xz"], lambda n: "_seed7." in n or "_seed8." in n,
                 scratch / "rep_talk")
    rn = RR.load([R / "2026-11-15-haiku-team-power/outputs/haiku78_runs.tar.xz"], lambda n: "_seed7." in n or "_seed8." in n,
                 scratch / "rep_notalk")
    assert sorted(rt) == sorted(rn) and len(rt) == 70
    rbm = {m: [k for k in sorted(rt) if k[0] == m] for m in tm}
    d_wins = {m: talk[(m, 6)]["won"] - notalk[(m, 6)]["won"] + sum(rt[k]["won"] - rn[k]["won"] for k in rbm[m]) for m in tm}
    fam.append(("talk", "Talk: wins (105 games)", "-5.7", f"{100 * sum(d_wins.values()) / 105:+.1f}",
                sign_flip_exact(list(d_wins.values())), "sign-flip, exact"))
    rep_still = {m: ((sum(rt[k]["still"] for k in rbm[m]), sum(rt[k]["field"] for k in rbm[m])),
                     (sum(rn[k]["still"] for k in rbm[m]), sum(rn[k]["field"] for k in rbm[m]))) for m in tm}
    est, p = swap_pooled(rep_still)
    fam.append(("talk", "Talk replicated: standing still (70 games)", "+18.9", f"{100 * est:+.1f}", p, f"label swap by map, {FLIPS:,}"))
    rep_near = {m: ((sum(sum(rt[k]["near"]) for k in rbm[m]), sum(len(rt[k]["near"]) for k in rbm[m])),
                    (sum(sum(rn[k]["near"]) for k in rbm[m]), sum(len(rn[k]["near"]) for k in rbm[m]))) for m in tm}
    est, p = swap_pooled(rep_near)
    fam.append(("talk", "Talk replicated: nearer the eagle (70 games)", "1.6 cells", f"{est:+.2f} cells", p,
                f"label swap by map, {FLIPS:,}"))
    d_first = {m: sum(rt[k]["first"] - rn[k]["first"] for k in rbm[m]) for m in tm}
    fam.append(("talk", "Talk replicated: from the first turn (70 games)", "+2.1", f"{100 * sum(d_first.values()) / 140:+.1f}",
                sign_flip_exact(list(d_first.values())), "sign-flip, exact"))
    share = lambda g: 100 * g["still"] / g["field"]  # noqa: E731
    held = [m for m in tm if m >= 13]
    # Pooled over the turns of the 23 held-out maps, as the paper's numbers are (results/2026-11-15-review-checks, C7).
    still = {m: ((talk[(m, 6)]["still"], talk[(m, 6)]["field"]), (notalk[(m, 6)]["still"], notalk[(m, 6)]["field"])) for m in held}
    est, p = swap_pooled(still)
    fam.append(("talk", "Talk: standing still (maps 13-35)", "+14.3", f"{100 * est:+.1f}", p, f"label swap by map, {FLIPS:,}"))
    near = {m: ((sum(talk[(m, 6)]["near"]), len(talk[(m, 6)]["near"])), (sum(notalk[(m, 6)]["near"]), len(notalk[(m, 6)]["near"])))
            for m in held}
    est, p = swap_pooled(near)
    fam.append(("talk", "Talk: nearer the eagle (maps 13-35)", "1.6 cells", f"{est:+.2f} cells", p, f"label swap by map, {FLIPS:,}"))
    st_t = QC.per_turn_stay(TALK, lambda n: "-talk_" in n)
    st_n = QC.per_turn_stay(TALK, lambda n: "-notalk_" in n)
    t1 = {m: (sum(s for t, s in st_t[m] if t == 1), sum(1 for t, s in st_t[m] if t == 1),
              sum(s for t, s in st_n[m] if t == 1), sum(1 for t, s in st_n[m] if t == 1)) for m in tm}
    assert all(a == 2 and b == 2 for _, a, _, b in t1.values()), "expected two tanks on the field at turn 1"
    d_t1 = {m: x[0] - x[2] for m, x in t1.items()}
    fam.append(("talk", "Talk: from the first turn", "+8.6", f"{100 * sum(d_t1.values()) / 70:+.1f}",
                sign_flip_exact(list(d_t1.values())), "sign-flip, exact"))
    fam.append(("talk", "Talk: no response to read requests", "-2.7", "-2.7 (-6.9 to +1.3)", normal_p(-2.7, -6.9, 1.3),
                "normal, from the interval"))

    # --- talk: re-asked moments
    first = P2.FIRST / "outputs"
    second = P2.FOLDER / "outputs"
    moments = {r["id"]: r for r in map(json.loads, open(first / "moments.jsonl"))}
    orders = {r["id"]: r for r in map(json.loads, open(P2.MOMENTS2))}
    ans = {}
    third = R / "2026-11-17-authorship-probes" / "outputs"
    for folder in (first, second, third):
        for name in ("answers_sample.jsonl", "answers_b1.jsonl", "answers_b2.jsonl", "answers_b3.jsonl"):
            for line in open(folder / name):
                if line.strip():
                    r = json.loads(line)
                    ans.setdefault((r["id"], r["version"]), r)
    ok = lambda i, v: (i, v) in ans and not ans[(i, v)].get("error") and ans[(i, v)].get("move") is not None  # noqa: E731
    stay = lambda i, v: int(ans[(i, v)]["move"] == "stop")  # noqa: E731
    four = [i for i in moments if all(ok(i, v) for v in "ABCD")]

    def contrast(ids, f):
        pm = collections.defaultdict(int)
        for i in ids:
            pm[moments[i]["map"]] += f(i)
        return 100 * sum(pm.values()) / len(ids), sign_flip_exact(list(pm.values())), len(ids)
    for x, y, claim, paper in (("A", "D", "Talk: re-asked, the channel", "+12.2"), ("A", "B", "Talk: re-asked, words against silence", "-0.3"),
                               ("A", "C", "Talk: re-asked, words against another game's", "+2.1")):
        est, p, n = contrast(four, lambda i, x=x, y=y: stay(i, x) - stay(i, y))
        fam.append(("talk", claim, paper, f"{est:+.1f} (n={n})", p, "sign-flip, exact"))
    sel = [i for i in orders if orders[i]["order"] and ok(i, "E") and ok(i, "A")]
    comp = lambda i, v: P2.complied(orders[i]["order"], ans[(i, v)]["move"])  # noqa: E731
    est, p, n = contrast(sel, lambda i: comp(i, "E") - comp(i, "A"))
    fam.append(("talk", "Talk: explicit orders followed (all orders)", "+28.6", f"{est:+.1f} (n={n})", p, "sign-flip, exact"))
    drive = [i for i in sel if orders[i]["order"]["kind"] == "drive"]
    est_drive, p_drive, n_drive = contrast(drive, lambda i: comp(i, "E") - comp(i, "A"))
    for x, y, claim, paper in (("F", "D", "Talk: the channel's rules alone", "+4.7"), ("B", "F", "Talk: the tank's own messages", "+7.8")):
        ids = [i for i in orders if ok(i, x) and ok(i, y)]
        est, p, n = contrast(ids, lambda i, x=x, y=y: stay(i, x) - stay(i, y))
        fam.append(("talk", claim, paper, f"{est:+.1f} (n={n})", p, "sign-flip, exact"))

    # The authorship re-ask (results/2026-11-17-authorship-probes; plan research_notes/authorship_probe_plan_2026-11-17.md).
    for x, y, claim, paper in (("H", "G", "Talk: own lines against teammate's, same count", "+1.0"),
                               ("H", "F", "Talk: the tank's own lines alone", "+5.5"),
                               ("G", "F", "Talk: the teammate's lines alone", "+4.4"),
                               ("A", "H", "Talk: teammate's lines added to own", "+2.1")):
        ids = [i for i in moments if ok(i, x) and ok(i, y)]
        est, p, n = contrast(ids, lambda i, x=x, y=y: stay(i, x) - stay(i, y))
        fam.append(("talk", claim, paper, f"{est:+.1f} (n={n})", p, "sign-flip, exact"))

    # The content re-ask (results/2026-11-17-content-probes; plan research_notes/content_probe_plan_2026-11-17.md): PC1-PC4
    # at the same 385 moments, against the earlier answers for A, C and F; runs only when all its answers are present.
    fourth = R / "2026-11-17-content-probes" / "outputs"
    batches4 = [fourth / f"answers_{b}.jsonl" for b in ("sample", "b1", "b2", "b3")]
    if all(f.exists() for f in batches4):
        for f in batches4:
            for line in open(f):
                if line.strip():
                    r = json.loads(line)
                    assert (r["id"], r["version"]) not in ans, "the content answers overlap earlier ones"
                    ans[(r["id"], r["version"])] = r
        for x, y, claim in (("N", "F", "Talk: content-free text over empty channel (PC1)"),
                            ("A", "N", "Talk: real words over content-free text (PC2)"),
                            ("A", "S", "Talk: holding language (PC3)"),
                            ("C", "L", "Talk: Haiku's words over Luna's (PC4)")):
            ids = [i for i in moments if ok(i, x) and ok(i, y)]
            est, p, n = contrast(ids, lambda i, x=x, y=y: stay(i, x) - stay(i, y))
            fam.append(("talk", claim, "", f"{est:+.1f} (n={n})", p, "sign-flip, exact"))

    # --- one Haiku controlling both tanks (17 Nov; results/2026-11-17-joint-control; plan
    # research_notes/joint_control_plan_2026-11-17.md): PJ1-PJ4, against the Haiku pair on the same 105 games.
    joint_archive = R / "2026-11-17-joint-control/outputs/joint_runs.tar.xz"
    if joint_archive.exists():
        JR = module("joint_report", R / "2026-11-17-joint-control/tools/joint_report.py")
        split, _ = JR.split_archive(joint_archive, scratch / "joint_split")
        one = HP.load([split], lambda n: True, scratch / "joint_one")
        assert sorted(one) == keys, "the one-Haiku games must cover the 105"
        d = per_map(lambda m, v: one[(m, v)]["won"] - haiku[(m, v)]["won"])
        fam.append(("teams", "One Haiku, both tanks: wins (PJ1)", "", f"{100 * sum(d.values()) / 105:+.1f}",
                    sign_flip_exact(list(d.values())), "sign-flip, exact"))
        d = per_map(lambda m, v: one[(m, v)]["ff"] - haiku[(m, v)]["ff"])
        fam.append(("teams", "One Haiku: hits on the teammate (PJ2)", "", f"{sum(d.values()) / 105:+.2f} a game",
                    sign_flip_exact(list(d.values())), "sign-flip, exact"))
        per = {m: ((sum(one[(m, v)]["same"] - one[(m, v)]["chance"] for (s, v) in keys if s == m),
                    sum(one[(m, v)]["both"] for (s, v) in keys if s == m)),
                   (sum(haiku[(m, v)]["same"] - haiku[(m, v)]["chance"] for (s, v) in keys if s == m),
                    sum(haiku[(m, v)]["both"] for (s, v) in keys if s == m))) for m in maps}
        est, p = swap_pooled(per)
        fam.append(("teams", "One Haiku: same target above chance (PJ3)", "", f"{100 * est:+.1f}", p, f"label swap by map, {FLIPS:,}"))
        per = {m: ((sum(one[(m, v)]["still"] for (s, v) in keys if s == m), sum(one[(m, v)]["field"] for (s, v) in keys if s == m)),
                   (sum(haiku[(m, v)]["still"] for (s, v) in keys if s == m), sum(haiku[(m, v)]["field"] for (s, v) in keys if s == m)))
               for m in maps}
        est, p = swap_pooled(per)
        fam.append(("teams", "One Haiku: staying put (PJ4)", "", f"{100 * est:+.1f}", p, f"label swap by map, {FLIPS:,}"))

    # --- GPT-6 Luna for teams and talk (17 Nov; results/2026-11-17-luna-teams-talk; plan
    # research_notes/luna_teams_talk_plan_2026-11-17.md): PL1, PL3 and PL5's three contrasts.
    luna_out = R / "2026-11-17-luna-teams-talk/outputs"
    if (luna_out / "luna_t_runs.tar.xz").exists():
        LT = RR.load([luna_out / "luna_t_runs.tar.xz"], lambda n: True, scratch / "luna_t")
        LK = RR.load([luna_out / "luna_k_runs.tar.xz"], lambda n: True, scratch / "luna_k")
        assert sorted(LT) == keys and sorted(LK) == [(m, 6) for m in maps], "Luna's games must cover the plan"
        d = per_map(lambda m, v: LT[(m, v)]["won"] - heed[(m, v)]["won"])
        fam.append(("teams", "Luna pair against the heeding scripts: wins (PL1)", "", f"{100 * sum(d.values()) / 105:+.1f}",
                    sign_flip_exact(list(d.values())), "sign-flip, exact"))
        per = {m: ((LK[(m, 6)]["still"], LK[(m, 6)]["field"]), (LT[(m, 6)]["still"], LT[(m, 6)]["field"])) for m in maps}
        est, p = swap_pooled(per)
        fam.append(("talk", "Luna talk: standing still (PL3)", "", f"{100 * est:+.1f}", p, f"label swap by map, {FLIPS:,}"))
        la = {}
        for name in ("probe_answers_sample.jsonl", "probe_answers_b1.jsonl", "probe_answers_b2.jsonl"):
            for line in open(luna_out / name):
                r = json.loads(line)
                la.setdefault((r["id"], r["version"]), r)
        lmo = {r["id"]: r for r in map(json.loads, open(luna_out / "probe_moments.jsonl"))}
        lok = lambda i, v: (i, v) in la and not la[(i, v)].get("error") and la[(i, v)].get("move") is not None  # noqa: E731
        lstay = lambda i, v: int(la[(i, v)]["move"] == "stop")  # noqa: E731
        for x, y, claim in (("A", "D", "Luna re-asked: the channel (PL5)"), ("A", "F", "Luna re-asked: message text (PL5)"),
                            ("H", "G", "Luna re-asked: own against teammate's lines (PL5)")):
            ids = [i for i in lmo if lok(i, x) and lok(i, y)]
            pm = collections.defaultdict(int)
            for i in ids:
                pm[lmo[i]["map"]] += lstay(i, x) - lstay(i, y)
            fam.append(("talk", claim, "", f"{100 * sum(pm.values()) / len(ids):+.1f} (n={len(ids)})",
                        sign_flip_exact(list(pm.values())), "sign-flip, exact"))

    # --- the search teams with the heeding scripts' hold-fire rule (17 Nov; results/2026-11-17-holdfire-control; plan
    # research_notes/holdfire_control_plan_2026-11-17.md): PH1 and PH2, from the harness's own check of every game.
    hold_pack = R / "2026-11-17-holdfire-control/outputs/holdfire_plans_games.tar.xz"
    if hold_pack.exists():
        import tarfile
        with tarfile.open(hold_pack) as tar:
            rows = [json.loads(x) for name in ("games-v6b.jsonl", "games-v78.jsonl")
                    for x in tar.extractfile(name).read().decode().splitlines() if x.strip()]
        assert all(r["as_predicted"] and not r["problems"] for r in rows), "every hold game replays as the search played it"
        hold = {(r["arm"], r["stage"], r["seed"]): r["result"] == "won" for r in rows}
        assert sorted({(s, v) for _, s, v in hold}) == keys and len(hold) == 210, "the hold games must cover the 105"
        d = per_map(lambda m, v: hold[("joint", m, v)] - hold[("separate", m, v)])
        fam.append(("teams", "Hold fire: joint against separate (PH1)", "", f"{100 * sum(d.values()) / 105:+.1f}",
                    sign_flip_exact(list(d.values())), "sign-flip, exact"))
        d = per_map(lambda m, v: hold[("separate", m, v)] - weak[("separate", m, v)])
        fam.append(("teams", "Hold fire: separate against the original (PH2)", "", f"{100 * sum(d.values()) / 105:+.1f}",
                    sign_flip_exact(list(d.values())), "sign-flip, exact"))

        # --- the coordination control (18 Nov; results/2026-11-18-coordination-control; plan
        # research_notes/coordination_control_plan_2026-11-18.md, step 2): armor needs both tanks within 3 s. CC1 (joint
        # minus the stronger separate search under the rule) and CC2 (that minus the same difference in the base game,
        # the hold-fire games above), from the harness's own check of every game; runs only when the counted games exist.
        cc = R / "2026-11-18-coordination-control/outputs/counted/games"
        if cc.exists():
            with tarfile.open(hold_pack) as tar:
                srows = [json.loads(x) for name in ("games-v6sb.jsonl", "games-v78s.jsonl")
                         for x in tar.extractfile(name).read().decode().splitlines() if x.strip()]
            assert all(r["as_predicted"] and not r["problems"] and r["arm"] == "separate" for r in srows)  # the five-future team
            base_strong = {(r["stage"], r["seed"]): r["result"] == "won" for r in srows}
            rule = {}
            for team in ("joint", "strong"):
                rs = [json.loads(x) for x in open(cc / f"games-full-{team}-pair180.jsonl") if x.strip()]
                assert all(r["as_predicted"] and not r["problems"] and r["armor_pair"] == 180 for r in rs), team
                rule[team] = {(r["stage"], r["seed"]): r["result"] == "won" for r in rs}
            assert sorted(rule["joint"]) == keys == sorted(rule["strong"]) == sorted(base_strong), "the 105 games"
            gap = lambda m, v: rule["joint"][(m, v)] - rule["strong"][(m, v)]  # noqa: E731
            d = per_map(gap)
            fam.append(("teams", "Armor needs both tanks: joint against stronger (CC1)", "", f"{100 * sum(d.values()) / 105:+.1f}",
                        sign_flip_exact(list(d.values())), "sign-flip, exact"))
            d = per_map(lambda m, v: gap(m, v) - (hold[("joint", m, v)] - base_strong[(m, v)]))
            fam.append(("teams", "Armor needs both tanks: minus the base game (CC2)", "", f"{100 * sum(d.values()) / 105:+.1f}",
                        sign_flip_exact(list(d.values())), "sign-flip, exact"))

    # --- head to head
    G = duels()
    kills = solo_kills()
    lead_pm = collections.defaultdict(int)
    so_pm = collections.defaultdict(int)
    decided = led = 0
    for g in G:
        if g["result"] not in ("p1", "p2"):
            continue
        w, lo_ = (g["p1"], g["p2"]) if g["result"] == "p1" else (g["p2"], g["p1"])
        decided += 1
        good = kills[w] > kills[lo_]
        led += good
        lead_pm[g["map"]] += 1 if good else -1
        if {w, lo_} == {"sol", "opus"}:
            so_pm[g["map"]] += 1 if w == "sol" else -1
    fam.append(("h2h", "Better solo agent wins", "81%", f"{100 * led / decided:.1f}% of {decided}",
                sign_flip_exact([lead_pm[m] for m in sorted(lead_pm)]), "sign-flip, exact"))
    fam.append(("h2h", "Sol over Opus (raw; planned with Holm over 10 pairs: 0.029)", "p=0.029",
                f"net {sum(so_pm.values()):+d} games", sign_flip_exact([so_pm[m] for m in sorted(so_pm)]), "sign-flip, exact"))

    # --- 1. the family and its corrections
    ps = [f[4] for f in fam]
    H, B = holm(ps), bh(ps)
    L.append(f"1. The planned family: {len(fam)} tests (every planned or held-out claim of the paper's Table 4 that is a test;")
    L.append("   the games-needed estimate is not a test). Two-sided p; Holm and Benjamini-Hochberg across all of them.")
    L.append(f"   {'claim':52}{'paper':>10}  {'reproduced':24}{'p':>10}{'Holm':>9}{'BH':>9}  method")
    for f, h, b in zip(fam, H, B):
        L.append(f"   {f[1][:52]:52}{f[2]:>10}  {f[3][:24]:24}{f[4]:>10.2g}{h:>9.3f}{b:>9.3f}  {f[5]}")
    L.append(f"   Holm keeps {sum(h <= 0.05 for h in H)} of {len(fam)} at 5%; Benjamini-Hochberg keeps {sum(b <= 0.05 for b in B)}.")
    L.append(f"   Drive orders alone (the descriptive split of the orders test): {est_drive:+.1f} (n={n_drive}), p = {p_drive:.2g}.")
    L.append("")

    # --- 1b. two team comparisons outside the family (exploratory or descriptive), with the same exact test
    d_eq = per_map(lambda m, v: strong[("separate", m, v)] - weak[("joint", m, v)])
    d_hs = per_map(lambda m, v: heed[(m, v)]["won"] - weak[("separate", m, v)])
    L.append("1b. Outside the family, the same exact test by map:")
    L.append(f"   stronger separate search (5 futures, 500 a turn) minus joint search (3 futures, 492 a turn): "
             f"{100 * sum(d_eq.values()) / 105:+.1f} points, p = {sign_flip_exact(list(d_eq.values())):.3f} (exploratory)")
    L.append(f"   heeding scripts minus separate search: {100 * sum(d_hs.values()) / 105:+.1f} points, "
             f"p = {sign_flip_exact(list(d_hs.values())):.3f} (descriptive)")
    L.append("")

    # --- 2. the joint gain at the two levels
    did = {m: d_weak[m] - d_strong[m] for m in maps}
    pt, lo, hi = boot_maps({m: 100 * did[m] / 3 for m in maps})
    L.append("2. The joint team's gain at the weaker level minus its gain at the stronger level, paired by game:")
    L.append(f"   {pt:+.1f} points ({lo:+.1f} to {hi:+.1f}), p = {sign_flip_exact(list(did.values())):.3f} (sign-flip, exact).")
    L.append("")

    # --- 3. test-retest of the no-talk Haiku pair (variation 6)
    cli = {m: RC.game(open(next((scratch / 'notalk').glob(f'{m}_6_*.jsonl'))).read().splitlines())[1] for m in tm}
    api = {}
    with tarfile.open(RC.API) as tar:
        for member in tar.getmembers():
            if member.isfile() and member.name.endswith("_seed6.jsonl"):
                m, g = RC.game(tar.extractfile(member).read().decode().splitlines())
                api[m] = g
    assert sorted(api) == tm
    both = sum(api[m]["won"] and cli[m]["won"] for m in tm)
    only_api = sum(api[m]["won"] and not cli[m]["won"] for m in tm)
    only_cli = sum(cli[m]["won"] and not api[m]["won"] for m in tm)
    s_api = {m: 100 * api[m]["still"] / api[m]["field"] for m in tm}
    s_cli = {m: 100 * cli[m]["still"] / cli[m]["field"] for m in tm}
    pt, lo, hi = boot_maps({m: s_cli[m] - s_api[m] for m in tm})
    pk, klo, khi = boot_maps({m: cli[m]["kills"] - api[m]["kills"] for m in tm})
    pooled = lambda g: 100 * sum(x["still"] for x in g.values()) / sum(x["field"] for x in g.values())  # noqa: E731
    L.append("3. Test-retest: the no-talk Haiku pair, the same 35 games (variation 6) played twice, through two routes:")
    L.append(f"   wins: API {sum(api[m]['won'] for m in tm)}, subscription {sum(cli[m]['won'] for m in tm)}; both won {both}, "
             f"only the API run {only_api}, only the subscription run {only_cli}, neither {35 - both - only_api - only_cli}; "
             f"the same result on {35 - only_api - only_cli} of 35 games.")
    L.append(f"   standing still (pooled): API {pooled(api):.1f}%, subscription {pooled(cli):.1f}%; per-map mean difference "
             f"{pt:+.1f} points ({lo:+.1f} to {hi:+.1f}); team kills {pk:+.2f} ({klo:+.2f} to {khi:+.2f}).")
    pt2, lo2, hi2 = boot_maps({m: share(talk[(m, 6)]) - share(notalk[(m, 6)]) for m in tm})
    L.append(f"   For scale, talk minus no talk on the same 35 games, per-map mean: {pt2:+.1f} points ({lo2:+.1f} to {hi2:+.1f}).")
    L.append("")

    # --- 4. draws
    draws = collections.Counter()
    pair_draws = collections.Counter()
    for g in G:
        if g["result"] not in ("p1", "p2"):
            draws[g["p1"]] += 1
            draws[g["p2"]] += 1
            pair_draws[tuple(sorted((g["p1"], g["p2"])))] += 1
    n_draws = sum(pair_draws.values())
    L.append(f"4. Draws: {n_draws} of {len(G)} games. Games drawn, by agent: " + ", ".join(f"{p} {c}" for p, c in draws.most_common()) + ".")
    L.append("   Pairs with the most draws: " + ", ".join(f"{a}-{b} {c}" for (a, b), c in pair_draws.most_common(6)) + ".")
    close = {tuple(sorted(p)) for p in CLOSE}
    for label, keep in (("all pairs", lambda pr: True), ("across tiers", lambda pr: pr not in close), ("close pairs", lambda pr: pr in close)):
        w = lo_ = dr = 0
        for g in G:
            pr = tuple(sorted((g["p1"], g["p2"])))
            if not keep(pr):
                continue
            if g["result"] not in ("p1", "p2"):
                dr += 1
                continue
            win, los = (g["p1"], g["p2"]) if g["result"] == "p1" else (g["p2"], g["p1"])
            w += kills[win] > kills[los]
            lo_ += kills[win] < kills[los]
        L.append(f"   {label:13}: the solo-kills leader wins {100 * w / (w + lo_):.1f}% of decided games; with a draw as half a "
                 f"game, {100 * (w + dr / 2) / (w + lo_ + dr):.1f}% of all ({dr} draws)")
    L.append("")

    # --- 5. games needed with fresh maps
    gp = games_planning()
    REC, PAIRS, leaders, bt_batch = gp["REC"], gp["PAIRS"], gp["leaders"], gp["bt_batch"]
    NAMES, Lm, P = gp["NAMES"], gp["L"], gp["P"]
    D = 2000
    rng = np.random.default_rng(1)
    flat = REC.reshape(Lm, P * 3)
    idx = {tuple(sorted(pr)): k for k, pr in enumerate(PAIRS)}
    close_k = [(idx[tuple(sorted(p))], p) for p in CLOSE]
    NS = (2, 5, 8, 12, 17, 25, 35, 50, 70, 100, 150, 200)
    L.append("5. Games needed: two arenas, each with n maps drawn with replacement from the 35 (each map played from both")
    L.append("   sides, so 2n games a pair); share of 2,000 draws in which they name the same leader (a level record never")
    L.append("   agrees), and the same order of all seven (Bradley-Terry, as in the paper). The paper's disjoint halves stop at 17 maps.")
    L.append(f"   {'maps':>5}{'games':>6}  " + "  ".join(f"{NAMES[a]}-{NAMES[b]:7}" for _, (a, b) in close_k)
             + "  median other 17   whole order")
    first_95 = {}
    for n in NS:
        ca = rng.multinomial(n, [1 / Lm] * Lm, size=D) @ flat
        cb = rng.multinomial(n, [1 / Lm] * Lm, size=D) @ flat
        A, Bb = ca.reshape(D, P, 3), cb.reshape(D, P, 3)
        la, lb = leaders(A), leaders(Bb)
        same = ((la == lb) & (la >= 0)).mean(axis=0)
        (oa, ta), (ob, tb) = bt_batch(A), bt_batch(Bb)
        order_same = ((oa == ob).all(axis=1) & ~ta & ~tb).mean()
        others = statistics.median(same[k] for k in range(P) if k not in {c for c, _ in close_k})
        for k, pr in close_k:
            if same[k] >= 0.95 and pr not in first_95:
                first_95[pr] = n
        L.append(f"   {n:>5}{2 * n:>6}  " + "  ".join(f"{100 * same[k]:13.1f}%" for k, _ in close_k)
                 + f"  {100 * others:13.1f}%  {100 * order_same:10.1f}%")
    L.append("   First n at which two fresh-map arenas agree on the pair's leader in 95% of draws: "
             + "; ".join(f"{NAMES[a]}-{NAMES[b]} {str(first_95[(a, b)]) + ' maps (' + str(2 * first_95[(a, b)]) + ' games)' if (a, b) in first_95 else 'not by 200 maps'}"
                         for _, (a, b) in close_k) + ".")
    L.append("")

    # --- 6. detectable effects of the planned nulls
    L.append("6. The smallest effect each null result could detect with 80% power (two-sided 5%): 2.80 standard errors, the")
    L.append("   standard error read from the 95% interval as its width / 3.92; and the largest effect the interval leaves open.")
    for claim, lo, hi in (("Stronger search: joint minus separate, points of wins", -11.4, 10.5),
                          ("Haiku pair minus heeding scripts, points of wins", -11.4, 10.5),
                          ("Same target, Haiku minus heeding, points", -1.3, 2.9),
                          ("Talk: wins, points", -28.6, 11.4),
                          ("Talk: read requests, points of standing still", -6.9, 1.3),
                          ("Re-asked: words against silence, points", -3.1, 2.6),
                          ("Re-asked: words against another game's, points", -1.3, 5.7)):
        se = (hi - lo) / 3.92
        L.append(f"   {claim:56} detectable {2.80 * se:5.1f}; the interval rules out effects beyond {lo:+.1f} and {hi:+.1f}")
    text = "\n".join(L) + "\n"
    if out:
        Path(out).parent.mkdir(parents=True, exist_ok=True)
        Path(out).write_text(text)
    print(text)


if __name__ == "__main__":
    main(*sys.argv[1:3])
