"""Write code_map.tsv: the code each A2 family is replayed with, fixed from written records before any replay.

Every row names its evidence: a job script, a job log line, a README sentence, the Duke archive's checkouts list or
the commit history. No row was chosen or may be changed by looking at a replay result (plan section 4).

Roles: "played" is the code that played the games (passes 1 and 2); "also" is a second code run beside it for the same
games and reported, never counted in its place (the 1 Nov games, plan section 4); "current" is the current code (plan
section 5.3); "reask" is the code each re-ask's build step ran with (plan section 5.5).

Code kinds: "duke-folder" means the folder is taken from the Duke archive as it is (its python/ package and its built
env/dist/server.mjs, links followed as on Duke); "git+duke-server" means python/ from the commit and the server built on
Duke, kept in the archive (code22 and code35 were plain git checkouts whose tracked files the archive left out because
they equal the commit); "git" means python/ and env/ from the commit, the server built from it on the machine
(`npm ci`, `npm run build`). For each git commit it records the git tree ids of python/, env/ and battle-city/, which pin
their exact content. For Duke folders it records what the machine must find before pass 1: the server's size (from the
archive's manifest), the first 16 hex digits of its SHA-256 where a job log printed them, and the COMMIT file's text
where the folder has one.

Usage: python3 -I code_map.py REPO LIST_COMMIT CURRENT_COMMIT GAME_LIST.tsv OUT.tsv
"""
import csv, datetime, re, subprocess, sys

repo, list_commit, current_commit, game_list, out = sys.argv[1:6]


def git(*a):
    return subprocess.run(["git", "-C", repo, *a], capture_output=True, text=True, check=True).stdout


def full(c):
    return git("rev-parse", "--verify", c + "^{commit}").strip()


def trees(c):
    return [git("rev-parse", f"{c}:{p}").strip() for p in ("python", "env", "battle-city")]


FP = [l.split() for l in git("log", "--first-parent", "--format=%H %ct", list_commit).splitlines()]


def before(ts):
    """The newest commit on master's first-parent line committed strictly before the UTC time ts."""
    for h, ct in FP:
        if int(ct) < ts:
            return h
    raise SystemExit("no commit before " + str(ts))


def start_of(name):
    m = re.match(r"(\d{8}T\d{6})Z_", name)
    return datetime.datetime.strptime(m.group(1), "%Y%m%dT%H%M%S").replace(tzinfo=datetime.timezone.utc).timestamp()


C = {k: full(v) for k, v in {
    "code22": "3a2eb34c15f9", "code24": "b52a08c4cdf0", "code35": "ce656c3253cc", "dd00558": "dd00558",
    "f2e7f75": "f2e7f75", "43f12a4": "43f12a4", "1008287": "1008287", "c340a67": "c340a67", "3a901e0": "3a901e0",
    "bca3f27": "bca3f27", "f56a052": "f56a052", "current": current_commit}.items()}

S259 = "259713 bytes"
# (results folder, family as in game_list.tsv, first machine, kind, code, server, expect, evidence)
FAMILIES = [
    ("2026-11-04-duel-35-maps", "S3 side-bias test, scripts (4 Nov; never hashed)", "Duke", "git+duke-server", C["code22"],
     "code22/env/dist/server.mjs", "server 240373 bytes",
     "jobs/sidebias.sbatch: CODE=$D/code22; Duke checkouts.tsv: ./code22 at 3a2eb34c15f9"),
    ("2026-11-08-q1q2", "S1 hints off and T1 bullets, models", "Duke", "git+duke-server", C["code35"],
     "code35/env/dist/server.mjs", "server 256083 bytes, SHA-256 108c9872353cac3b...",
     "cluster/q12.sbatch: CODE=$D/code35; cluster logs: 'code ce656c3, server 108c9872353cac3b'; checkouts.tsv"),
    ("2026-11-08-limited-bullets", "T1 bullets, models (8 Nov evening)", "Duke", "git+duke-server", C["code35"],
     "code35/env/dist/server.mjs", "server 256083 bytes, SHA-256 108c9872353cac3b...",
     "cluster/ammo2-paid.sbatch: 'commit ce656c3 (code35)'; cluster logs print the same code and server"),
    ("2026-11-08-q1q2", "two questions practice (stand-ins)", "Duke", "git+duke-server", C["code35"],
     "code35/env/dist/server.mjs", "server 256083 bytes, SHA-256 108c9872353cac3b...",
     "cluster/q12.sbatch (its dry and practice modes write to $W=q12/)"),
    ("2026-11-08-new-rules-2", "T1 standing-still rule, models", "Duke", "duke-folder", "code36",
     "code36/env/dist/server.mjs", "COMMIT '01fb61e' (the branch commit, which master merged as a05279c with the same "
     "python/, env/ and battle-city/; plan Amendment 3); server " + S259 + ", SHA-256 4596c5aca704455d...",
     "cluster/still.sbatch: CODE=$D/code36; lines 10-11: 'the merged rules (branch 01fb61e, master a05279c), copied to "
     "code36 with its server build (sha256 4596c5aca704455d)'; line 52 prints the COMMIT file, and the job's log "
     "(logs/still-results.tar.xz, bcb-still-13483490.log line 4) says 'paid: code 01fb61e, server 4596c5aca704455d'; "
     "README line 158; Duke manifest: code36/COMMIT is 8 bytes, last written 8 Nov 6:47:57 pm ET, before a05279c "
     "existed (7:00:22 pm ET)"),
    ("2026-11-08-new-rules-2", "standing-still practice (stand-ins)", "Duke", "duke-folder", "code36",
     "code36/env/dist/server.mjs", "as the row above", "cluster/still.sbatch (practice mode writes to $W=still/)"),
    ("2026-11-08-new-rules-2", "T1 standing-still rule, count only, models", "Duke", "duke-folder", "code37",
     "code37/env/dist/server.mjs", "COMMIT '1902d15'; server " + S259 + ", SHA-256 4596c5aca704455d...",
     "cluster/still2.sbatch: CODE=$D/code37, 'master 1902d15, copied to code37 with the server build of code36'; README line 199"),
    ("2026-11-08-new-rules-2", "standing-still count practice (stand-ins)", "Duke", "duke-folder", "code37",
     "code37/env/dist/server.mjs", "as the row above", "cluster/still2.sbatch (practice mode writes to $W=still2/)"),
    ("2026-11-08-new-rules-2", "T1 new rules, scripts", "laptop", "git", C["dd00558"], "built from the commit", "",
     "README line 108: script test on the laptop, 8 Nov 6:26-6:34 pm ET; dd00558 (6:26:12 pm ET) adds the two rules and "
     "the test tools; the next commit, 01fb61e, came at 6:36:46 pm ET"),
    ("2026-11-08-final-runs", "S1 hints off and T1 bullets, models (final list)", "Duke", "duke-folder", "code38",
     "code38/env/dist/server.mjs", "COMMIT '6239dca' (or 'a7f85e0', the job script's header: the two have the same "
     "python/, env/ and battle-city/); server " + S259 + ", SHA-256 4596c5aca704455d...",
     "cluster/final.sbatch: CODE=$D/code38; README line 25: 'code 6239dca as code38, server sha256 4596c5aca704455d'"),
    ("2026-11-08-final-runs", "final list practice (stand-ins)", "Duke", "duke-folder", "code38",
     "code38/env/dist/server.mjs", "as the row above", "cluster/final.sbatch (its dry and practice modes write to $W=final/)"),
    ("2026-11-09-full-package", "S3 duels, free-for-all, one against two, Opus bullets (models)", "Duke", "duke-folder",
     "code42", "code42/env/dist/server.mjs", "COMMIT '2e93407'; server " + S259 + ", SHA-256 4596c5aca704455d...",
     "cluster/full.sbatch: CODE=$D/code42; cluster/logs/bcb-full-*.log: 'code 2e93407, server 4596c5aca704455d'"),
    ("2026-11-12-bullets-why", "T1 bullet-aware scripts", "Duke", "duke-folder", "moments-2026-11-11",
     "moments-2026-11-11/env/dist/server.mjs", "server " + S259, "tools/aware.sbatch: cd moments-2026-11-11; "
     "BATTLE_CITY_SERVER=$W/env/dist/server.mjs"),
    ("2026-11-12-bullets-why", "T1 scripts on all 35 maps (scripts35 job)", "Duke", "duke-folder", "moments-2026-11-11",
     "moments-2026-11-11/env/dist/server.mjs", "server " + S259,
     "tools/scripts35.sbatch line 8: cd ${BCB_WORK}/moments-2026-11-11; line 9: "
     "BATTLE_CITY_SERVER=.../moments-2026-11-11/env/dist/server.mjs; line 13: play_ammo.py with "
     ".../moments-2026-11-11/python on maps 1-35, writing .../moments-2026-11-11/scripts35_runs (all 210 games; its "
     "rows outputs/scripts35_*.jsonl name the 35 maps; the 69 core-map logs joined the list by plan Amendment 4); "
     "outputs/scripts35_run.log: 12 Nov 7:01-7:02 pm ET"),
    ("2026-11-14-stronger-script", "S1 stronger scripts (hunt ladder)", "Duke", "duke-folder", "model-vs-script-2026-11-14",
     "model-vs-script-2026-11-14/env/dist/server.mjs (env is a link to moments-2026-11-11/env)", "server " + S259,
     "outputs/cluster_logs/hunt.sbatch: cd model-vs-script-2026-11-14; its server"),
    ("2026-11-14-group-additions", "S4 careful-script team", "Duke", "duke-folder", "model-vs-script-2026-11-14",
     "as the row above", "server " + S259, "outputs/cluster_logs/group.sbatch: the same folder"),
    ("2026-11-14-team-fixes", "S4 heeding and split script teams", "Duke", "duke-folder", "model-vs-script-2026-11-14",
     "as the row above", "server " + S259, "outputs/cluster_logs/teamfix.sbatch: the same folder"),
    ("2026-11-15-team-control", "S4 guard and focus-fire script teams", "Duke", "duke-folder", "model-vs-script-2026-11-14",
     "as the row above", "server " + S259, "jobs/teamctl.sbatch: the same folder"),
    ("2026-11-15-team-control", "S4 focus-fire script team, 2-map check", "Duke", "duke-folder",
     "model-vs-script-2026-11-14", "model-vs-script-2026-11-14/env/dist/server.mjs (env is a link to moments-2026-11-11/env)",
     "server " + S259,
     "plan Amendment 4: no job script or log records the check's command. Written records: the Duke manifest has "
     "tools/team_control_pairs.py copied into model-vs-script-2026-11-14/results/2026-11-15-team-control/ at 15 Nov "
     "5:35:48 pm ET, the bytecode of results/2026-11-14-team-fixes/tools/team_pairs.py, which the tool imports, written "
     "there by Python 3.14 (Duke's) at 5:35:50, "
     "and the logs check_focus/team-script_none_turn_stage3_seed6.jsonl and _stage7_ with the check's rows "
     "results/2026-11-15-team-control/outputs/check_focus.jsonl (325 bytes, the size of the copy committed in f941eec: "
     "maps 3 and 7, team focus) at 5:35:52; the tool's usage line names MAPS '3,7'; "
     "research_notes/team_control_plan_2026-11-15.md line 91: the 2-map check passed, 5:35-5:36 pm ET; "
     "jobs/teamctl.sbatch (written on Duke at 5:36:41 pm ET): 'The free 2-map check passed first', cd "
     "model-vs-script-2026-11-14, BATTLE_CITY_SERVER=$PWD/env/dist/server.mjs, the tool's code argument $PWD/python. "
     "The check's own code argument and server variable are not written down: the folder's code is given on that basis"),
    ("2026-11-15-haiku-team-power", "S4 heeding scripts, variations 7-8", "Duke", "duke-folder", "model-vs-script-2026-11-14",
     "as the row above", "server " + S259, "jobs/heed78.sbatch: the same folder"),
    ("2026-11-14-talk-test", "S5 talk test, Haiku pairs", "Duke", "duke-folder", "talk-2026-11-14",
     "talk-2026-11-14/env/dist/server.mjs", "server " + S259, "jobs/b1.sbatch, b2.sbatch: cd talk-2026-11-14/python"),
    ("2026-11-14-talk-test", "talk practice (stand-ins)", "Duke", "duke-folder", "talk-2026-11-14", "as the row above",
     "server " + S259, "jobs/dry.sbatch"),
    ("2026-11-15-haiku-team-power", "S4 Haiku pairs, variations 7-8", "Duke and laptop", "duke-folder", "talk-2026-11-14",
     "as the row above", "server " + S259, "jobs/haiku.sbatch: cd talk-2026-11-14/python; README lines 17-19: batch B "
     "on the laptop with the same harness code and game server"),
    ("2026-11-17-talk-replication", "S5 talk replication, Haiku pairs", "Duke", "duke-folder", "talk-2026-11-14",
     "as the row above", "server " + S259, "jobs/b1.sbatch: cd talk-2026-11-14/python; README line 13: its 32 game-code "
     "files equal the laptop's"),
    ("2026-11-17-talk-replication", "talk replication dry run (stand-ins)", "Duke", "duke-folder", "talk-2026-11-14",
     "as the row above", "server " + S259, "jobs/dry.sbatch"),
    ("2026-11-15-positive-control", "S4 search teams, weaker search", "Duke", "duke-folder", "positive-control-2026-11-15",
     "positive-control-2026-11-15/env/dist/server.mjs", "server " + S259, "jobs/pc.sbatch: W=positive-control-2026-11-15"),
    ("2026-11-15-positive-control", "S4 search teams, 2-map check", "Duke", "duke-folder", "positive-control-2026-11-15",
     "as the row above", "server " + S259, "jobs/pc.sbatch"),
    ("2026-11-16-strong-control", "S4 search teams, stronger search", "Duke", "duke-folder", "positive-control-2026-11-15",
     "as the row above", "server " + S259, "jobs/pc2.sbatch: W=positive-control-2026-11-15; README line 87"),
    ("2026-11-16-strong-control", "S4 search calibration (variation 1)", "Duke", "duke-folder", "positive-control-2026-11-15",
     "as the row above", "server " + S259, "jobs/pc2.sbatch; README line 87"),
    ("2026-11-17-holdfire-control", "S4 hold-fire search teams", "AWS c7a.16xlarge (17 Nov)", "git", C["f2e7f75"],
     "built from the commit", "", "README 'Where it ran': c7a.16xlarge launched 8:55 PM ET 17 Nov, 'the code copied from "
     "the commit'; f2e7f75 is the newest commit before the launch, and python/, env/ and battle-city/ are the same at "
     "every commit from 95d4f00 (17 Nov 3:09 pm ET) to f211286 (18 Nov 2:16 am ET); jobs/hf.sbatch was not run"),
    ("2026-11-17-holdfire-control", "S4 hold-fire sample games", "AWS c7a.16xlarge (17 Nov)", "git", C["f2e7f75"],
     "built from the commit", "", "as the row above"),
    ("2026-11-17-holdfire-control", "S4 hold-fire first run (set aside)", "AWS c7a.16xlarge (17 Nov)", "git", C["f2e7f75"],
     "built from the commit", "", "as the row above"),
    ("2026-11-17-joint-control", "S4 one Haiku for both tanks", "Duke (batch A), laptop (B, C)", "duke-folder",
     "joint-2026-11-17", "joint-2026-11-17/env/dist/server.mjs", "server " + S259, "jobs/a.sbatch: cd "
     "joint-2026-11-17/python; README lines 33-36: the laptop copy equal to the cluster's in every game and harness file"),
    ("2026-11-17-joint-control", "one-Haiku practice (stand-ins)", "Duke", "duke-folder", "joint-2026-11-17",
     "as the row above", "server " + S259, "jobs/dry.sbatch"),
    ("2026-11-17-luna-teams-talk", "S4 Luna pairs", "Duke (samples), laptop (batches)", "duke-folder", "luna-2026-11-17",
     "luna-2026-11-17/env/dist/server.mjs", "server " + S259, "jobs/t6.sbatch: cd luna-2026-11-17/python; README line 42: "
     "the laptop copy equal to the cluster's Luna copy file for file"),
    ("2026-11-17-luna-teams-talk", "S5 Luna talk", "Duke (sample), laptop", "duke-folder", "luna-2026-11-17",
     "as the row above", "server " + S259, "jobs/k6.sbatch; README line 42"),
    ("2026-11-17-luna-teams-talk", "Luna games lost to the key (partial)", "Duke", "duke-folder", "luna-2026-11-17",
     "as the row above", "server " + S259, "README lines 16, 38-41 and 114: the first sample, lost to the key, and the first cluster batch, cancelled"),
    ("2026-11-17-luna-teams-talk", "Luna practice (stand-ins)", "Duke", "duke-folder", "luna-2026-11-17", "as the row above",
     "server " + S259, "jobs/dry.sbatch"),
    ("2026-11-18-coordination-control", "P-variant coordination reward, search teams", "AWS c7a.16xlarge (18 Nov)", "git",
     C["43f12a4"], "built from the commit", "", "README lines 97-99: the counted run, launched 4:21 PM ET, 'code from the "
     "commit (checksums equal)'; 43f12a4 is the newest commit before that launch; python/, battle-city/ and env/ "
     "except env/test/ are the same at every commit from 802582b (18 Nov 3:17 am ET) to 0037a99 (5:13 pm ET)"),
    ("2026-11-18-coordination-control", "P-variant coordination reward, script teams", "AWS c7a.16xlarge (18 Nov)", "git",
     C["43f12a4"], "built from the commit", "", "as the row above"),
    ("2026-11-18-coordination-control", "P-variant screen games", "AWS c7a.16xlarge (18 Nov)", "git", C["43f12a4"],
     "built from the commit", "", "README lines 56-58: the screen, launched 2:44 PM ET, code copied from the commit; the "
     "same python/, battle-city/ and env/src/ as 43f12a4 (see the row above)"),
    ("2026-11-18-coordination-control", "P-variant screen test batches", "AWS c7a.16xlarge (18 Nov)", "git", C["43f12a4"],
     "built from the commit", "", "as the row above"),
]
REASKS = [
    ("2026-11-16-talk-probes", "tools/probe.py build", C["1008287"]),
    ("2026-11-16-listening-probes", "tools/probe2.py build", C["c340a67"]),
    ("2026-11-17-content-probes", "tools/probe4.py build", C["3a901e0"]),
    ("2026-11-17-authorship-probes", "tools/probe3.py build", C["bca3f27"]),
    ("2026-11-17-luna-teams-talk", "tools/luna_probe.py (its build step)", C["f56a052"]),
]

rows = []
fams = {}
for r in csv.DictReader(open(game_list), delimiter="\t"):
    fams.setdefault((r["folder"], r["family"]), []).append(r)
known = {(f, fam) for f, fam, *_ in FAMILIES}
for f, fam, first, kind, code, server, expect, ev in FAMILIES:
    if (f, fam) not in fams:
        raise SystemExit(f"not in the list: {f} / {fam}")
    t = trees(code) if kind != "duke-folder" else ["", "", ""]
    rows.append(["played", f, fam, "all", len(fams[(f, fam)]), first, kind, code, server, *t, expect, ev])

# The 1 Nov first single games: the master commit at each game's start (the UTC time in its file name), and code24 beside it.
F1 = ("2026-11-09-appendix-topics", "first single games before the freeze (1 Nov, models)")
for r in sorted(fams[F1], key=lambda r: r["member"]):
    c = before(start_of(r["member"]))
    rows.append(["played", *F1, r["member"], 1, "laptop", "git", c, "built from the commit", *trees(c), "",
                 "laptop launcher games of 1 Nov (results/2026-11-09-appendix-topics); the newest first-parent master "
                 "commit before the game's start"])
    rows.append(["also", *F1, r["member"], 1, "laptop", "git", C["code24"], "built from the commit", *trees(C["code24"]), "",
                 "code24 replayed the other 1 Nov games in the 5 Nov pass (results/2026-11-05-replay-full); run beside the "
                 "row above and reported, never counted in its place"])
# The 4 laptop-only logs of 10 Nov (replayed on the laptop only): the master commit at each start.
for fam in ("launcher starts with no turn (10 Nov; credit error)", "another person's games (10 Nov)"):
    for r in sorted(fams[("(runs/ only)", fam)], key=lambda r: r["member"]):
        c = before(start_of(r["member"]))
        rows.append(["played", "(runs/ only)", fam, r["member"] + " sha256=" + r["sha256_or_bytes"], 1, "laptop", "git", c,
                     "built from the commit", *trees(c), "", "the newest first-parent master commit before the start"])
left = set(fams) - known - {F1, ("(runs/ only)", "launcher starts with no turn (10 Nov; credit error)"),
                            ("(runs/ only)", "another person's games (10 Nov)")}
if left:
    raise SystemExit(f"families with no code: {sorted(left)}")
rows.append(["current", "(every family)", "(every game in the list)", "all", sum(len(v) for v in fams.values()), "",
             "git", C["current"], "built from the commit", *trees(C["current"]), "",
             "plan section 5.3; the commit is fixed here, before pass 1"])
for f, step, c in REASKS:
    rows.append(["reask", f, step, "every saved prompt", "", "laptop", "git", c, "", *trees(c), "",
                 "the commit that added the tool's saved prompts file (the tool and the file were committed together; "
                 "for Luna the tool came at 7e19b78 and the prompts at f56a052, after the re-asks of 17 Nov 4:25-5:18 pm ET)"])

with open(out, "w") as fo:
    fo.write("role\tresults_folder\tfamily\tgames\tlogs\tfirst_machine\tcode_kind\tcode\tserver\tpython_tree\tenv_tree\t"
             "battle_city_tree\tmust_find_before_pass_1\tevidence\n")
    for r in rows:
        fo.write("\t".join(map(str, r)) + "\n")
print("rows:", len(rows), "families:", len(fams))
print("commits used:", sorted({r[7] for r in rows if r[6] != "duke-folder"}))
