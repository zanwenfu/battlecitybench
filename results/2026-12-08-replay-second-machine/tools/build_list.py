"""Step 7 of the A2 list: build the list from the steps before. Read-only on the repo.

The folder tables below are the list rule (plan section 3.1). Git: every log no earlier pass hashed must fall under a
prefix of FAM, which gives its results folder, family and tier, or the build stops. Duke: every log from duke_only.py
must fall under a prefix of DUKE, or the build stops (Amendment 4: this includes the Duke logs listed by their path,
duke_only.py rule (c); the scripts35 row's family now names all 35 maps, and check_focus has its own row). Laptop:
every laptop-only log modified after the cut and before the end. Logs with the same bytes (git and laptop) count once;
later copies are listed on the first one's row. Duke logs are listed by path and size: their bytes are read only on the
machine, so two listed Duke logs may share bytes (Amendment 4: both stay listed, and counts are by path).

Writes WORK/game_list_ondisk.tsv (file names exactly as on disk), WORK/game_list.tsv (the copy committed beside the plan:
the same rows, with another person's name withheld in two laptop file names) and WORK/checkpoints.tsv, and prints both
fingerprints.

Usage: python3 -I build_list.py WORK
"""
import collections, hashlib, json, os, re, sys

work = sys.argv[1]
inv = [json.loads(l) for l in open(os.path.join(work, "inventory.jsonl"))]
duke_only = json.load(open(os.path.join(work, "duke_only_after.json")))
laptop = json.load(open(os.path.join(work, "laptop_runs.json")))

# Git: (prefix under results/, family, tier). Tier A: behind a result; R: kept record; P: practice with stand-ins.
FAM = [
    ("2026-11-08-limited-bullets/logs-paid-once/", "T1 bullets, models (8 Nov evening)", "A"),
    ("2026-11-08-q1q2/", "S1 hints off and T1 bullets, models", "A"),
    ("2026-11-08-new-rules-2/logs/still-results", "T1 standing-still rule, models", "A"),
    ("2026-11-08-new-rules-2/logs/still2-results", "T1 standing-still rule, count only, models", "A"),
    ("2026-11-08-new-rules-2/logs-per-game", "T1 new rules, scripts", "A"),
    ("2026-11-08-final-runs/", "S1 hints off and T1 bullets, models (final list)", "A"),
    ("2026-11-09-full-package/", "S3 duels, free-for-all, one against two, Opus bullets (models)", "A"),
    ("2026-11-09-appendix-topics/", "first single games before the freeze (1 Nov, models)", "A"),
    ("2026-11-14-group-additions/", "S4 careful-script team", "A"),
    ("2026-11-14-talk-test/", "S5 talk test, Haiku pairs", "A"),
    ("2026-11-14-team-fixes/", "S4 heeding and split script teams", "A"),
    ("2026-11-15-haiku-team-power/outputs/haiku78", "S4 Haiku pairs, variations 7-8", "A"),
    ("2026-11-15-haiku-team-power/outputs/heed78", "S4 heeding scripts, variations 7-8", "A"),
    ("2026-11-15-positive-control/outputs/runs.tar", "S4 search teams, weaker search", "A"),
    ("2026-11-15-positive-control/outputs/runs_check", "S4 search teams, 2-map check", "R"),
    ("2026-11-15-team-control/", "S4 guard and focus-fire script teams", "A"),
    ("2026-11-16-strong-control/outputs/calibration", "S4 search calibration (variation 1)", "A"),
    ("2026-11-16-strong-control/outputs/runs.tar", "S4 search teams, stronger search", "A"),
    ("2026-11-17-holdfire-control/outputs/holdfire_runs", "S4 hold-fire search teams", "A"),
    ("2026-11-17-holdfire-control/outputs/holdfire_plans_games", "S4 hold-fire sample games", "R"),
    ("2026-11-17-holdfire-control/outputs/batch1_first_run", "S4 hold-fire first run (set aside)", "R"),
    ("2026-11-17-joint-control/", "S4 one Haiku for both tanks", "A"),
    ("2026-11-17-luna-teams-talk/outputs/luna_k", "S5 Luna talk", "A"),
    ("2026-11-17-luna-teams-talk/outputs/luna_t", "S4 Luna pairs", "A"),
    ("2026-11-17-luna-teams-talk/outputs/luna_lost", "Luna games lost to the key (partial)", "R"),
    ("2026-11-17-talk-replication/outputs/rep_runs", "S5 talk replication, Haiku pairs", "A"),
    ("2026-11-17-talk-replication/outputs/rep_dry", "talk replication dry run (stand-ins)", "P"),
    ("2026-11-18-coordination-control/outputs/counted/cc_runs", "P-variant coordination reward, search teams", "A"),
    ("2026-11-18-coordination-control/outputs/counted/cc_script", "P-variant coordination reward, script teams", "A"),
    ("2026-11-18-coordination-control/outputs/screen/cc_screen_runs", "P-variant screen games", "A"),
    ("2026-11-18-coordination-control/outputs/screen/cc_screen_tests", "P-variant screen test batches", "R"),
]
# Duke: (path prefix in the archive, family, tier, results folder)
DUKE = [
    ("repo/runs/", "S3 side-bias test, scripts (4 Nov; never hashed)", "A", "2026-11-04-duel-35-maps"),
    ("model-vs-script-2026-11-14/hunt_runs/", "S1 stronger scripts (hunt ladder)", "A", "2026-11-14-stronger-script"),
    ("model-vs-script-2026-11-14/check_focus/", "S4 focus-fire script team, 2-map check", "R", "2026-11-15-team-control"),
    ("moments-2026-11-11/aware_runs/", "T1 bullet-aware scripts", "A", "2026-11-12-bullets-why"),
    ("moments-2026-11-11/scripts35_runs/", "T1 scripts on all 35 maps (scripts35 job)", "A", "2026-11-12-bullets-why"),
    ("final/", "final list practice (stand-ins)", "P", "2026-11-08-final-runs"),
    ("q12/", "two questions practice (stand-ins)", "P", "2026-11-08-q1q2"),
    ("still/", "standing-still practice (stand-ins)", "P", "2026-11-08-new-rules-2"),
    ("still2/", "standing-still count practice (stand-ins)", "P", "2026-11-08-new-rules-2"),
    ("joint-2026-11-17/", "one-Haiku practice (stand-ins)", "P", "2026-11-17-joint-control"),
    ("luna-2026-11-17/", "Luna practice (stand-ins)", "P", "2026-11-17-luna-teams-talk"),
    ("talk-2026-11-14/", "talk practice (stand-ins)", "P", "2026-11-14-talk-test"),
]


def fam_git(c):
    c2 = c.replace("results/", "", 1)
    for p, lab, t in FAM:
        if c2.startswith(p):
            return c2.split("/")[0], lab, t
    raise SystemExit("no family for " + c)


def kind(r):
    if r.get("model") == "human" or r.get("provider") == "human":
        return "realtime/human"
    prov = r.get("provider")
    who = "script" if prov == "none" else ("practice" if prov == "practice" else "model")
    if r.get("arena_game"):
        shape = "arena-" + r["arena_game"]
    elif r.get("versus"):
        shape = "duel"
    elif r.get("players", 1) >= 2 or r.get("p2"):
        shape = "team" + ("-joint" if r.get("joint") else "") + ("-talk" if r.get("talk") else "")
    else:
        shape = "solo"
    rule = r.get("prompt_version") or "1.2"
    extra = []
    for k in ("ammo", "fire_once", "still_limit"):
        if r.get(k) not in (None, False):
            extra.append(k)
    if "armor_pair" in r.get("cfg_keys", []): extra.append("armor_pair")
    if "eagle_open" in r.get("cfg_keys", []): extra.append("eagle_open")
    if r.get("assist") is False: extra.append("no-hints")
    return f'{r.get("mode") or "turn"}/{who}/{shape}/{rule}' + ("/" + "+".join(extra) if extra else "")


def withheld(name):
    """Another person's name in a laptop file name is not committed; the SHA-256 still names the file."""
    return re.sub(r"_human-[^_]+_", "_human-withheld_", name)


rows = []; seen = {}
order = {"A": 0, "R": 1, "P": 2}
unc = [r for r in inv if not r["cov"]]
unc.sort(key=lambda r: (order[fam_git(r["container"])[2]], r["container"], r["member"] or ""))
for r in unc:
    folder, lab, tier = fam_git(r["container"])
    if r["sha256"] in seen:
        seen[r["sha256"]]["copies"].append(r["container"] + ("::" + r["member"] if r["member"] else ""))
        continue
    row = {"where": "git", "source": r["container"], "member": r["member"] or "", "sha256": r["sha256"], "bytes": r["bytes"],
           "folder": folder, "family": lab, "tier": tier, "kind": kind(r), "seed": r.get("seed"), "stage": r.get("stage"),
           "complete": r.get("last_type") == "summary", "copies": [], "turns": r.get("turns"), "checkpoints": r.get("checkpoints")}
    seen[r["sha256"]] = row; rows.append(row)
for g in duke_only:
    for p, lab, tier, folder in DUKE:
        if g["path"].startswith(p):
            break
    else:
        raise SystemExit("no family for " + g["path"])
    b = os.path.basename(g["path"])
    mm = re.search(r"_stage(\d+)_seed(\d+)\.jsonl$", b)
    rows.append({"where": "duke", "source": "bcb-duke-final.tar.gz", "member": g["path"], "sha256": "", "bytes": g["size"],
                 "folder": folder, "family": lab, "tier": tier, "kind": "turn/" + ("practice" if tier == "P" else "script") + "/solo/(from log)",
                 "seed": int(mm.group(2)), "stage": mm.group(1), "complete": None, "copies": [], "turns": None, "checkpoints": None})
for l in laptop:
    if list(l["key"]) == ["after", "laptop-only"]:
        hum = l["provider"] == "human"
        rows.append({"where": "laptop", "source": "runs/", "member": l["file"], "sha256": l["sha256"], "bytes": l["bytes"],
                     "folder": "(runs/ only)", "family": "another person's games (10 Nov)" if hum else "launcher starts with no turn (10 Nov; credit error)",
                     "tier": "R", "kind": "realtime/human" if hum else "turn/model/solo/start-only", "seed": l["seed"], "stage": l["stage"],
                     "complete": l["last_type"] == "summary", "copies": [], "turns": l.get("turns"), "checkpoints": l.get("checkpoints")})
print("unique games:", len(rows))
print(collections.Counter((r["tier"], r["where"]) for r in rows))
byfam = collections.OrderedDict()
for r in rows:
    byfam.setdefault((r["tier"], r["folder"], r["family"]), []).append(r)
print()
for (t, f, lab), rs in byfam.items():
    seeds = sorted({r["seed"] for r in rs if r["seed"] is not None})
    print(f'{t} | {f} | {lab} | {len(rs)} | {",".join(map(str, seeds))} | kinds={len({r["kind"] for r in rs})} | copies={sum(len(r["copies"]) for r in rs)} | incomplete={sum(1 for r in rs if r["complete"] is False)}')
kinds = collections.Counter(r["kind"] for r in rows)
print("\nkinds:", len(kinds))
for k, n in sorted(kinds.items()):
    print(f"{n:6d} {k}")

# Checkpoints: what the checkpoint check can compare, by family (Duke logs are read only on the machine).
with open(os.path.join(work, "checkpoints.tsv"), "w") as fo:
    fo.write("tier\tfolder\tfamily\tlogs\tno_turn\tturns_no_checkpoint\tsome_turns_without\tall_turns_with\tunknown\n")
    print("\ncheckpoints by family: logs | no turn | turns, no checkpoint | some turns without | every turn | not read")
    for (t, f, lab), rs in byfam.items():
        z = sum(1 for r in rs if r["turns"] == 0)
        nc = sum(1 for r in rs if r["turns"] and not r["checkpoints"])
        part = sum(1 for r in rs if r["turns"] and r["checkpoints"] and r["checkpoints"] < r["turns"])
        full = sum(1 for r in rs if r["turns"] and r["checkpoints"] == r["turns"])
        unk = sum(1 for r in rs if r["turns"] is None)
        fo.write(f"{t}\t{f}\t{lab}\t{len(rs)}\t{z}\t{nc}\t{part}\t{full}\t{unk}\n")
        if z or nc or part or unk:
            print(f"  {t} | {f} | {lab} | {len(rs)} | {z} | {nc} | {part} | {full} | {unk}")

# The same for every git log at the commit, hashed before or not, by results folder: the Duke families' formats are
# judged from git logs written by the same code.
byf = collections.defaultdict(lambda: [0, 0, 0, 0])
for r in inv:
    k = r["container"].split("/")[1]
    byf[k][0] += 1
    byf[k][1] += r.get("turns") == 0
    byf[k][2] += bool(r.get("turns")) and not r.get("checkpoints")
    byf[k][3] += bool(r.get("turns")) and bool(r.get("checkpoints")) and r["checkpoints"] < r["turns"]
with open(os.path.join(work, "checkpoints_all_git.tsv"), "w") as fo:
    fo.write("results_folder\tlogs\tno_turn\tturns_no_checkpoint\tsome_turns_without\n")
    for k in sorted(byf):
        fo.write(k + "\t" + "\t".join(map(str, byf[k])) + "\n")


def write(path, name_of):
    lines = sorted(f'{r["where"]}\t{r["source"]}\t{name_of(r)}\t{r["sha256"] or r["bytes"]}' for r in rows)
    fp = hashlib.sha256(("\n".join(lines) + "\n").encode()).hexdigest()
    with open(path, "w") as fo:
        fo.write("where\tsource\tmember\tsha256_or_bytes\ttier\tfolder\tfamily\tkind\tstage\tseed\tcomplete\tcopies\n")
        for r in sorted(rows, key=lambda r: (r["where"], r["source"], r["member"])):
            fo.write("\t".join(map(str, [r["where"], r["source"], name_of(r), r["sha256"] or r["bytes"], r["tier"], r["folder"],
                                         r["family"], r["kind"], r["stage"], r["seed"], r["complete"], ";".join(r["copies"])])) + "\n")
    return fp, len(lines), hashlib.sha256(open(path, "rb").read()).hexdigest()


fp, n, fsha = write(os.path.join(work, "game_list_ondisk.tsv"), lambda r: r["member"])
print(f"\nfingerprint, names as on disk: {fp} lines: {n} (game_list_ondisk.tsv SHA-256 {fsha})")
fp2, n2, fsha2 = write(os.path.join(work, "game_list.tsv"),
                       lambda r: withheld(r["member"]) if r["where"] == "laptop" else r["member"])
print(f"fingerprint, as committed:    {fp2} lines: {n2} (game_list.tsv SHA-256 {fsha2})")
