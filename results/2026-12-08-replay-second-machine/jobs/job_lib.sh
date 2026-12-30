#!/bin/bash
# A2: what every machine run does (sourced by job_run1.sh, job_run2.sh, job_run3.sh). Free work only: no model is called,
# and no key, token or link is here. Plan: results/2026-12-08-replay-second-machine/plan.md, sections 4-6 and 8.
#
# The job contract of the user-data template (aws_pkg/user-data.tmpl.sh):
#   BCB_JOB      this folder ($W/in/job): the scripts, tools/ and data/ (the list, the code map, the Duke lists)
#   BCB_OUT      the outputs folder ($W/out/job), packed into out.tar.gz at the end
#   BCB_CONSOLE  the serial console, for short progress lines (read with GetConsoleOutput)
#   PY           the venv's Python (the current commit's locked packages); node and npm are on PATH
# Also from the inputs (inputs.tar, unpacked into $W/in): commits/<sha40>.tar.gz (git archive of each pinned commit),
# commits/reask-<sha40>.tar.gz (the re-asks' commits), logs/results/... (the listed git logs, as in the repo).
# The Duke archive arrives as $W/in/duke.tar.gz, fetched in the background by the user data (aws_pkg/user-data.tmpl.sh,
# from the Duke link of render_launch.py --duke-url-file) in the machine's first minutes; $W/in/duke.exit holds curl's
# exit code once it is done.
# Work files go to $W/a2, never into the outputs.
#
# BCB_DRY=1 is for the laptop dry run only (plan section 8, step 2), with inputs built by build_inputs_a2.sh in its dry
# mode: npm ci is replaced by a link to BCB_DRY_NODE_MODULES; one worker; only the games of data/dry_games.tsv are
# planned (SELECT "dry"); the code check, the Duke count and the Duke copy check (Amendment 4) read data/dry_list.tsv
# (the list cut to those games); the Duke archive is the small fake named in data/dry_duke.env, and the Duke copy check
# expects its count. A real run refuses a job whose COMMIT.txt is not a commit, so a dry build can never be launched as
# a real one.
set -uo pipefail
J=${BCB_JOB:?}; O=${BCB_OUT:?}; PY=${PY:-python3}; CONSOLE=${BCB_CONSOLE:-}; DRY=${BCB_DRY:-0}
IN=$(dirname "$J"); W=$(dirname "$IN"); WK=$W/a2; T=$J/tools; D=$J/data
LIST=$D/game_list.tsv; CMAP=$D/code_map.tsv; CHECK_LIST=$D/game_list.tsv
CUR=b992566ac56dff8ac8d3f732d656eb6afb7b6544
DUKE_BYTES=2158522553; DUKE_MD5=08a87d98a238f4404b108fd7cfe89c81; DUKE_AFTER_N=9182
DUKE_ROOT=${BCB_WORK}   # the Duke folder the archive was made from (the archive's README.txt)
NPROC=$(nproc 2>/dev/null || getconf _NPROCESSORS_ONLN)
if [ "$DRY" = 1 ]; then
  # shellcheck disable=SC1091
  . "$D/dry_duke.env" || { echo "dry run: no data/dry_duke.env"; exit 1; }   # DUKE_BYTES, DUKE_MD5, DUKE_AFTER_N
  CHECK_LIST=$D/dry_list.tsv; NPROC=1
fi
mkdir -p "$O" "$WK"
TSV=$O/timings.tsv; FAILED=$O/failed_steps.txt; STOPPED=0
printf 'step\tseconds\texit\tnote\n' > "$TSV"; : > "$FAILED"

note() {
  local m="BCB-JOB $(date -u +%H:%M:%S) $RUN $*"
  echo "$m"
  if [ -n "$CONSOLE" ]; then echo "$m" >> "$CONSOLE" 2>/dev/null || true; fi
}

# step NAME FUNCTION [ARGS]: run one step unless the run has stopped; time it; a non-zero exit marks it failed
step() {
  local name=$1 s e; shift
  if [ "$STOPPED" = 1 ]; then note "$name: skipped (the run stopped earlier)"; echo "$name(skipped)" >> "$FAILED"; return 1; fi
  s=$(date +%s); note "$name: start"
  "$@" > "$O/logs/$name.txt" 2>&1; e=$?
  printf '%s\t%s\t%s\t%s\n' "$name" "$(( $(date +%s) - s ))" "$e" "$(tail -1 "$O/logs/$name.txt" | cut -c1-200)" >> "$TSV"
  note "$name: exit $e, $(( $(date +%s) - s )) s: $(tail -1 "$O/logs/$name.txt" | cut -c1-160)"
  [ "$e" = 0 ] || echo "$name" >> "$FAILED"
  return "$e"
}
# must: a failed step stops the run before any replay (plan section 4: any mismatch stops the run before pass 1)
must() { step "$@" || { STOPPED=1; note "STOP after $1"; }; }

start_job() {
  RUN=$1; mkdir -p "$O/logs"
  note "A2 $RUN start: tools commit $(cat "$J/COMMIT.txt"), $NPROC processors, dry=$DRY"
  if [ "$DRY" != 1 ] && ! grep -qxE '[0-9a-f]{40}' "$J/COMMIT.txt"; then
    STOPPED=1; note "STOP: COMMIT.txt is not a commit (a dry build?); no step runs"; echo start >> "$FAILED"
  fi
}

machine_facts() {
  echo "run $RUN"; echo "date_utc $(date -u +%Y-%m-%dT%H:%M:%SZ)"; echo "host $(hostname)"; echo "cores $NPROC"
  lscpu 2>/dev/null | grep -E '^(Architecture|Model name|Vendor ID|Thread\(s\) per core|Core\(s\) per socket|Socket\(s\)):'
  free -m 2>/dev/null | sed -n 2p; grep -E '^PRETTY_NAME' /etc/os-release 2>/dev/null; uname -srm
  echo "node $(node --version) npm $(npm --version)"; echo "python $("$PY" --version 2>&1)"
  echo "tools commit $(cat "$J/COMMIT.txt")"
} > "$O/machine.txt" 2>&1

check_inputs() {  # every input file against the SHA-256 recorded when inputs.tar was built
  cp "$J/COMMIT.txt" "$O/tools_commit.txt"
  (cd "$IN" && sha256sum -c --quiet "$J/inputs_manifest.sha256") && echo "inputs: $(wc -l < "$J/inputs_manifest.sha256") files, SHA-256 OK"
}

setup_codes() {  # unpack every pinned commit; build each commit's engine bundle once, with the locked esbuild
  local f sha d esb build
  build='"build": "esbuild src/server.ts --bundle --platform=node --format=esm --target=node18 --outfile=dist/server.mjs"'
  for f in "$IN"/commits/[0-9a-f]*.tar.gz; do
    sha=$(basename "$f" .tar.gz); d=$WK/codes/${sha:0:12}
    mkdir -p "$d" && tar -xzf "$f" -C "$d" || return 1
  done
  d=$WK/codes/${CUR:0:12}/env
  if [ "$DRY" = 1 ] && [ -n "${BCB_DRY_NODE_MODULES:-}" ]; then
    ln -s "$BCB_DRY_NODE_MODULES" "$d/node_modules" && echo "dry run: npm ci replaced by a link to $BCB_DRY_NODE_MODULES"
  else
    (cd "$d" && npm ci --no-audit --no-fund) || return 1
  fi
  esb=$d/node_modules/.bin/esbuild; echo "esbuild $("$esb" --version)"
  [ "$("$esb" --version)" = 0.25.12 ] || { echo "esbuild is not 0.25.12"; return 1; }
  for d in "$WK"/codes/*/; do
    [ -d "$d/env" ] || continue   # python only: the server is the Duke archive's
    grep -qF "$build" "$d/env/package.json" || { echo "$d: another build script"; return 1; }
    cmp -s "$d/env/package-lock.json" "$WK/codes/${CUR:0:12}/env/package-lock.json" || { echo "$d: another lock file"; return 1; }
    (cd "$d/env" && "$esb" src/server.ts --bundle --platform=node --format=esm --target=node18 \
       --outfile=dist/server.mjs --log-level=warning) || return 1
    echo "$(basename "$d") $(sha256sum "$d/env/dist/server.mjs" | cut -c1-16)"
  done
  echo "codes: $(ls "$WK/codes" | wc -l) unpacked, bundles built"
}

setup_duke() {  # the Duke archive: wait for the download, check size and MD5, unpack only the files A2 reads
  local i list first tarlist p l t real miss=0 n_links=0 n_moved=0 n_dangling=0
  for i in $(seq 1 90); do [ -s "$IN/duke.exit" ] && break; [ $((i % 6)) = 0 ] && note "waiting for the Duke archive: $(du -m "$IN/duke.tar.gz" 2>/dev/null | cut -f1) MB"; sleep 10; done
  [ "$(cat "$IN/duke.exit" 2>/dev/null)" = 0 ] || { echo "Duke archive download failed or never came"; return 1; }
  [ "$(wc -c < "$IN/duke.tar.gz" | tr -d ' ')" = "$DUKE_BYTES" ] || { echo "Duke archive size differs"; return 1; }
  [ "$(md5sum "$IN/duke.tar.gz" | cut -d' ' -f1)" = "$DUKE_MD5" ] || { echo "Duke archive MD5 differs"; return 1; }
  list=$WK/duke_extract.txt; first=$(tar -tzf "$IN/duke.tar.gz" | head -1)
  case $first in ./*) sed 's#^#./#' "$D/duke_extract.txt" > "$list";; *) cp "$D/duke_extract.txt" "$list";; esac
  mkdir -p "$WK/duke"
  if tar --version 2>/dev/null | grep -q 'GNU tar'; then tarlist=(--no-wildcards --verbatim-files-from -T "$list")
  else tarlist=(-T "$list"); fi   # the laptop dry run's bsdtar
  if ! tar -xzf "$IN/duke.tar.gz" -C "$WK/duke" "${tarlist[@]}"; then
    # Amendment 2: the manifest cannot show hard links. A listed file stored as a hard link to a file that is not
    # unpacked makes the selective unpack fail ("Cannot hard link"). Then the whole archive is unpacked (12.67 GB;
    # the 40 GB disk holds it beside the other inputs).
    echo "the selective unpack failed (its message is above); unpacking the whole archive instead"
    note "Duke: the selective unpack failed; unpacking the whole archive"
    rm -rf "$WK/duke" && mkdir -p "$WK/duke"   # nothing of the failed unpack is kept
    tar -xzf "$IN/duke.tar.gz" -C "$WK/duke" || { echo "the whole unpack failed too"; return 1; }
    echo "whole archive unpacked: $(du -sm "$WK/duke" | cut -f1) MB; disk: $(df -m "$WK" | awk 'NR == 2 { print $4 }') MB free"
  fi
  while IFS= read -r p; do   # every listed path is now there (a file, a folder or a link)
    [ -e "$WK/duke/$p" ] || [ -L "$WK/duke/$p" ] || { miss=$((miss + 1)); [ "$miss" -le 5 ] && echo "missing after the unpack: $p"; }
  done < "$D/duke_extract.txt"
  [ "$miss" = 0 ] || { echo "$miss listed paths are missing after the unpack"; return 1; }
  # Amendment 2: every unpacked link is logged with its target. A target under the Duke folder ($DUKE_ROOT/...) does
  # not exist on this machine, so the link is pointed at the same path in the unpacked copy: it is still followed as it
  # was on Duke (plan section 4). The code check then prints each server's real path.
  while IFS= read -r l; do
    t=$(readlink "$l"); n_links=$((n_links + 1))
    echo "link ${l#"$WK/duke/"} -> $t"
    case $t in "$DUKE_ROOT"/*)
      ln -sfn "$WK/duke/${t#"$DUKE_ROOT"/}" "$l" || return 1; n_moved=$((n_moved + 1))
      echo "  a Duke path: pointed at the unpacked copy, -> $(readlink "$l")";;
    esac
    if [ -e "$l" ]; then real=$("$PY" -I -c 'import os, sys; print(os.path.realpath(sys.argv[1]))' "$l")
      echo "  resolves to ${real#"$WK/duke/"}"
    else n_dangling=$((n_dangling + 1)); echo "  resolves to nothing here (a server behind it stops the run at the code check)"; fi
  done < <(find "$WK/duke" -type l | LC_ALL=C sort)
  echo "Duke archive: size and MD5 OK; $(wc -l < "$list" | tr -d ' ') listed paths present; $n_links links, $n_moved pointed from a Duke path to the unpacked copy, $n_dangling resolve to nothing"
}

extract_git_logs() {  # each listed git archive unpacked under $WK/x/<its path in the repo>
  local n=0 a
  while IFS= read -r a; do
    mkdir -p "$WK/x/$a" && tar -xf "$IN/logs/$a" -C "$WK/x/$a" || return 1; n=$((n + 1))
  done < <(cd "$IN/logs" && find results -type f \( -name '*.tar.xz' -o -name '*.tar.gz' -o -name '*.tgz' -o -name '*.tar' \) | sort)
  echo "git archives unpacked: $n; loose git logs: $(cd "$IN/logs" && find results -type f -name '*.jsonl' | wc -l)"
}

run_code_check() { "$PY" -I "$T/code_check.py" "$CHECK_LIST" "$CMAP" "$WK" "$D/expected_bundles.tsv" "$O"; }
run_duke_counts() { "$PY" -I "$T/duke_counts.py" "$CHECK_LIST" "$WK/duke" "$O"; }
# Amendment 4: the copy check now fails on a listed Duke log it cannot read, so it reads the list the Duke count reads:
# the list itself in a real run (CHECK_LIST is LIST), the dry list in the laptop dry run (the fake archive's logs).
run_duke_copies() { "$PY" -I "$T/duke_copies.py" "$CHECK_LIST" "$WK/duke" "$D/duke_after.tsv" "$D/git_logs.tsv" "$O" "$DUKE_AFTER_N"; }

# run_codes PLAN_DIR TOOL OUT [EXTRA]: one code at a time, all processors on its games; BCB line per code
run_codes() {
  local plan=$1 tool=$2 out=$3 extra=${4:-} cid py server n items ndone=0 total
  total=$(awk -F'\t' 'NR > 1 { s += $4 } END { print s + 0 }' "$plan/plan.tsv")
  while IFS=$'\t' read -r cid py server n items; do
    if [ "$tool" = replay ]; then
      A2_CODE_PY=$py BATTLE_CITY_SERVER=$server "$PY" -I "$T/replay_code.py" "$items" "$out" "$NPROC" "$RUN" || return 1
    else
      A2_CODE_PY=$py BATTLE_CITY_SERVER=$server "$PY" -I "$T/break_check.py" "$items" "$out" "$extra" "$RUN" || return 1
    fi
    ndone=$((ndone + n))
    if [ "$tool" = replay ]; then
      note "$(basename "$out") $cid: $n done ($ndone of $total); rows $(wc -l < "$out"), errors $(grep -c '"error": "' "$out"), with checkpoint problems $(grep -c '"problems_n": [1-9]' "$out")"
    else
      note "$(basename "$out") $cid: $n pairs done ($ndone of $total); not all caught so far $(grep -c '"all_caught": false' "$out")"
    fi
  done < <(tail -n +2 "$plan/plan.tsv")
}

# run_pass SELECT ROLES NAME: plan the games, replay each with its code, then count rows, errors and differences
run_pass() {
  local sel=$1 roles=$2 name=$3 out=$O/$3.jsonl fixed=$J/sample_run1.tsv
  [ "$DRY" = 1 ] && { sel=dry; fixed=$D/dry_games.tsv; }
  rm -rf "$WK/plans/$name" "$out"
  "$PY" -I "$T/plan_pass.py" pass "$LIST" "$CMAP" "$WK" "$IN" "$sel" "$roles" "$WK/plans/$name" "$fixed" || return 1
  run_codes "$WK/plans/$name" replay "$out" || return 1
  "$PY" -I -c '
import json, sys
sys.path.insert(0, sys.argv[4])
from compare_runs import checkpoint_gap   # criterion 3 of Amendment 2: a checkpoint the check did not compare
rows = [json.loads(l) for l in open(sys.argv[1])]
want = sum(int(l.split("\t")[3]) for l in open(sys.argv[2]).readlines()[1:])
err = sum("error" in r for r in rows); prob = sum(bool(r.get("problems_n")) for r in rows)
nb = sum(r.get("bytes_as_listed") is False for r in rows); gap = sum(bool(checkpoint_gap(r)) for r in rows)
print(f"{sys.argv[3]}: {len(rows)} rows of {want}; errors {err}; with checkpoint differences {prob}; "
      f"with a checkpoint not compared {gap}; bytes not as listed {nb}")
sys.exit(0 if len(rows) == want else 1)' "$out" "$WK/plans/$name/plan.tsv" "$name" "$T"
}

run_breaks() {
  rm -rf "$WK/plans/breaks" "$O/breaks.jsonl"
  local dry=(); [ "$DRY" = 1 ] && dry=("$D/dry_games.tsv")
  "$PY" -I "$T/plan_pass.py" breaks "$LIST" "$CMAP" "$WK" "$IN" "$O/duke_logs.tsv" "$WK/plans/breaks" ${dry[@]+"${dry[@]}"} || return 1
  run_codes "$WK/plans/breaks" break "$O/breaks.jsonl" "$WK/tmp/breaks" || return 1
  "$PY" -I -c '
import json, sys
rows = [json.loads(l) for l in open(sys.argv[1])]
bad = [(r["family"], r["kind"]) for r in rows if not (r.get("same_twice") and r.get("all_caught"))]
alone = sum(x.get("checkpoint_check_caught", False) for r in rows for x in r.get("breaks", []))
n = sum(len(r.get("breaks", [])) for r in rows)
print(f"breaks: {len(rows)} family-kind pairs, {n} breaks, not caught or plain replays differ: {len(bad)} {bad[:5]}; checkpoint check alone caught {alone}")
sys.exit(1 if bad else 0)' "$O/breaks.jsonl"
}

run_rerender() {
  "$PY" -I "$T/rerender.py" "$IN/commits" "$WK/codes/${CUR:0:12}/python" "$WK/rerender" "$O" "$PY"
}

finish() {  # compress the big outputs, write VERDICT
  local f
  for f in "$O"/pass*.jsonl "$O"/current.jsonl; do [ -s "$f" ] && xz -T0 -6 -f "$f"; done
  if [ -s "$FAILED" ]; then echo "FAIL: $(tr '\n' ' ' < "$FAILED")" > "$O/VERDICT"; else echo PASS > "$O/VERDICT"; fi
  note "VERDICT $(cat "$O/VERDICT")"
  [ "$(cat "$O/VERDICT")" = PASS ]
}
