#!/bin/bash
# Build inputs.tar for one A3b machine (plan: results/2026-12-08-team-gap-repeat/plan.md, sections 6, 8 and 10), on the
# laptop, from COMMITTED files only (git archive and git show; the working copy and runs/ are never read, except in the
# dry mode below). Adapted from the AWS package's build_inputs.sh (the 8 Dec test) and A2's build_inputs_a2.sh. Light: one
# git archive, two esbuild runs of about a second, small checks. Run it at low priority: nice -n 10.
#
#   build_inputs_a3b.sh REPO COMMIT BATCH OUT_DIR
#     COMMIT  the commit that holds this plan, jobs/job_a3b.sh, the A3b tools and the analysis tool (section 6). Every
#             batch of A3b uses the same commit, so every machine runs the same code.
#     BATCH   batch1 (variation 17), batch2 (18 and 19), batch2a (18) or batch2b (19): the settings file
#             jobs/a3b_<BATCH>.env at COMMIT becomes the job's a3b.env, checked value by value here
#
# OUT_DIR/stage/ is the machine's inputs folder ($W/in) exactly:
#   code.tar.gz   git archive of COMMIT, prefix code/: battle-city env python configs; the tool folders
#                 results/2026-11-06-search-players/tools, 2026-11-15-positive-control/tools, 2026-11-14-team-fixes/tools,
#                 2026-11-15-haiku-team-power/tools and 2026-11-04-baselines/tools; this folder's plan.md, jobs/ and
#                 tools/; and the five saved November records the identity gate compares with
#   job/          job_a3b.sh (from the archive), a3b.env, COMMIT.txt, expected.env (EXP_COMMIT and the SHA-256 of the
#                 engine bundle and the search bundle, built here from the archive with the repo's esbuild 0.25.12, in
#                 the machine's folder layout), code_diff_vs_b992566.txt, and inputs_manifest.sha256 (the SHA-256 of
#                 every other file in stage/; the job checks it before any game)
# and OUT_DIR/inputs.tar, OUT_DIR/inputs.sha256 (for the user data), OUT_DIR/inputs-files.sha256 (the manifest, kept with
# the outputs) and OUT_DIR/a3b.env (to be saved as the batch's record).
#
# Checks before anything is written into stage/job (any failure stops the build):
#   - the game code and the five records at COMMIT differ from b992566 (the commit of the 10-minute test and the first dry
#     run) by exactly the known difference: the VIEW_CELLS line in python/battle_city_bench/llm/prompt.py (partial view
#     only; no team game reads it). Any other difference is listed and the build stops (section 6);
#   - both bundles equal b992566's builds (e5e82c08..., b433c413...), which follows from the line above; if not, stop;
#   - a3b.env: arms HEED SEP3 JNT3 SEP5 JNT5 (Amendment 1), maps 1-35, variations only 17, 18 or 19, 16 games at once, the
#     gate's 35 heeding games and 8 search games (43);
#   - no link-like string in the job folder.
#
# Dry mode, for the laptop dry run only: A3B_DRY_ENV=<settings file> replaces the batch's settings (only practice
# variation 1 is accepted), and COMMIT may be WORKTREE: the game code from HEAD and this folder's plan.md, jobs/ and
# tools/ from the working copy. COMMIT.txt and EXP_COMMIT then say "dry-worktree-<HEAD>", which the job refuses outside
# its dry mode (it requires a 40-hex commit), so a dry build can never run as a real one.
set -euo pipefail
REPO=${1:-}; BATCH=${3:-}; OUT=${4:-}; DRY_ENV=${A3B_DRY_ENV:-}
A3B=results/2026-12-08-team-gap-repeat
B0=b992566ac56dff8ac8d3f732d656eb6afb7b6544
B0_SERVER=e5e82c08c3c496bf710ba08a0cd1c4447cb2a906cf03be76d295268dff606d45
B0_SEARCH=b433c413c8a6f549f38f0a957ce465b8e38c8329be69407bde58cb77fe36d679
KNOWN_DIFF=0fd8369d3103822d433bf6f6b54a18e931f16f8189ac3675b074a8829a9f03d2   # git diff b992566..537f295 of the paths below
GAME=(battle-city env python configs
  results/2026-11-06-search-players/tools results/2026-11-15-positive-control/tools results/2026-11-14-team-fixes/tools
  results/2026-11-15-haiku-team-power/tools results/2026-11-04-baselines/tools)
RECORDS=(results/2026-11-14-team-fixes/outputs/team_runs_new.tar.xz
  results/2026-11-15-positive-control/outputs/plans.jsonl results/2026-11-15-positive-control/outputs/runs.tar.xz
  results/2026-11-16-strong-control/outputs/plans.jsonl results/2026-11-16-strong-control/outputs/runs.tar.xz)
OWN=("$A3B/plan.md" "$A3B/jobs" "$A3B/tools")
ESB=$REPO/env/node_modules/.bin/esbuild
g() { git -C "$REPO" "$@"; }
# The settings check, value by value: check_env FILE [dry]
check_env() {
  python3 -I - "$1" "${2:-}" <<'PYEOF'
import re, sys
env, dry = sys.argv[1], sys.argv[2] == "dry"
v = {}
for line in open(env, encoding="utf-8"):
    line = line.strip()
    if not line or line.startswith("#"):
        continue
    m = re.fullmatch(r'([A-Z_]+)=("?)([^"]*)\2', line)
    if not m:
        raise SystemExit(f"a3b.env: a line this check cannot read: {line!r}")
    v[m.group(1)] = m.group(3)
def nums(t):
    out = []
    for p in t.split(","):
        a, _, b = p.partition("-"); out += list(range(int(a), int(b) + 1)) if b else [int(a)]
    return out
bad = []
if set(v) != {"ARMS", "MAPS", "VARIATIONS", "WORKERS", "GATE_HEED_MAPS", "GATE_SEARCH"}:
    bad.append(f"settings {sorted(v)}")
variations = v.get("VARIATIONS", "").split()
if dry:
    if variations != ["1"]:
        bad.append("the dry run plays only practice variation 1")
    if any(a not in ("HEED", "SEP3", "JNT3", "SEP5", "JNT5") for a in v.get("ARMS", "").split()):
        bad.append("an unknown arm")
else:
    if v.get("ARMS") != "HEED SEP3 JNT3 SEP5 JNT5":
        bad.append("ARMS must be HEED SEP3 JNT3 SEP5 JNT5 (Amendment 1: JNT3 runs)")
    if v.get("MAPS") != "1-35":
        bad.append("MAPS must be 1-35")
    if not variations or any(x not in ("17", "18", "19") for x in variations) or len(set(variations)) != len(variations):
        bad.append(f"VARIATIONS must be some of 17, 18 and 19, each once: {variations}")
    if v.get("WORKERS") != "16":
        bad.append("WORKERS must be 16")
    if v.get("GATE_HEED_MAPS") != "1-35":
        bad.append("GATE_HEED_MAPS must be 1-35")
    if v.get("GATE_SEARCH", "").split() != ["SEP3:3,7", "JNT3:3,7", "SEP5:3,7", "JNT5:3,7"]:
        bad.append("GATE_SEARCH must be SEP3:3,7 JNT3:3,7 SEP5:3,7 JNT5:3,7")
    gate = len(nums(v.get("GATE_HEED_MAPS", "0"))) + sum(len(nums(s.split(":")[1])) for s in v.get("GATE_SEARCH", "").split())
    if gate != 43:
        bad.append(f"the gate has {gate} games, not 43")
if bad:
    raise SystemExit("a3b.env refused: " + "; ".join(bad))
print(f"a3b.env: arms [{v['ARMS']}], maps {v['MAPS']}, variations {v['VARIATIONS']}, {v['WORKERS']} at once; gate: heeding maps "
      f"{v['GATE_HEED_MAPS']}, search {v['GATE_SEARCH']}{' (dry run)' if dry else ''}")
PYEOF
}
# A3B_CHECK_ENV_ONLY=<file> [A3B_CHECK_ENV_DRY=1]: run only the settings check on that file (for its tests)
if [ -n "${A3B_CHECK_ENV_ONLY:-}" ]; then check_env "$A3B_CHECK_ENV_ONLY" "${A3B_CHECK_ENV_DRY:+dry}"; exit $?; fi
S=$OUT/stage; X=$OUT/check

if [ "$2" = WORKTREE ]; then
  [ -n "$DRY_ENV" ] || { echo "WORKTREE only in the dry mode (A3B_DRY_ENV)"; exit 1; }
  SRC=$(g rev-parse --verify "HEAD^{commit}"); COMMIT="dry-worktree-$SRC"
else
  SRC=$(g rev-parse --verify "$2^{commit}"); COMMIT=$SRC
fi
case $BATCH in batch1|batch2|batch2a|batch2b) ;; *) echo "BATCH must be batch1, batch2, batch2a or batch2b"; exit 1;; esac
rm -rf "$S" "$X" && mkdir -p "$S/job" "$X"

# 1. The game code against b992566: only the known difference
g -c core.quotepath=off diff --no-color --no-ext-diff --no-renames "$B0" "$SRC" -- "${GAME[@]}" "${RECORDS[@]}" > "$X/diff.txt"
{ echo "git diff --stat $B0 $SRC (game code and the five saved records):"; g diff --stat "$B0" "$SRC" -- "${GAME[@]}" "${RECORDS[@]}"
  echo; cat "$X/diff.txt"; } > "$S/job/code_diff_vs_b992566.txt"
if [ "$(sha256sum "$X/diff.txt" | cut -d' ' -f1)" != "$KNOWN_DIFF" ]; then
  echo "the game code or a saved record differs from b992566 by more than the known VIEW_CELLS line:"
  g diff --stat "$B0" "$SRC" -- "${GAME[@]}" "${RECORDS[@]}"
  exit 1
fi
echo "game code: the same as b992566 but for the known VIEW_CELLS line (partial view only)"

# 2. code.tar.gz
if [ "$2" = WORKTREE ]; then
  mkdir -p "$X/tree"
  g archive --format=tar --prefix=code/ "$SRC" -- "${GAME[@]}" "${RECORDS[@]}" | tar -x -C "$X/tree"
  mkdir -p "$X/tree/code/$A3B/jobs" "$X/tree/code/$A3B/tools"
  cp -p "$REPO/$A3B/plan.md" "$X/tree/code/$A3B/"
  cp -p "$REPO/$A3B"/jobs/*.sh "$REPO/$A3B"/jobs/*.env "$X/tree/code/$A3B/jobs/"
  cp -p "$REPO/$A3B"/tools/*.py "$X/tree/code/$A3B/tools/"
  COPYFILE_DISABLE=1 tar --no-mac-metadata --no-xattrs --uid 0 --gid 0 --uname root --gname root -cf - -C "$X/tree" code \
    | gzip -n -9 > "$S/code.tar.gz"
else
  g cat-file -e "$SRC:$A3B/tools/team_gap_report.py" || { echo "the commit lacks the analysis tool"; exit 1; }
  g archive --format=tar --prefix=code/ "$SRC" -- "${GAME[@]}" "${RECORDS[@]}" "${OWN[@]}" | gzip -n -9 > "$S/code.tar.gz"
fi

# 3. The job folder: the job script from the archive itself, its settings and the commit
mkdir -p "$X/check"
tar -xzf "$S/code.tar.gz" -C "$X/check"
C=$X/check/code
for f in "${RECORDS[@]}" results/2026-11-15-haiku-team-power/tools/heed_pairs.py \
         results/2026-11-04-baselines/tools/play_baselines.py results/2026-11-14-team-fixes/tools/team_pairs.py \
         "$A3B/jobs/job_a3b.sh" "$A3B/tools/heed_games.py" "$A3B/tools/a3b_gate.py" "$A3B/tools/a3b_check.py" \
         "$A3B/tools/power_check.py" "$A3B/tools/team_gap_report.py"; do
  [ -f "$C/$f" ] || { echo "missing from the archive: $f"; exit 1; }
done
cp "$C/$A3B/jobs/job_a3b.sh" "$S/job/job_a3b.sh"
if [ -n "$DRY_ENV" ]; then cp "$DRY_ENV" "$S/job/a3b.env"; else cp "$C/$A3B/jobs/a3b_$BATCH.env" "$S/job/a3b.env"; fi
echo "$COMMIT" > "$S/job/COMMIT.txt"

# 4. The settings, value by value
check_env "$S/job/a3b.env" "${DRY_ENV:+dry}"

# 5. The expected bundles, built here from the archive with the repo's esbuild, from the same working folders as on the
#    machine, so the paths esbuild writes into comments are the same (the method of the package's build_inputs.sh)
[ "$("$ESB" --version)" = 0.25.12 ] || { echo "esbuild is not 0.25.12"; exit 1; }
grep -q '"build": "esbuild src/server.ts --bundle --platform=node --format=esm --target=node18 --outfile=dist/server.mjs"' \
  "$C/env/package.json" || { echo "env/package.json build script changed: update this file"; exit 1; }
( cd "$C/env" && "$ESB" src/server.ts --bundle --platform=node --format=esm --target=node18 --outfile=dist/server.mjs \
    --log-level=warning )
( cd "$C" && node results/2026-11-06-search-players/tools/build.mjs "$REPO/env" \
    results/2026-11-15-positive-control/tools/team_search.ts "$X/team_search.mjs" )
SERVER_SHA=$(sha256sum "$C/env/dist/server.mjs" | cut -d' ' -f1)
SEARCH_SHA=$(sha256sum "$X/team_search.mjs" | cut -d' ' -f1)
[ "$SERVER_SHA" = "$B0_SERVER" ] || { echo "the engine bundle $SERVER_SHA is not b992566's $B0_SERVER"; exit 1; }
[ "$SEARCH_SHA" = "$B0_SEARCH" ] || { echo "the search bundle $SEARCH_SHA is not b992566's $B0_SEARCH"; exit 1; }
printf 'EXP_COMMIT=%s\nEXP_SERVER_SHA=%s\nEXP_SEARCH_SHA=%s\n' "$COMMIT" "$SERVER_SHA" "$SEARCH_SHA" > "$S/job/expected.env"

# 6. No link in the job folder; then the manifest, inputs.tar and its SHA-256
if grep -rlE 'X-Am[z]-|amazonaws\.co[m]/|[?&]Signatur[e]=' "$S/job"; then echo "a link-like string is in the job"; exit 1; fi
chmod -R u=rwX,go=rX "$S"
(cd "$S" && find . -type f ! -name inputs_manifest.sha256 | LC_ALL=C sort | xargs sha256sum) > "$OUT/inputs-files.sha256"
cp "$OUT/inputs-files.sha256" "$S/job/inputs_manifest.sha256"
cp "$S/job/a3b.env" "$OUT/a3b.env"
COPYFILE_DISABLE=1 tar --no-mac-metadata --no-xattrs --uid 0 --gid 0 --uname root --gname root -cf "$OUT/inputs.tar" -C "$S" .
sha256sum "$OUT/inputs.tar" | cut -d' ' -f1 > "$OUT/inputs.sha256"
rm -rf "$X"
echo "commit $COMMIT, batch $BATCH${DRY_ENV:+ (dry settings $DRY_ENV)}"
echo "code.tar.gz $(wc -c < "$S/code.tar.gz" | tr -d ' ') bytes; inputs.tar $(wc -c < "$OUT/inputs.tar" | tr -d ' ') bytes; $(wc -l < "$OUT/inputs-files.sha256" | tr -d ' ') files in the manifest"
echo "engine bundle $SERVER_SHA (b992566's: same)"
echo "search bundle $SEARCH_SHA (b992566's: same)"
echo "inputs.tar sha256 $(cat "$OUT/inputs.sha256")"
