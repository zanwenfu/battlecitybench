"""Owed fixes 4 and 6 of docs/paper_plan.md section 3 (free; saved files only; no model, no network).

Fix 4, the free-for-all (Rule 2): the pair test fixed on 8 Nov (exact two-sided sign-flip by game on kills, Holm over
the 21 pairs; results/2026-11-08-review-followups/rule2_holm.md) covered only the first 12 games. The other 23 games
were played on 9 Nov, after that test was fixed. Here the same test is run, exactly, on (a) the first 12 games (must
reproduce 4 of 21), (b) the 23 later games alone, (c) all 35. The planned secondary measure, the rank correlation of
free-for-all kills with the solo kills of Table 1, is given for the same three sets (exact permutation p, 5,040 orders).

Fix 6, counts across folders: where the 1,470 one-on-one games, the 35 free-for-all games and Opus's limited-bullets
games come from, folder by folder.

    nice -n 10 python3 -I results/2026-12-14-owed-fixes/tools/owed_fixes.py
writes outputs/owed_fixes.md and outputs/owed_fixes.json in this folder.
"""
import collections
import csv
import glob
import itertools
import json
import tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[1]
R = ROOT / "results"
SOLO = {"sol": "gpt-6.1-sol", "opus": "Claude Opus 5.5", "luna": "gpt-6-luna", "haiku": "Claude Haiku 5.5",
        "jev": "TypeSafe Jev 1.14", "sonnet": "Claude Sonnet 5.5", "glm5": "GLM 5 (open weights)"}
NAMES = list(SOLO)


def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    adj, run = [0.0] * len(ps), 0.0
    for r, i in enumerate(order):
        run = max(run, (len(ps) - r) * ps[i])
        adj[i] = min(1.0, run)
    return adj


def signflip_exact(d):
    """Exact two-sided sign-flip p: share of the 2^n sign patterns whose |sum| is at least the observed |sum|."""
    dist = collections.Counter({0: 1})
    for x in d:
        new = collections.Counter()
        for s, c in dist.items():
            new[s + x] += c
            new[s - x] += c
        dist = new
    obs = abs(sum(d))
    return sum(c for s, c in dist.items() if abs(s) >= obs) / 2 ** len(d)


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


def spearman(a, b):
    ra, rb = ranks(a), ranks(b)
    ma, mb = sum(ra) / len(ra), sum(rb) / len(rb)
    num = sum((x - ma) * (y - mb) for x, y in zip(ra, rb))
    den = (sum((x - ma) ** 2 for x in ra) * sum((y - mb) ** 2 for y in rb)) ** 0.5
    return num / den


def spearman_exact(a, b):
    obs = spearman(a, b)
    perms = list(itertools.permutations(b))
    hits = sum(abs(spearman(a, list(p))) >= abs(obs) - 1e-12 for p in perms)
    return obs, hits / len(perms), len(perms)


# ---------- solo kills (Table 1: 105 games a model) ----------
solo = collections.defaultdict(list)
with open(R / "paper/per_game.csv", newline="") as f:
    for r in csv.DictReader(f):
        if r["table"] == "common105":
            solo[r["player"]].append(int(r["kills"]))
assert all(len(solo[n]) == 105 for n in SOLO.values()), {n: len(solo[n]) for n in SOLO.values()}
alone = {m: sum(solo[n]) / 105 for m, n in SOLO.items()}

# ---------- fix 4: the 35 free-for-all games ----------
arena = []  # (source folder, map, {name: kills})


def add_arena(src, text):
    rows = [json.loads(x) for x in text.splitlines() if x.strip()]
    c = rows[0]
    if c.get("arena_game") != "free-for-all" or c.get("decision_ticks") != 30:
        return
    end = [r for r in rows if r["type"] == "summary"][-1]
    kills = {c["names"][i]: (sum(s["kills"].values()) if isinstance(s["kills"], dict) else s["kills"])
             for i, s in enumerate(end["seats"])}
    arena.append((src, int(c["stage"]), kills))


for p in sorted(glob.glob(str(R / "2026-11-06-new-rules/logs-paid-sample/*.jsonl"))):
    add_arena("2026-11-06-new-rules", open(p).read())
with tarfile.open(R / "2026-11-09-full-package/logs/full-results.tar.xz") as tar:
    for m in sorted(tar.getmembers(), key=lambda m: m.name):
        if m.name.endswith(".jsonl") and "-ffa_" in m.name:
            add_arena("2026-11-09-full-package", tar.extractfile(m).read().decode())
first = [a for a in arena if a[0] == "2026-11-06-new-rules"]
later = [a for a in arena if a[0] == "2026-11-09-full-package"]
assert len(first) == 12 and len(later) == 23 and len({a[1] for a in arena}) == 35, (len(first), len(later))
assert not ({a[1] for a in first} & {a[1] for a in later})


def pair_family(games):
    n = len(games)
    mean = {m: sum(k[m] for _, _, k in games) / n for m in NAMES}
    order = sorted(NAMES, key=lambda m: -mean[m])
    tests = []
    for i, a in enumerate(order):
        for b in order[i + 1:]:
            d = [k[a] - k[b] for _, _, k in games]
            tests.append({"a": a, "b": b, "diff": sum(d) / n, "a_better": sum(x > 0 for x in d),
                          "b_better": sum(x < 0 for x in d), "p": signflip_exact(d)})
    for t, h in zip(tests, holm([t["p"] for t in tests])):
        t["holm"] = h
    rho, p, orders = spearman_exact([alone[m] for m in NAMES], [mean[m] for m in NAMES])
    return {"games": n, "mean": mean, "tests": tests, "clear": [f"{t['a']} > {t['b']}" for t in tests if t["holm"] < 0.05],
            "spearman": rho, "spearman_p": p, "orders": orders}


fam = {"first12": pair_family(first), "later23": pair_family(later), "all35": pair_family(arena)}
# Checks against the 8 Nov file (rule2_holm.md): 4 of 21 clear on the first 12; Sol > Haiku p 0.0024; rho +0.857, p 0.0238.
assert len(fam["first12"]["clear"]) == 4, fam["first12"]["clear"]
sh = [t for t in fam["first12"]["tests"] if {t["a"], t["b"]} == {"sol", "haiku"}][0]
assert abs(sh["p"] - 0.0024) < 0.00006, sh["p"]
assert abs(fam["first12"]["spearman"] - 0.857) < 0.001 and abs(fam["first12"]["spearman_p"] - 0.0238) < 0.00006
assert len(fam["all35"]["clear"]) == 7, fam["all35"]["clear"]  # the 200,000-draw result of 11-09-full-package

# ---------- fix 6: counts across folders ----------
manifest_folders = collections.defaultdict(set)
for p in glob.glob(str(R / "*/sweeps/*.json")):
    manifest_folders[Path(p).stem].add(Path(p).parts[-3])
duels = []
for r in csv.DictReader(open(R / "2026-11-04-duel-diagnosis/per_game.csv")):
    duels.append((r["log"], r["sweep"], r["result"]))
for line in open(R / "2026-11-12-duels-unseen/outputs/diag_new.jsonl"):
    r = json.loads(line)
    duels.append((r["log"], r["sweep"], r["result"]))
assert len(duels) == 1470 and len({d[0] for d in duels}) == 1470
decided = [d for d in duels if d[2] in ("p1", "p2")]
assert len(decided) == 1413
# the folder whose log archive holds each game (first archive in name order, as in 11-09-full-package/tools/opponents7.py)
archives = sorted(glob.glob(str(R / "2026-11-0[34]-*/logs/*.tar.xz"))) + [str(R / "2026-11-09-full-package/logs/full-results.tar.xz")]
want = {d[0] for d in duels}
log_folder = {}
for a in archives:
    with tarfile.open(a) as tar:
        for name in tar.getnames():
            base = name.rsplit("/", 1)[-1]
            if base in want and base not in log_folder:
                log_folder[base] = Path(a).parts[-3]
missing = sorted(want - set(log_folder))
by_folder = collections.Counter(log_folder.get(d[0], "not in any archive") for d in duels)
by_folder_decided = collections.Counter(log_folder.get(d[0], "not in any archive") for d in decided)
by_manifest = collections.Counter("+".join(sorted(manifest_folders.get(d[1], {"no manifest"}))) for d in duels)

# Opus's limited-bullets games (sweeps whose label ends in "opus-am"), by folder, and the maps they cover
opus_am = collections.defaultdict(set)
for p in glob.glob(str(R / "*/sweeps/*opus-am.json")):
    m = json.loads(Path(p).read_text())
    for g in m["games"]:
        opus_am[Path(p).parts[-3]].add(g["stage"])
opus_all = set().union(*opus_am.values())

# ---------- write ----------
L = ["# Owed fixes 4 and 6 (written by tools/owed_fixes.py; saved files only)", ""]
L += ["## Fix 4. The free-for-all: the 8 Nov pair test on the 23 later games and on all 35", "",
      "Test: exact two-sided sign-flip by game on the kills difference (every sign pattern counted), Holm over the 21 "
      "pairs, as fixed on 8 Nov (`results/2026-11-08-review-followups/rule2_holm.md`) before the 23 later games were "
      "played on 9 Nov. Rank correlation: Spearman between free-for-all kills and solo kills (Table 1, 105 games a "
      "model), exact p over the 5,040 orders.", "",
      "Checks passed: the first 12 games give 4 of 21 clear pairs and Sol > Haiku p 0.0024, as on 8 Nov; rho +0.857, "
      "p 0.0238, as on 8 Nov; all 35 give the same 7 of 21 clear pairs as the 200,000-draw test of 9 Nov.", "",
      "| Games | Maps | Clear pairs after Holm | Which | Rank correlation with solo kills (exact p) |", "|---|---|---|---|---|"]
for key, label in (("first12", "first 12 (8 Nov test)"), ("later23", "23 later (played after the test was fixed)"), ("all35", "all 35")):
    f = fam[key]
    games = first if key == "first12" else later if key == "later23" else arena
    L.append(f"| {label} | {', '.join(str(s) for s in sorted(a[1] for a in games))} | {len(f['clear'])} of 21 | "
             f"{'; '.join(f['clear'])} | {f['spearman']:+.3f} ({f['spearman_p']:.4f}) |")
L += ["", "Kills a game:", "", "| Agent | Solo (Table 1) | First 12 | Later 23 | All 35 |", "|---|---|---|---|---|"]
for m in sorted(NAMES, key=lambda m: -alone[m]):
    L.append(f"| {m} | {alone[m]:.2f} | {fam['first12']['mean'][m]:.2f} | {fam['later23']['mean'][m]:.2f} | {fam['all35']['mean'][m]:.2f} |")
for key, label in (("later23", "the 23 later games"), ("all35", "all 35 games")):
    L += ["", f"Every pair, {label}:", "", "| Pair | Kills a game, difference | Games a better / b better | Exact p | Holm |",
          "|---|---|---|---|---|"]
    for t in fam[key]["tests"]:
        L.append(f"| {t['a']} > {t['b']} | {t['diff']:+.2f} | {t['a_better']} / {t['b_better']} | {t['p']:.4f} | {t['holm']:.4f} |")
L += ["", "## Fix 6. Counts across folders", "",
      f"**One-on-one games:** {len(duels)} games, {len(decided)} decided (700 from `2026-11-04-duel-diagnosis/per_game.csv`, "
      "770 from `2026-11-12-duels-unseen/outputs/diag_new.jsonl`, as in `2026-11-12-wmac-numbers/duel_all.py`). "
      "The folder whose log archive holds each game:", "", "| Folder | Games | Decided |", "|---|---|---|"]
for k, v in sorted(by_folder.items()):
    L.append(f"| {k} | {v} | {by_folder_decided[k]} |")
L.append(f"\nGames whose log is in no archive: {len(missing)}.")
L += ["", "By the folder of the sweep's manifest (where the run was recorded):", "", "| Folder | Games |", "|---|---|"]
for k, v in sorted(by_manifest.items()):
    L.append(f"| {k} | {v} |")
L += ["", f"**Free-for-all:** {len(arena)} games: {len(first)} in `2026-11-06-new-rules` (maps "
      f"{', '.join(str(a[1]) for a in sorted(first, key=lambda a: a[1]))}), {len(later)} in `2026-11-09-full-package`.", "",
      f"**Opus's limited-bullets games** (sweep labels ending in 'opus-am'): {len(opus_all)} maps in all; "
      + "; ".join(f"`{k}` {len(v)} maps ({', '.join(str(s) for s in sorted(v))})" for k, v in sorted(opus_am.items())) + "."]
(HERE / "outputs/owed_fixes.md").write_text("\n".join(L) + "\n")
out = {"fix4": fam, "fix6": {"duels": len(duels), "decided": len(decided), "by_log_folder": by_folder,
                             "by_log_folder_decided": by_folder_decided, "by_manifest_folder": by_manifest,
                             "missing_logs": missing, "ffa_first12": len(first), "ffa_later23": len(later),
                             "opus_ammo_maps": {k: sorted(v) for k, v in opus_am.items()}}}
(HERE / "outputs/owed_fixes.json").write_text(json.dumps(out, indent=1, default=float) + "\n")
print("fix 4: clear pairs", {k: len(v["clear"]) for k, v in fam.items()},
      "rho", {k: round(v["spearman"], 3) for k, v in fam.items()})
print("fix 6: duels", len(duels), "decided", len(decided), dict(by_folder), "missing", len(missing))
print("opus ammo", {k: len(v) for k, v in opus_am.items()}, "maps", len(opus_all))
