#!/bin/bash
# A3b on one AWS machine (plan: results/2026-12-08-team-gap-repeat/plan.md, sections 6-8). Free: no model is called, and
# no key or token is here. Run by the AWS package's user-data bootstrap, which sets:
#   BCB_CODE     the code: a git archive of the pinned commit (battle-city, env, python, configs, the tool folders below,
#                and the five saved November records the identity gate compares with)
#   BCB_JOB      the job folder: this script, expected.env (the commit and the two bundle hashes), COMMIT.txt, a3b.env and
#                inputs_manifest.sha256 (the SHA-256 of every input file; built by jobs/build_inputs_a3b.sh)
#   BCB_OUT      the output folder (packed and uploaded at the end)
#   PY           the Python to use; node and npm are on PATH
#   BCB_CONSOLE  the serial console (short BCB-JOB lines; read with GetConsoleOutput)
#   BATTLE_CITY_SERVER  the engine bundle built in step 2
#
# a3b.env (or BCB_A3B_ENV) sets ARMS (HEED SEP3 SEP5 JNT5, and JNT3 only on the user's yes), MAPS (1-35), VARIATIONS
# (17, or "18 19"), WORKERS (games at once), GATE_HEED_MAPS (1-35) and GATE_SEARCH (SEP3:3,7 JNT3:3,7 SEP5:3,7 JNT5:3,7).
#
# Steps, each timed (timings.tsv) and checked. Any failure in steps 2-5 stops the job before any counted game.
#   1. machine facts
#   2. engine build; its bundle must equal the laptop's build of the same commit
#   3. the search tool's bundle, built as for the 15-16 Nov runs; it must equal the laptop's build
#   4. settings check: COMMIT.txt names the commit of expected.env (and, except in the dry run, is a commit, so a dry
#      build can never run as a real one); every input file has its manifest SHA-256; known arms; counted variations
#      only 17, 18 or 19 (dry run: only practice variation 1); no counted output yet
#   5. identity gate: November's games played again must equal the saved records (heeding logs line for line; search
#      plans in every field but the wall time; the search games' harness logs line for line); the identity games also
#      pass the completeness and replay check and the analysis tool in its practice mode (plan sections 6 and 9); and a
#      copy of one log and one plan broken on purpose must be reported as different
#   6. the counted games: every search game (longest first), then the heeding games; a progress line every 2 minutes
#   7. the search games through the normal harness (team_plans_to_logs.py): as the search predicted, 0 replay problems
#   8. completeness: every arm has every map and variation once, each game ended, every heeding log replays exactly
#   9. summary.json and VERDICT
# BCB_DRY=1 is for the laptop dry run only: npm ci is replaced by a link to an existing node_modules
# (BCB_DRY_NODE_MODULES), and the counted search games use 1 future.
set -uo pipefail
C=${BCB_CODE:?}; J=${BCB_JOB:?}; O=${BCB_OUT:?}; PY=${PY:-python3}; DRY=${BCB_DRY:-0}
CONSOLE=${BCB_CONSOLE:-}
. "$J/expected.env"                        # EXP_COMMIT, EXP_SERVER_SHA, EXP_SEARCH_SHA
A3B_ENV=${BCB_A3B_ENV:-$J/a3b.env}
. "$A3B_ENV"                               # ARMS, MAPS, VARIATIONS, WORKERS, GATE_HEED_MAPS, GATE_SEARCH
A3B=$C/results/2026-12-08-team-gap-repeat/tools
T=results/2026-11-15-positive-control/tools
SEARCH_BUNDLE=$C/$T/team_search.mjs
PC=$C/results/2026-11-15-positive-control/outputs
SC=$C/results/2026-11-16-strong-control/outputs
HEED_REF=$C/results/2026-11-14-team-fixes/outputs/team_runs_new.tar.xz
mkdir -p "$O/logs" "$O/gate"
TSV=$O/timings.tsv
printf 'step\tseconds\texit\tnote\n' > "$TSV"
: > "$O/failed_steps.txt"

now() { local t; t=$(date +%s.%N); case $t in *N) python3 -c 'import time; print("%.3f" % time.time())';; *) echo "$t";; esac; }
since() { awk -v a="$1" -v b="$(now)" 'BEGIN { printf "%.1f", b - a }'; }
sha() { sha256sum "$1" 2>/dev/null | cut -d' ' -f1; }
note() {
  local m="BCB-JOB $(date -u +%H:%M:%S) $*"
  echo "$m"
  if [ -n "$CONSOLE" ]; then echo "$m" >> "$CONSOLE" 2>/dev/null || true; fi
}
record() {  # STEP SECONDS EXIT [NOTE]
  # EXIT must be the step's status saved right after its command (e=$?), never "$?" written in this call's arguments:
  # bash expands those after "$(since ...)", so "$?" there would be since's own status, always 0.
  printf '%s\t%s\t%s\t%s\n' "$1" "$2" "$3" "${4:-}" >> "$TSV"
  note "$1: exit $3, $2 s ${4:-}"
  if [ "$3" != 0 ]; then echo "$1" >> "$O/failed_steps.txt"; fi
}
failed() { [ -s "$O/failed_steps.txt" ]; }
finish() {
  "$PY" -I -c '
import csv, json, sys
from pathlib import Path
o = Path(sys.argv[1])
rows = lambda n: list(csv.DictReader(open(o / n, encoding="utf-8"), delimiter="\t")) if (o / n).exists() else []
failed = (o / "failed_steps.txt").read_text(encoding="utf-8").split()
s = {"machine": (o / "machine.txt").read_text(encoding="utf-8").splitlines(), "timings": rows("timings.tsv"),
     "failed_steps": failed}
(o / "summary.json").write_text(json.dumps(s, indent=1) + "\n", encoding="utf-8")' "$O" || echo summary >> "$O/failed_steps.txt"
  if failed; then echo "FAIL: $(tr '\n' ' ' < "$O/failed_steps.txt")" > "$O/VERDICT"; else echo PASS > "$O/VERDICT"; fi
  note "VERDICT $(cat "$O/VERDICT")"
  [ "$(cat "$O/VERDICT")" = PASS ]
  exit $?
}
list() { local p; for p in $(echo "$1" | tr ',' ' '); do case $p in *-*) seq "${p%-*}" "${p#*-}";; *) echo "$p";; esac; done; }
arm_cmd() {  # ARM -> "separate k=3" etc.
  case $1 in SEP3) echo "separate k=3";; JNT3) echo "joint k=3";; SEP5) echo "separate k=5";; JNT5) echo "joint k=5";;
    *) return 1;; esac
}
arm_ref() {  # ARM -> saved plans file and the folder prefix of its saved harness logs for variation 6
  case $1 in SEP3|JNT3) echo "$PC/plans.jsonl $PC/runs.tar.xz runs-v6";; SEP5|JNT5) echo "$SC/plans.jsonl $SC/runs.tar.xz runs-k5v6";;
    *) return 1;; esac
}

note "A3b job start: commit $EXP_COMMIT, dry=$DRY, arms [$ARMS], maps [$MAPS], variations [$VARIATIONS], workers $WORKERS"

# 1. Machine facts
{
  echo "date_utc $(date -u +%Y-%m-%dT%H:%M:%SZ)"
  echo "host $(hostname)"
  echo "cores $(getconf _NPROCESSORS_ONLN 2>/dev/null || nproc)"
  lscpu 2>/dev/null | grep -E '^(Model name|Thread\(s\) per core|Core\(s\) per socket|Socket\(s\)):' || sysctl -n machdep.cpu.brand_string 2>/dev/null
  free -m 2>/dev/null | sed -n 2p
  grep -E '^PRETTY_NAME' /etc/os-release 2>/dev/null; uname -sr
  echo "node $(node --version) npm $(npm --version)"
  echo "python $("$PY" --version 2>&1)"
  echo "commit $EXP_COMMIT (job/COMMIT.txt: $(cat "$J/COMMIT.txt" 2>/dev/null))"
  echo "settings: arms [$ARMS] maps [$MAPS] variations [$VARIATIONS] workers $WORKERS gate heed [$GATE_HEED_MAPS] gate search [$GATE_SEARCH]"
} > "$O/machine.txt" 2>&1
record machine_facts 0 0 "$(grep -E '^cores|Model name' "$O/machine.txt" | tr '\n' ' ')"
# The job's own settings go with the outputs (plan section 6: a copy of COMMIT.txt with each batch's outputs)
cp "$J/COMMIT.txt" "$J/expected.env" "$O/" 2>/dev/null; cp "$A3B_ENV" "$O/a3b.env" 2>/dev/null
cp "$J/inputs_manifest.sha256" "$O/" 2>/dev/null

# 2. Engine build, and its bundle against the laptop's build of the same commit
s=$(now)
(
  cd "$C/env" || exit 1
  if [ "$DRY" = 1 ] && [ -n "${BCB_DRY_NODE_MODULES:-}" ]; then
    [ -e node_modules ] || ln -s "$BCB_DRY_NODE_MODULES" node_modules
    echo "dry run: npm ci replaced by a link to $BCB_DRY_NODE_MODULES"
  else
    npm ci --no-audit --no-fund || exit 1
  fi
  npm run build || exit 1
) > "$O/logs/env_build.txt" 2>&1
e=$?
record env_build "$(since "$s")" "$e"
GOT=$(sha "$C/env/dist/server.mjs")
if [ "$GOT" = "$EXP_SERVER_SHA" ]; then record server_bundle_same_as_laptop 0 0 "$GOT"
else record server_bundle_same_as_laptop 0 1 "got ${GOT:-none}, want $EXP_SERVER_SHA"; fi

# 3. The search tool's bundle
s=$(now)
( cd "$C" && node results/2026-11-06-search-players/tools/build.mjs env "$T/team_search.ts" "$SEARCH_BUNDLE" ) \
  > "$O/logs/search_build.txt" 2>&1
e=$?
record search_build "$(since "$s")" "$e"
GOT=$(sha "$SEARCH_BUNDLE")
if [ "$GOT" = "$EXP_SEARCH_SHA" ]; then record search_bundle_same_as_laptop 0 0 "$GOT"
else record search_bundle_same_as_laptop 0 1 "got ${GOT:-none}, want $EXP_SEARCH_SHA"; fi

# 4. Settings check
e=0; why=""
[ "$(cat "$J/COMMIT.txt" 2>/dev/null)" = "$EXP_COMMIT" ] || { e=1; why="$why COMMIT.txt is not the commit of expected.env;"; }
if [ "$DRY" != 1 ] && ! grep -qxE '[0-9a-f]{40}' "$J/COMMIT.txt" 2>/dev/null; then e=1; why="$why COMMIT.txt is not a commit (a dry build?);"; fi
if [ -f "$J/inputs_manifest.sha256" ]; then
  ( cd "$J/.." && sha256sum -c --quiet "$J/inputs_manifest.sha256" ) > "$O/logs/inputs_manifest_check.txt" 2>&1 \
    || { e=1; why="$why an input file differs from its manifest SHA-256;"; }
else e=1; why="$why no inputs_manifest.sha256;"; fi
for a in $ARMS; do case $a in HEED|SEP3|JNT3|SEP5|JNT5) ;; *) e=1; why="$why unknown arm $a;";; esac; done
for v in $VARIATIONS; do
  if [ "$DRY" = 1 ]; then [ "$v" = 1 ] || { e=1; why="$why dry run plays only practice variation 1, not $v;"; }
  else case $v in 17|18|19) ;; *) e=1; why="$why variation $v is not 17, 18 or 19;";; esac; fi
done
[ -e "$O/counted" ] && { e=1; why="$why counted output already exists;"; }
for f in "$PC/plans.jsonl" "$PC/runs.tar.xz" "$SC/plans.jsonl" "$SC/runs.tar.xz" "$HEED_REF" \
         "$C/results/2026-11-15-haiku-team-power/tools/heed_pairs.py" "$C/results/2026-11-04-baselines/tools/play_baselines.py" \
         "$A3B/team_gap_report.py" "$A3B/power_check.py"; do
  [ -f "$f" ] || { e=1; why="$why missing ${f#$C/};"; }
done
record settings_check 0 "$e" "$why"
if failed; then note "stopping before the identity gate"; finish; fi

# 5. Identity gate
G=$O/gate
s=$(now)
"$PY" -I "$A3B/heed_games.py" "$C" "$G/runs_HEED" "$G/rows_HEED.jsonl" "$GATE_HEED_MAPS" 6 "$WORKERS" > "$O/logs/gate_heed_play.txt" 2>&1
e=$?
names=$(for m in $(list "$GATE_HEED_MAPS"); do echo "team-script_none_turn_stage${m}_seed6.jsonl"; done)
[ $e = 0 ] && { "$PY" -I "$A3B/a3b_gate.py" logs "$G/runs_HEED" "$HEED_REF" team_runs_heed/ $names > "$O/logs/gate_heed_compare.txt" 2>&1; e=$?; }
record gate_heed "$(since "$s")" "$e" "$(grep -c '^SAME' "$O/logs/gate_heed_compare.txt" 2>/dev/null) of $(echo $names | wc -w | tr -d ' ') logs the same"

s=$(now)
mkdir -p "$G/plans"
for spec in $GATE_SEARCH; do
  arm=${spec%%:*}
  for m in $(list "${spec#*:}"); do echo "$arm $m $(arm_cmd "$arm")"; done
done > "$G/search_jobs.txt"
# each line: ARM MAP KIND k=K; one node process each, WORKERS at once. In sh -c, $0 is the bundle, $1 the plans folder,
# and $2-$5 the line's ARM MAP KIND k=K.
xargs -P "$WORKERS" -L 1 sh -c 'node "$0" "$4" "$3" 6 "$1/$2-$3-6.jsonl" "$5"' "$SEARCH_BUNDLE" "$G/plans" < "$G/search_jobs.txt" \
  > "$O/logs/gate_search_play.txt" 2>&1
e=$?
record gate_search_play "$(since "$s")" "$e" "$(wc -l < "$G/search_jobs.txt" | tr -d ' ') games"
s=$(now); ge=0
for arm in $(cut -d' ' -f1 "$G/search_jobs.txt" | sort -u); do
  set -- $(arm_ref "$arm"); ref_plans=$1; ref_runs=$2; ref_prefix=$3
  cat "$G/plans/$arm"-*-6.jsonl > "$G/plans_$arm.jsonl" 2>/dev/null
  "$PY" -I "$A3B/a3b_gate.py" plans "$G/plans_$arm.jsonl" "$ref_plans" >> "$O/logs/gate_search_compare.txt" 2>&1 || ge=1
  "$PY" -I "$C/$T/team_plans_to_logs.py" "$C/python" "$G/runs_$arm" "$G/plans_$arm.jsonl" "$G/rows_$arm.jsonl" "$WORKERS" \
    >> "$O/logs/gate_search_harness.txt" 2>&1 || ge=1
  names=$(cd "$G/runs_$arm" 2>/dev/null && ls *.jsonl)
  [ -n "$names" ] || ge=1
  "$PY" -I "$A3B/a3b_gate.py" logs "$G/runs_$arm" "$ref_runs" "$ref_prefix" $names >> "$O/logs/gate_search_compare.txt" 2>&1 || ge=1
done
record gate_search_compare "$(since "$s")" "$ge" "$(grep -c '^SAME' "$O/logs/gate_search_compare.txt" 2>/dev/null) plans and logs the same, $(grep -vc '^SAME' "$O/logs/gate_search_compare.txt" 2>/dev/null) other lines"

# The identity games through the completeness and replay check and the analysis tool, in its practice mode (plan sections
# 6 and 9). The tool reads November's wins on these games here only to show that it runs; it decides nothing.
s=$(now); ce=0
"$PY" -I "$A3B/a3b_check.py" "$C/python" "$G" HEED "$GATE_HEED_MAPS" 6 "$WORKERS" > "$O/logs/gate_check.txt" 2>&1 || ce=1
for spec in $GATE_SEARCH; do
  "$PY" -I "$A3B/a3b_check.py" "$C/python" "$G" "${spec%%:*}" "${spec#*:}" 6 "$WORKERS" >> "$O/logs/gate_check.txt" 2>&1 || ce=1
done
record gate_complete_and_replayed "$(since "$s")" "$ce" "$(grep -c '^OK' "$O/logs/gate_check.txt" 2>/dev/null) of $(( 1 + $(echo $GATE_SEARCH | wc -w) )) arms OK"
s=$(now)
gate_arms="HEED$(for spec in $GATE_SEARCH; do printf ' %s' "${spec%%:*}"; done)"
gate_maps=$( { list "$GATE_HEED_MAPS"; for spec in $GATE_SEARCH; do list "${spec#*:}"; done; } | sort -n | uniq -c \
  | awk -v n="$(echo $gate_arms | wc -w | tr -d ' ')" '$1 == n { print $2 }' | paste -sd, -)
"$PY" -I "$A3B/team_gap_report.py" report --practice --arms "$gate_arms" --maps "${gate_maps:-0}" --variations 6 "$G" \
  --json "$G/team_gap_report_gate.json" > "$G/team_gap_report_gate.txt" 2>&1
e=$?
record gate_analysis_tool "$(since "$s")" "$e" "maps ${gate_maps:-none}: $(tail -1 "$G/team_gap_report_gate.txt" | cut -c1-200)"

# The comparison broken on purpose: a changed fire press and a changed answer must both show as different
s=$(now); be=0
one_log=$(cd "$G/runs_HEED" 2>/dev/null && ls *.jsonl | head -1)
one_plan=$(ls "$G/plans"/*.jsonl 2>/dev/null | head -1)
if [ -n "$one_log" ] && [ -n "$one_plan" ]; then
  mkdir -p "$G/broken_log" "$G/broken_plan"
  "$PY" -I "$A3B/a3b_gate.py" break-log "$G/runs_HEED/$one_log" "$G/broken_log/$one_log" || be=1
  "$PY" -I "$A3B/a3b_gate.py" logs "$G/broken_log" "$HEED_REF" team_runs_heed/ "$one_log" > "$O/logs/gate_broken.txt" 2>&1 && be=1
  arm=$(basename "$one_plan" | cut -d- -f1); set -- $(arm_ref "$arm")
  "$PY" -I "$A3B/a3b_gate.py" break-plan "$one_plan" "$G/broken_plan/p.jsonl" || be=1
  "$PY" -I "$A3B/a3b_gate.py" plans "$G/broken_plan/p.jsonl" "$1" >> "$O/logs/gate_broken.txt" 2>&1 && be=1
else be=1; fi
record gate_broken_on_purpose_caught "$(since "$s")" "$be" "$(grep -c '^DIFFERENT' "$O/logs/gate_broken.txt" 2>/dev/null) of 2 reported different"
if failed; then note "identity gate failed: no counted game is played"; finish; fi
note "identity gate passed"

# 6. The counted games
CO=$O/counted
mkdir -p "$CO/plans"
for a in $ARMS; do echo "$a"; done > "$CO/arms.txt"
"$PY" -I -c '
import json, sys
# Longest first: the arms in this order, and within an arm the maps by the mean search time of the same arm and map in
# November (wall_s of the saved plans), so the slowest games do not start last.
code, maps, variations, arms = sys.argv[1], sys.argv[2], sys.argv[3].split(), sys.argv[4].split()
def nums(t):
    out = []
    for p in t.split(","):
        a, _, b = p.partition("-"); out += list(range(int(a), int(b) + 1)) if b else [int(a)]
    return out
ref = {"SEP3": ("pc", "separate"), "JNT3": ("pc", "joint"), "SEP5": ("sc", "separate"), "JNT5": ("sc", "joint")}
files = {"pc": "results/2026-11-15-positive-control/outputs/plans.jsonl", "sc": "results/2026-11-16-strong-control/outputs/plans.jsonl"}
wall = {}
for src, path in files.items():
    for l in open(f"{code}/{path}", encoding="utf-8"):
        p = json.loads(l); wall.setdefault((src, p["arm"], p["stage"]), []).append(p["wall_s"])
jobs = []
for arm in arms:
    if arm == "HEED": continue
    for m in nums(maps):
        w = wall.get((ref[arm][0], ref[arm][1], m), [0])
        for v in variations:
            jobs.append((-sum(w) / len(w), arm, m, int(v)))
for _, arm, m, v in sorted(jobs):
    print(arm, m, v)' "$C" "$MAPS" "$VARIATIONS" "$ARMS" > "$CO/search_jobs.txt"
NS=$(wc -l < "$CO/search_jobs.txt" | tr -d ' ')
NH=0; for a in $ARMS; do [ "$a" = HEED ] && NH=$(( $(list "$MAPS" | wc -l) * $(echo $VARIATIONS | wc -w) )); done
KSET=""; [ "$DRY" = 1 ] && KSET="k=1"
note "counted games start: $NS search games, $NH heeding games${KSET:+, dry run with $KSET}"
( while sleep 120; do
    d=$(cat "$CO"/plans/*.jsonl 2>/dev/null | wc -l | tr -d ' ')
    h=$(ls "$CO"/runs_HEED/*.jsonl 2>/dev/null | wc -l | tr -d ' ')
    note "progress: search games $d of $NS, heeding games $h of $NH, load $(cut -d' ' -f1-3 /proc/loadavg 2>/dev/null)"
  done ) &
PROG=$!
s=$(now)
if [ "$NS" -gt 0 ]; then
  while read -r arm m v; do
    set -- $(arm_cmd "$arm"); [ -n "$KSET" ] && set -- "$1" "$KSET"
    echo "$arm $m $v $1 $2"
  done < "$CO/search_jobs.txt" |
    xargs -P "$WORKERS" -L 1 sh -c 'node "$0" "$5" "$3" "$4" "$1/$2-$3-$4.jsonl" "$6"' "$SEARCH_BUNDLE" "$CO/plans" \
    > "$O/logs/counted_search_play.txt" 2>&1   # $0 bundle, $1 plans folder; the line: $2 ARM $3 MAP $4 VAR $5 KIND $6 k=K
  e=$?
  record counted_search_play "$(since "$s")" "$e" "$(cat "$CO"/plans/*.jsonl 2>/dev/null | wc -l | tr -d ' ') of $NS plans"
fi
if [ "$NH" -gt 0 ]; then
  s=$(now)
  "$PY" -I "$A3B/heed_games.py" "$C" "$CO/runs_HEED" "$CO/rows_HEED.jsonl" "$MAPS" "$(echo $VARIATIONS | tr ' ' ',')" "$WORKERS" \
    > "$O/logs/counted_heed_play.txt" 2>&1
  e=$?
  record counted_heed_play "$(since "$s")" "$e" "$(wc -l < "$CO/rows_HEED.jsonl" 2>/dev/null | tr -d ' ') of $NH games"
fi
kill "$PROG" 2>/dev/null

# 7. The search games through the normal harness
s=$(now); he=0
for arm in $ARMS; do
  [ "$arm" = HEED ] && continue
  cat "$CO/plans/$arm"-*.jsonl > "$CO/plans_$arm.jsonl" 2>/dev/null
  "$PY" -I "$C/$T/team_plans_to_logs.py" "$C/python" "$CO/runs_$arm" "$CO/plans_$arm.jsonl" "$CO/rows_$arm.jsonl" "$WORKERS" \
    >> "$O/logs/counted_harness.txt" 2>&1 || he=1
done
record counted_harness "$(since "$s")" "$he" "$(grep -E 'as predicted' "$O/logs/counted_harness.txt" 2>/dev/null | tr '\n' ' ' | tail -c 300)"

# 8. Completeness, and every heeding log replayed
s=$(now)
"$PY" -I "$A3B/a3b_check.py" "$C/python" "$CO" "$ARMS" "$MAPS" "$(echo $VARIATIONS | tr ' ' ',')" "$WORKERS" > "$O/logs/counted_check.txt" 2>&1
e=$?
record counted_complete_and_replayed "$(since "$s")" "$e" "$(tail -1 "$O/logs/counted_check.txt")"

# 9. Summary and verdict
finish
