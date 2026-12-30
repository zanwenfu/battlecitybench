#!/bin/bash
# A10, the positive control for team wins (plan: ../plan.md, sections 7-9). Free: scripts only, no model, no key.
# Runs on the laptop, one step a call, at nice -n 10 with one game at a time (about 2 cores).
#
# The counted run is played from a clone pinned at the registered commit, outside the repo's working copy (plan section
# 9 has the exact commands), so that a commit by another session or an edit in the working copy cannot stop it. Its
# check step needs A10_WORKTREE, the main working copy, whose runs/ and results folders the variation check reads; it
# refuses to run from the working copy itself. Every later step runs the same clone's job on the same folder.
# Give each call a timeout well above 2 minutes: a batch takes about 75-85 s and the gate about 40-50 s.
#
#   job_a10.sh check  OUT              the commit (plan, tools and every code path committed), that the game code loads
#                                      from this clone, the variation check on 29-34, the draw table's hash, the tests.
#                                      Only when every one passes does it write OUT/COMMIT.txt (the commit, the engine
#                                      bundle's SHA-256 and "counted"; a "check passed" line; the code's folder) and
#                                      OUT/SIZE.txt (210 games a pairing: variations 29-34, the plan's size). A failed
#                                      check writes neither, and every later step refuses OUT.
#   job_a10.sh gate   OUT              the identity gate: 70 November games (heed and half-LR, maps 1-35, variation 6)
#                                      played again and compared line for line, then a broken copy that must be caught.
#                                      OUT/gate/PASSED is written last, only when both passed; batch, report and pack
#                                      require it. A gate that reached its comparison is never run again in OUT.
#   job_a10.sh batch  OUT V KIND       the counted games of one counted variation V (29-34): KIND sp = sp-AB, sp-BA,
#                                      sp-AA and sp-BB (140 games); half = half-LR, half-RL, half-LL and half-RR (140
#                                      games); ref = heed and ff (70 games)
#   job_a10.sh report OUT              the counted report (pc_report.py), into OUT/a10_report.txt and .json
#   job_a10.sh pack   OUT gate         the gate's logs into OUT/runs_gate.tar.xz
#   job_a10.sh pack   OUT V KIND       one batch's logs into OUT/runs_v<V>_<KIND>.tar.xz; each archive's list of members
#                                      is checked against the folder's logs (one call a part keeps each under 2 minutes)
#   job_a10.sh dry    OUT              every step on practice games only, plus the refusals: a failed check (the
#                                      variation check on A3b's variations 17-19, which it must find), a COMMIT.txt
#                                      without its "check passed" line, a gate whose broken copy was not caught, and
#                                      the dry folder itself, each refused; then the gate on maps 3 and 7, a call
#                                      killed partway and played again, and the counted teams on maps 3, 7 and 33 of
#                                      practice variation 26, each game compared with its practice game answer for
#                                      answer; the report in its dry mode; the packs.
#                                      Allowed with uncommitted tools and from the working copy (OUT/COMMIT.txt says so).
#
# A call killed partway (a tool's timeout, the laptop sleeping) can be run again into the same folder: rows are written
# only after every game of a call has ended, so its logs are moved to OUT/counted/killed/ (or OUT/gate/killed_*), every
# game of the call is played again from the first, and each moved log must equal its new game line for line (the games
# are deterministic). A batch whose rows were written is never played again.
# Each step stops at its first failure and prints "STEP <name> PASS" or "STEP <name> FAIL: <why>". Every command's exit
# status is saved on the line right after it (A3b's Amendment 2: a status read after a timer is the timer's).
set -u
STEP=${1:?step}; OUT=${2:?output folder}
case $OUT in /*) ;; *) OUT="$PWD/$OUT" ;; esac  # absolute from the start: later steps change folder before they write
JOB="$(cd "$(dirname "$0")" && pwd)/$(basename "$0")"
REPO=$(cd "$(dirname "$0")/../../.." && pwd)
REPO_REAL=$(cd "$REPO" && pwd -P)
WT=${A10_WORKTREE:-$REPO}  # the working copy the variation check reads: the main one when the job runs from a clone
HERE="$REPO/results/2026-12-13-team-positive-control"
PY="$REPO/.venv/bin/python"
T="$HERE/tools"
CODE_PATHS=(python env/src env/package.json battle-city results/2026-11-14-team-fixes/tools results/2026-11-04-baselines/tools
            results/2026-12-08-team-gap-repeat/tools results/2026-12-13-team-positive-control/tools
            results/2026-12-13-team-positive-control/jobs results/2026-12-13-team-positive-control/plan.md)
SIZE=210; COUNTED_VARIATIONS="29-34"  # the plan's size: 210 games a pairing
DRAWS_SHA=5320f14ca1c3f23552f77c946a4a36e055246fc2c181cf32f0db8d7dd89d1e33
fail() { echo "STEP $STEP FAIL: $*"; exit 1; }
nicepy() { nice -n 10 "$PY" -I "$@"; }
bundle_hash() { shasum -a 256 "$REPO/env/dist/server.mjs" | cut -d' ' -f1; }
now() { date -u +%FT%TZ; }

code_clean() {  # the code paths have no uncommitted change
  git -C "$REPO" diff --quiet HEAD -- "${CODE_PATHS[@]}" && [ -z "$(git -C "$REPO" ls-files --others --exclude-standard -- "${CODE_PATHS[@]}")" ]
}

check_folder() {  # OUT's check passed (its COMMIT.txt says so) and OUT was not made by a dry run
  [ -f "$OUT/COMMIT.txt" ] || fail "no $OUT/COMMIT.txt: run the check step first (a failed check writes none)"
  read -r want bundle mode < "$OUT/COMMIT.txt"
  [ "$mode" = "counted" ] || fail "$OUT was made by a dry run; counted steps need a folder made by the check step"
  grep -q "^check passed: " "$OUT/COMMIT.txt" || fail "$OUT/COMMIT.txt has no 'check passed' line: its check did not pass"
}

check_code() {  # this is the code the check ran: the same folder, HEAD, engine bundle and code paths
  local code; code=$(sed -n 's/^code: //p' "$OUT/COMMIT.txt")
  [ "$code" = "$REPO_REAL" ] || fail "this job runs from $REPO_REAL; the check ran from ${code:-an unrecorded folder}"
  [ "$(git -C "$REPO" rev-parse HEAD)" = "$want" ] || fail "HEAD is not $want"
  [ "$(bundle_hash)" = "$bundle" ] || fail "the engine bundle changed since the check step"
  code_clean || fail "the code paths changed since the commit"
}

gate_passed() {  # the identity gate passed in full: PASSED is written only after both of its checks passed
  [ -f "$OUT/gate/PASSED" ] || fail "the identity gate has not passed in $OUT (no gate/PASSED)"
  grep -qx "GATE PASS" "$OUT/gate/compare.txt" 2>/dev/null && grep -qx "BROKEN COPY CAUGHT" "$OUT/gate/broken.txt" 2>/dev/null \
    || fail "the identity gate has not passed in $OUT (its outputs do not say so)"
}

loads_here() {  # the games' code and engine load from this folder, as play() in pc_teams.py imports them
  local where p
  where=$(cd / && nicepy -c 'import os, sys; sys.path.insert(0, sys.argv[1] + "/python"); import battle_city_bench.env as e, battle_city_bench.llm.run as r; print(os.path.realpath(e.__file__)); print(os.path.realpath(r.__file__)); print(os.path.realpath(e.DEFAULT_SERVER))' "$REPO")
  rc=$?; [ $rc -eq 0 ] || fail "the game code does not load: exit $rc"
  while IFS= read -r p; do
    case $p in "$REPO_REAL"/*) ;; *) fail "the game code would load from $p, outside $REPO_REAL" ;; esac
  done <<< "$where"
  echo "the game code and the engine load from $REPO_REAL"
}

check_all() {  # $1 the variations the variation check looks at, $2 the mode written into COMMIT.txt. Every check runs
               # first; COMMIT.txt and its "check passed" line are written last, only when all of them passed.
  local vars=$1 mode=$2
  loads_here
  [ -d "$WT/runs" ] || fail "the working copy the variation check reads, $WT, has no runs/ folder: from a clone, set A10_WORKTREE to the main working copy"
  nicepy "$T/variation_check.py" "$REPO" "$head" "$vars" --worktree "$WT" > "$OUT/variation_check.txt" 2>&1
  rc=$?; tail -1 "$OUT/variation_check.txt"; [ $rc -eq 0 ] || fail "variation check: $(tail -1 "$OUT/variation_check.txt")"
  nicepy "$T/pc_draws.py" > "$OUT/draws.tsv"; rc=$?; [ $rc -eq 0 ] || fail "draws"
  grep -q "sha256 $DRAWS_SHA" "$OUT/draws.tsv" || fail "the draw table is not the plan's"
  echo "draw table: sha256 $DRAWS_SHA, as in the plan"
  nicepy -m unittest discover -s "$T" -p 'test_pc.py' > "$OUT/tests.txt" 2>&1
  rc=$?; tests=$(grep -E "^(Ran|OK|FAILED)" "$OUT/tests.txt" | tr '\n' ' '); echo "tests: $tests"
  [ $rc -eq 0 ] || fail "tests: $tests"
  [ "$(git -C "$REPO" rev-parse HEAD)" = "$head" ] || fail "HEAD moved during the check"
  [ "$(bundle_hash)" = "$bundle" ] || fail "the engine bundle changed during the check"
  if [ "$mode" = counted ]; then code_clean || fail "the code paths changed during the check"; fi
  printf '%s %s %s\ncheck passed: %s; no game on variations %s outside %s; draw table %s; tests %s\ncode: %s\n' \
    "$head" "$bundle" "$mode" "$(now)" "$vars" "$WT/results/2026-12-13-team-positive-control/practice" "$DRAWS_SHA" \
    "$tests" "$REPO_REAL" > "$OUT/COMMIT.txt"
  cp "$OUT/COMMIT.txt" "$OUT/counted/COMMIT.txt"
  echo "$SIZE" > "$OUT/SIZE.txt"
}

same_logs() {  # $1 the folder of moved logs, $2 the folder of the new games: each moved log must equal its new game
  nicepy "$T/pc_gate.py" --same "$1" "$2" "$REPO" > "$1/same.txt" 2>&1
  rc=$?; tail -1 "$1/same.txt"; [ $rc -eq 0 ] || fail "a log of the killed call differs from its new game: $(tail -1 "$1/same.txt")"
}

gate() {  # $1 maps. gate/PASSED is written last, only when the games equal November's and the broken copy is caught.
  local maps=$1 aside=""
  if [ -e "$OUT/gate/runs" ] || [ -e "$OUT/gate/rows.jsonl" ] || [ -e "$OUT/gate/play.txt" ]; then
    # a gate call killed before its comparison: it reached no verdict; its games are moved aside and played again
    aside="$OUT/gate/killed_$(date -u +%Y%m%dT%H%M%SZ)"
    mkdir -p "$aside" || fail "mkdir"
    for f in runs rows.jsonl play.txt; do [ -e "$OUT/gate/$f" ] && { mv "$OUT/gate/$f" "$aside/" || fail "mv"; }; done
    echo "$(now) the gate's killed call moved to ${aside#"$OUT"/}; the gate is played again from its first game" | tee -a "$OUT/gate/killed.txt"
  fi
  nicepy "$T/pc_teams.py" "$OUT/gate/runs" "$OUT/gate/rows.jsonl" heed,half-LR "$maps" 6 6 --prompts > "$OUT/gate/play.txt" 2>&1
  rc=$?; cat "$OUT/gate/play.txt"; [ $rc -eq 0 ] || fail "gate games: exit $rc"
  [ -n "$aside" ] && [ -d "$aside/runs" ] && same_logs "$aside/runs" "$OUT/gate/runs"
  nicepy "$T/pc_gate.py" "$OUT/gate/runs" "$REPO" "$maps" > "$OUT/gate/compare.txt" 2>&1
  rc=$?; tail -1 "$OUT/gate/compare.txt"; [ $rc -eq 0 ] || fail "identity gate: $(tail -1 "$OUT/gate/compare.txt")"
  nicepy "$T/pc_gate.py" --broken "$OUT/gate/runs" "$REPO" "${maps%%[,-]*}" > "$OUT/gate/broken.txt" 2>&1
  rc=$?; tail -1 "$OUT/gate/broken.txt"; [ $rc -eq 0 ] || fail "the broken copy was not caught"
  printf 'gate passed: %s; %s; %s\n' "$(now)" "$(tail -1 "$OUT/gate/compare.txt")" "$(tail -1 "$OUT/gate/broken.txt")" > "$OUT/gate/PASSED"
}

teams_of() {  # $1 kind
  case $1 in sp) echo sp-AB,sp-BA,sp-AA,sp-BB ;; half) echo half-LR,half-RL,half-LL,half-RR ;; ref) echo heed,ff ;; *) return 1 ;; esac
}

has_rows() {  # $1 teams (a comma list) $2 variation: rows.jsonl already holds a row of one of them on that variation
  [ -f "$OUT/counted/rows.jsonl" ] || return 1
  nicepy -c 'import json, sys
t, v = set(sys.argv[2].split(",")), int(sys.argv[3])
sys.exit(0 if any(r["team"] in t and int(r["seed"]) == v for r in (json.loads(l) for l in open(sys.argv[1]) if l.strip())) else 1)' \
    "$OUT/counted/rows.jsonl" "$1" "$2"
}

batch() {  # $1 variation $2 kind $3 maps $4 allowed variations
  local v=$1 kind=$2 maps=$3 allowed=$4 teams t0 left aside="" f
  teams=$(teams_of "$kind") || fail "kind $kind (sp, half or ref)"
  local tag="v${v}_$kind"
  [ -e "$OUT/counted/done_$tag" ] && fail "batch $tag was already played"
  has_rows "$teams" "$v" && fail "batch $tag has rows in rows.jsonl but no done mark: a person must look before anything else"
  left=$(ls "$OUT/counted/runs" 2>/dev/null | grep -E "$(log_re "$kind" "$v")")
  if [ -n "$left" ]; then  # a call killed partway: its logs are moved aside and every game is played again
    aside="$OUT/counted/killed/${tag}_$(date -u +%Y%m%dT%H%M%SZ)"
    mkdir -p "$aside" || fail "mkdir"
    for f in $left; do mv "$OUT/counted/runs/$f" "$aside/" || fail "mv $f"; done
    [ -e "$OUT/counted/play_$tag.txt" ] && { mv "$OUT/counted/play_$tag.txt" "$aside/" || fail "mv"; }
    echo "$(now) batch $tag: $(echo "$left" | wc -l | tr -d ' ') logs of a killed call moved to ${aside#"$OUT"/}; the batch is played again from its first game" | tee -a "$OUT/counted/killed.txt"
  fi
  t0=$(date +%s)
  nicepy "$T/pc_teams.py" "$OUT/counted/runs" "$OUT/counted/rows.jsonl" "$teams" "$maps" "$v" "$allowed" --prompts > "$OUT/counted/play_$tag.txt" 2>&1
  rc=$?; cat "$OUT/counted/play_$tag.txt"; [ $rc -eq 0 ] || fail "batch $tag: exit $rc"
  echo "batch $tag: $(( $(date +%s) - t0 )) s"
  [ -n "$aside" ] && same_logs "$aside" "$OUT/counted/runs"
  now > "$OUT/counted/done_$tag"
}

log_re() {  # $1 kind (gate, sp, half or ref) $2 variation: the names of that part's logs
  case $1 in
    gate) echo "^team-(heed|half-LR)_none_turn_stage[0-9]+_seed6\.jsonl$" ;;
    sp) echo "^team-sp-(AB|BA|AA|BB)_none_turn_stage[0-9]+_seed$2\.jsonl$" ;;
    half) echo "^team-half-(LR|RL|LL|RR)_none_turn_stage[0-9]+_seed$2\.jsonl$" ;;
    ref) echo "^team-(heed|ff)_none_turn_stage[0-9]+_seed$2\.jsonl$" ;;
    *) return 1 ;;
  esac
}

pack_part() {  # $1 folder (gate or counted) $2 the logs' name pattern $3 archive name $4 the number of logs it must hold
  local dir=$1 re=$2 name=$3 want=$4 files n
  [ -e "$OUT/$name" ] && fail "$OUT/$name exists"
  files=$(cd "$OUT/$dir/runs" && ls | grep -E "$re" | sed 's|^|runs/|' | sort)
  n=$(echo "$files" | grep -c '\.jsonl$')
  [ "$n" = "$want" ] || fail "$name: $n logs in $OUT/$dir/runs, not $want"
  # COPYFILE_DISABLE: macOS tar would add a "._" member for each file's extended attributes
  (cd "$OUT/$dir" && echo "$files" | COPYFILE_DISABLE=1 nice -n 10 tar -cJf "$OUT/$name" -T -); rc=$?; [ $rc -eq 0 ] || fail "tar $name"
  # listed back with Python's tarfile, which shows every member (macOS tar's own listing hides "._" members)
  [ "$(nicepy -c 'import sys, tarfile; print("\n".join(m.name for m in tarfile.open(sys.argv[1])))' "$OUT/$name" | sort)" = "$files" ] \
    || fail "$name does not hold exactly the folder's $n logs"
  echo "$name: $n logs packed and listed back, sha256 $(shasum -a 256 "$OUT/$name" | cut -d' ' -f1)"
}

expect_refused() {  # $1 why (grep pattern the refusal must contain), then the job's arguments
  local why=$1; shift
  bash "$JOB" "$@" > "$OUT/refusal.txt" 2>&1; rc=$?
  [ $rc -ne 0 ] && grep -q "FAIL: .*$why" "$OUT/refusal.txt" || fail "'$*' was not refused for '$why': $(tail -1 "$OUT/refusal.txt")"
  echo "refused as it should: $1 ${*:3}: $(tail -1 "$OUT/refusal.txt")"
}

counted_variation() { case $1 in 29|30|31|32|33|34) return 0 ;; *) return 1 ;; esac; }

case $STEP in
  check|dry)
    [ -e "$OUT" ] && fail "$OUT exists; use a new folder"
    [ "$STEP" = check ] && [ $# -gt 2 ] && fail "the plan fixes the size at 210 games a pairing; check takes no size"
    case $WT in /*) ;; *) fail "A10_WORKTREE must be an absolute path" ;; esac
    if [ "$STEP" = check ] && [ "$(cd "$WT" 2>/dev/null && pwd -P)" = "$REPO_REAL" ]; then
      fail "run the counted job from a clone pinned at the registered commit (plan section 9), with A10_WORKTREE set to the main working copy"
    fi
    mkdir -p "$OUT/gate" "$OUT/counted" || fail "mkdir"
    head=$(git -C "$REPO" rev-parse HEAD); rc=$?; [ $rc -eq 0 ] || fail "git"
    [ -f "$REPO/env/dist/server.mjs" ] || fail "no engine bundle (cd env && npm run build)"
    bundle=$(bundle_hash)
    if [ "$STEP" = check ]; then
      code_clean || fail "the code paths have uncommitted changes: commit the plan and tools first"
      git -C "$REPO" cat-file -e "$head:results/2026-12-13-team-positive-control/plan.md" 2>/dev/null || fail "plan.md is not in the commit"
      check_all "$COUNTED_VARIATIONS" counted
      echo "STEP check PASS"; exit 0
    fi
    # The refusals first. (1) A failed check: the variation check on A3b's variations 17-19, which it must find. No
    # COMMIT.txt may be written, and gate, batch, report and pack must each refuse the folder.
    ( OUT="$OUT/failed_check"; mkdir -p "$OUT/gate" "$OUT/counted"; check_all 17-19 dry-failcheck ) > "$OUT/failed_check.txt" 2>&1
    rc=$?; [ $rc -ne 0 ] && grep -q "FAIL: variation check" "$OUT/failed_check.txt" || fail "the failing check did not fail at the variation check"
    [ ! -e "$OUT/failed_check/COMMIT.txt" ] && [ ! -e "$OUT/failed_check/counted/COMMIT.txt" ] || fail "a failed check wrote COMMIT.txt"
    grep -q "^the game code and the engine load from " "$OUT/failed_check.txt" || fail "the failing check did not check where the code loads from"
    echo "failed check, as it should: $(tail -1 "$OUT/failed_check.txt"); no COMMIT.txt written"
    for args in "gate" "batch 29 sp" "report" "pack gate" "pack 29 sp"; do
      expect_refused "no .*COMMIT.txt" ${args%% *} "$OUT/failed_check" $(echo "$args" | cut -s -d' ' -f2-)
    done
    # (2) A COMMIT.txt without its "check passed" line (as the job wrote it before every check ran, before an earlier fix).
    mkdir -p "$OUT/no_pass_line/gate" "$OUT/no_pass_line/counted"
    echo "$head $bundle counted" > "$OUT/no_pass_line/COMMIT.txt"
    for args in "gate" "batch 29 sp" "report" "pack gate" "pack 29 sp"; do
      expect_refused "no 'check passed' line" ${args%% *} "$OUT/no_pass_line" $(echo "$args" | cut -s -d' ' -f2-)
    done
    # (3) A gate whose games equal November's ("GATE PASS") but whose broken copy was not caught, so it wrote no
    # PASSED: batch, report and pack gate must refuse it before anything else (practice variation 26 is named, so no
    # step could play a game even if this refusal failed).
    mkdir -p "$OUT/gate_failed/gate" "$OUT/gate_failed/counted"
    printf '%s %s counted\ncheck passed: a stand-in for this refusal\ncode: %s\n' "$head" "$bundle" "$REPO_REAL" > "$OUT/gate_failed/COMMIT.txt"
    echo "GATE PASS" > "$OUT/gate_failed/gate/compare.txt"; echo "BROKEN COPY NOT CAUGHT" > "$OUT/gate_failed/gate/broken.txt"
    for args in "batch 26 sp" "report" "pack gate"; do
      expect_refused "identity gate has not passed" ${args%% *} "$OUT/gate_failed" $(echo "$args" | cut -s -d' ' -f2-)
    done
    # (4) The counted teams on a counted variation, with only practice allowed: refused before any game.
    nicepy "$T/pc_teams.py" "$OUT/refused/runs" "$OUT/refused/rows.jsonl" sp-AB 3 29 26 > "$OUT/refused.txt" 2>&1
    rc=$?; [ $rc -ne 0 ] && [ ! -e "$OUT/refused/rows.jsonl" ] || fail "a counted variation was not refused in the dry run"
    echo "refused as it should: $(tail -1 "$OUT/refused.txt")"
    code_clean && clean=committed || clean=uncommitted
    printf '%s %s dry-%s\ncode: %s\n' "$head" "$bundle" "$clean" "$REPO_REAL" > "$OUT/COMMIT.txt"; cp "$OUT/COMMIT.txt" "$OUT/counted/COMMIT.txt"
    # (5) The dry folder itself, in every counted step.
    for args in "gate" "batch 29 sp" "report" "pack gate"; do
      expect_refused "made by a dry run" ${args%% *} "$OUT" $(echo "$args" | cut -s -d' ' -f2-)
    done
    rm -f "$OUT/refusal.txt"
    gate 3,7
    gate_passed; echo "gate/PASSED: $(cat "$OUT/gate/PASSED")"
    # A call killed partway: one game of the sp batch is in runs/ with no row (a stand-in for a call killed after its
    # first game). The batch must move it aside, play every game again, and find the moved log equal to its new game.
    nicepy "$T/pc_teams.py" "$OUT/counted/runs" "$OUT/killed_standin_rows.jsonl" sp-AB 3 26 26 --prompts > "$OUT/killed_standin.txt" 2>&1
    rc=$?; [ $rc -eq 0 ] || fail "the killed call's stand-in: exit $rc"
    batch 26 sp 3,7,33 26
    ls -d "$OUT"/counted/killed/v26_sp_*/team-sp-AB_none_turn_stage3_seed26.jsonl > /dev/null 2>&1 || fail "the killed call's log was not moved aside"
    grep -qx "1 of 1 the same" "$OUT"/counted/killed/v26_sp_*/same.txt || fail "the killed call's log was not compared with its new game"
    batch 26 half 3,7,33 26
    batch 26 ref 3,7,33 26
    ( batch 26 sp 3,7,33 26 ) > "$OUT/refusal.txt" 2>&1; rc=$?
    [ $rc -ne 0 ] && grep -q "FAIL: batch v26_sp was already played" "$OUT/refusal.txt" || fail "a batch played twice was not refused"
    echo "refused as it should: the same batch again: $(tail -1 "$OUT/refusal.txt")"; rm -f "$OUT/refusal.txt"
    # Every dry game must be its practice game again, answer for answer (the turn texts and player names aside).
    nicepy "$T/practice_replay.py" same "$OUT/counted/runs" > "$OUT/same_as_practice.txt" 2>&1
    rc=$?; tail -1 "$OUT/same_as_practice.txt"; [ $rc -eq 0 ] || fail "the dry games differ from the practice games"
    nicepy "$T/pc_report.py" "$OUT/counted" --commit "$head" --dry --maps 3,7,33 --variations 26 --json "$OUT/a10_report.json" > "$OUT/a10_report.txt" 2>&1
    rc=$?; cat "$OUT/a10_report.txt"; [ $rc -eq 0 ] || fail "report"
    pack_part gate "$(log_re gate)" runs_gate.tar.xz 4
    for k in sp half ref; do
      pack_part counted "$(log_re $k 26)" "runs_v26_$k.tar.xz" $([ $k = ref ] && echo 6 || echo 12)
    done
    echo "STEP dry PASS ($clean code)"; exit 0 ;;
  gate)
    check_folder; check_code
    [ -e "$OUT/gate/compare.txt" ] && fail "the gate was already run in $OUT (it reached its comparison); a gate that failed needs a new folder"
    gate 1-35; echo "STEP gate PASS"; exit 0 ;;
  batch)
    check_folder; gate_passed; check_code; V=${3:?variation}; K=${4:?sp, half or ref}
    [ "$(cat "$OUT/SIZE.txt")" = "$SIZE" ] || fail "$OUT/SIZE.txt is not $SIZE"
    counted_variation "$V" || fail "variation $V is not counted (29-34)"
    batch "$V" "$K" 1-35 "$COUNTED_VARIATIONS"; echo "STEP batch $V $K PASS"; exit 0 ;;
  report)
    check_folder; gate_passed; check_code; read -r head _ _ < "$OUT/COMMIT.txt"
    [ "$(cat "$OUT/SIZE.txt")" = "$SIZE" ] || fail "$OUT/SIZE.txt is not $SIZE"
    nicepy "$T/pc_report.py" "$OUT/counted" --commit "$head" --size "$SIZE" --json "$OUT/a10_report.json" > "$OUT/a10_report.txt" 2>&1
    rc=$?; cat "$OUT/a10_report.txt"; [ $rc -eq 0 ] || fail "report"
    echo "STEP report PASS"; exit 0 ;;
  pack)
    check_folder; PART=${3:?gate, or a counted variation and its kind}
    if [ "$PART" = gate ]; then
      gate_passed; check_code
      pack_part gate "$(log_re gate)" runs_gate.tar.xz 70
    else
      check_code
      K=${4:?sp, half or ref}; teams_of "$K" > /dev/null || fail "kind $K (sp, half or ref)"
      counted_variation "$PART" || fail "variation $PART is not counted (29-34)"
      [ -e "$OUT/counted/done_v${PART}_$K" ] || fail "batch v${PART}_$K has not been played in $OUT"
      pack_part counted "$(log_re "$K" "$PART")" "runs_v${PART}_$K.tar.xz" $([ "$K" = ref ] && echo 70 || echo 140)
    fi
    echo "STEP pack $PART ${4:-} PASS (the loose logs stay until the Drive copy is checked)"; exit 0 ;;
  *) fail "unknown step" ;;
esac
