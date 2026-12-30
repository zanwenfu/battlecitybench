#!/bin/bash
# Build inputs.tar for the A2 machine runs, on the laptop, from COMMITTED files only (git archive and git show; the
# working copy and runs/ are never read). Adapted from aws_pkg/build_inputs.sh (the 8 Dec test). Light: git archives,
# 17 esbuild runs of under a second each, small Python steps. Run it at low priority: nice -n 10.
#
#   build_inputs_a2.sh REPO TOOLS_COMMIT CHAIN_WORK DUKE_DIR OUT_DIR
#     TOOLS_COMMIT  the commit that holds these jobs and tools (recorded in every run's outputs)
#     CHAIN_WORK    the folder of the list chain's re-run before run 1 (tools/run_chain.sh, with run 1b's
#                   duke_copies.tsv as BY_PATH since Amendment 4): its game_list.tsv must be the committed list, byte
#                   for byte; its game_list_ondisk.tsv must have the pinned SHA-256; both lists
#                   must give their pinned fingerprints; its checkpoints.tsv must be the committed one (plan section
#                   3.3, Amendment 2); and its scan.jsonl gives every git log's SHA-256
#     DUKE_DIR      keep-list.txt.gz and manifest-all.tsv.gz of the Duke archive (SHA-256 pinned in input_lists.py)
#
# OUT_DIR/inputs.tar holds (paths as the machine sees them under $W/in):
#   code.tar.gz                  git archive of b992566 (battle-city env python, prefix code/): the template's venv
#   commits/<sha40>.tar.gz       each pinned commit a machine game uses: python/ env/ battle-city/ (python/ alone for
#                                code22's and code35's commits, whose servers come from the Duke archive)
#   commits/reask-<sha40>.tar.gz each re-ask's commit: python/ and the results folders its build step reads
#   logs/results/...             every git container (archive or loose log) that holds a listed log, at b992566
#   job/                         jobs/ and tools/ at TOOLS_COMMIT, data/ (the list, the code map, git_logs.tsv,
#                                duke_after.tsv, duke_extract.txt, expected_bundles.tsv), COMMIT.txt and
#                                inputs_manifest.sha256 (the SHA-256 of every other file here)
# and OUT_DIR/inputs.sha256 (for the user data) and OUT_DIR/inputs-files.sha256 (kept with the outputs).
# Never included: the laptop's files (the two games of another person stay on the laptop) and any link.
#
# Dry mode, for the laptop dry run only (plan section 8, step 2): A2_DRY_GAMES=<a .tsv with where, source, member>
# limits the commits and the git containers to those games and adds data/dry_games.tsv and data/dry_list.tsv (the list
# cut to them); TOOLS_COMMIT may then be WORKTREE (jobs/ and tools/ copied from the working copy; COMMIT.txt says
# "dry-worktree-...", which a real run refuses); A2_DRY_DUKE_DIR names a folder whose duke_after.tsv, duke_extract.txt
# and dry_duke.env (a small fake Duke archive's) replace the real ones in data/.
set -euo pipefail
REPO=$1; CHAIN=$3; DUKE=$4; OUT=$5; DRY_GAMES=${A2_DRY_GAMES:-}; DRY_DUKE=${A2_DRY_DUKE_DIR:-}
if [ -n "$DRY_GAMES" ] && [ "$2" = WORKTREE ]; then TC=WORKTREE; else TC=$(git -C "$1" rev-parse --verify "$2^{commit}"); fi
[ -z "$DRY_DUKE" ] || [ -n "$DRY_GAMES" ] || { echo "A2_DRY_DUKE_DIR only in dry mode"; exit 1; }
A2=results/2026-12-08-replay-second-machine
CUR=b992566ac56dff8ac8d3f732d656eb6afb7b6544
LIST_SHA=d0ef5baea1533da031c3b6ff03b71b04148749e73ff340d3924db346efca6e52   # plan section 3.3 and Amendment 4, the committed list
ONDISK_SHA=3de18b963ec7b36a318da9bc71340637ee885726df07081b781bf8eceb4a2d4a # the list with the names as on disk
FP_LIST=0b7c4088594649cf93b263d70acf6e3090d54c2e8fd9db508242b944eb0eaeab    # fingerprint of the committed list
FP_ONDISK=bab9dde7029b086a2dd41139bd59faba2b020aacbf443ad0daacde3f6b911d28  # fingerprint, names as on disk
N_LIST=10085   # lines of the list (Amendment 4: 10,015 + the 70 Duke logs listed by their path)
REASK_DIRS="2026-11-14-talk-test 2026-11-16-talk-probes 2026-11-16-listening-probes 2026-11-17-authorship-probes
  2026-11-17-content-probes 2026-11-17-luna-teams-talk"
ESB=$REPO/env/node_modules/.bin/esbuild
S=$OUT/stage; X=$OUT/check
rm -rf "$S" "$X" && mkdir -p "$S/commits" "$S/logs" "$S/job/tools" "$S/job/data" "$X"
g() { git -C "$REPO" "$@"; }

# 0. The list: the committed file, with the pinned SHA-256, equal to the chain's re-run
LC=$TC; [ "$TC" = WORKTREE ] && LC=HEAD   # dry mode: the committed list and code map
g show "$LC:$A2/game_list.tsv" > "$S/job/data/game_list.tsv"
g show "$LC:$A2/code_map.tsv" > "$S/job/data/code_map.tsv"
[ "$(sha256sum "$S/job/data/game_list.tsv" | cut -d' ' -f1)" = "$LIST_SHA" ] || { echo "game_list.tsv is not the pinned list"; exit 1; }
cmp -s "$S/job/data/game_list.tsv" "$CHAIN/game_list.tsv" || { echo "the chain's re-run gave another list"; exit 1; }
# Plan section 3.3: both fingerprints again before run 1. The fingerprint is the SHA-256 of the sorted lines
# where<TAB>source<TAB>member<TAB>sha256-or-bytes, joined by newlines with a final newline (build_list.py).
fingerprint() {
  python3 -I -c 'import hashlib, sys
rows = open(sys.argv[1], encoding="utf-8").read().splitlines()[1:]
lines = sorted("\t".join(r.split("\t")[:4]) for r in rows)
print(hashlib.sha256(("\n".join(lines) + "\n").encode()).hexdigest(), len(lines))' "$1"
}
[ "$(sha256sum "$CHAIN/game_list_ondisk.tsv" | cut -d' ' -f1)" = "$ONDISK_SHA" ] || { echo "the chain's on-disk list is not the pinned one"; exit 1; }
[ "$(fingerprint "$CHAIN/game_list_ondisk.tsv")" = "$FP_ONDISK $N_LIST" ] || { echo "the on-disk list's fingerprint is not ${FP_ONDISK:0:8}..."; exit 1; }
[ "$(fingerprint "$S/job/data/game_list.tsv")" = "$FP_LIST $N_LIST" ] || { echo "the committed list's fingerprint is not ${FP_LIST:0:8}..."; exit 1; }
g show "$LC:$A2/checkpoints.tsv" | cmp -s - "$CHAIN/checkpoints.tsv" || { echo "the chain's checkpoints.tsv is not the committed one"; exit 1; }
echo "list: committed file and fingerprint as pinned, the chain's re-run equal; on-disk list and fingerprint as pinned; checkpoints.tsv equal"

# 1. The job: jobs/ and tools/ at TOOLS_COMMIT (the working copy in dry mode with WORKTREE)
# Only what the machine runs: the job scripts and the fixed sample (build_inputs_a2.sh and laptop_part.sh stay on the
# laptop).
MACHINE_JOBS="job_lib.sh job_run1.sh job_run2.sh job_run3.sh sample_run1.tsv"
if [ "$TC" = WORKTREE ]; then
  for f in $MACHINE_JOBS; do cp -p "$REPO/$A2/jobs/$f" "$S/job/"; done; cp -p "$REPO/$A2/tools/"*.py "$S/job/tools/"
  echo "dry-worktree-$(g rev-parse HEAD)" > "$S/job/COMMIT.txt"
else
  g archive --format=tar "$TC" -- "$A2/jobs" "$A2/tools" | tar -x -C "$X"
  for f in $MACHINE_JOBS; do cp -p "$X/$A2/jobs/$f" "$S/job/"; done; cp -p "$X/$A2/tools/"*.py "$S/job/tools/"
  echo "$TC" > "$S/job/COMMIT.txt"
fi

# 2. The data files from pinned records
nice -n 10 python3 -I "$S/job/tools/input_lists.py" "$S/job/data/game_list.tsv" "$CHAIN" "$DUKE" "$S/job/data"
if [ -n "$DRY_DUKE" ]; then cp "$DRY_DUKE/duke_after.tsv" "$DRY_DUKE/duke_extract.txt" "$DRY_DUKE/dry_duke.env" "$S/job/data/"; fi

# 3. Which commits the machine needs (from the list and the code map), and the git containers of the listed logs
python3 -I - "$S/job/tools" "$S/job/data" "$X" "$DRY_GAMES" <<'EOF'
import shutil, sys
sys.path.insert(0, sys.argv[1])
import a2common as A
lst, cmap = A.read_tsv(sys.argv[2] + "/game_list.tsv"), A.read_tsv(sys.argv[2] + "/code_map.tsv")
if sys.argv[4]:   # dry mode: only the named games
    keep = {A.gid(r) for r in A.read_tsv(sys.argv[4])}
    head = open(sys.argv[2] + "/game_list.tsv").readline()
    lst = [r for r in lst if A.gid(r) in keep]
    if len(lst) != len(keep) or any(r["where"] == "laptop" for r in lst):
        raise SystemExit("dry mode: a named game is not in the list, or is a laptop file")
    shutil.copy(sys.argv[4], sys.argv[2] + "/dry_games.tsv")
    with open(sys.argv[2] + "/dry_list.tsv", "w") as f:
        f.write(head + "".join("\t".join(r[k] for k in head.rstrip("\n").split("\t")) + "\n" for r in lst))
need = {}
for r in lst:
    if r["where"] == "laptop":
        continue
    for role, cid in A.codes_for(r, cmap):
        if cid.startswith("git:"):
            sha = next(cm["code"] for cm in cmap if cm["code"].startswith(cid[4:16]))
            k = "python" if "+duke:" in cid else "full"
            need[sha] = "full" if need.get(sha) == "full" else k
open(sys.argv[3] + "/commits.txt", "w").write("".join(f"{s} {k}\n" for s, k in sorted(need.items())))
open(sys.argv[3] + "/reask.txt", "w").write("".join(cm["code"] + "\n" for cm in cmap if cm["role"] == "reask"))
open(sys.argv[3] + "/containers.txt", "w").write("".join(sorted({r["source"] + "\n" for r in lst if r["where"] == "git"})))
print(f"commits {len(need)}, re-ask commits {sum(cm['role'] == 'reask' for cm in cmap)}")
EOF

# 4. code.tar.gz, the commits and the re-ask commits
g archive --format=tar --prefix=code/ "$CUR" -- battle-city env python | gzip -n -9 > "$S/code.tar.gz"
while read -r sha kind; do
  if [ "$kind" = full ]; then paths="python env battle-city"; else paths="python"; fi
  # shellcheck disable=SC2086
  g archive --format=tar "$sha" -- $paths | gzip -n -9 > "$S/commits/$sha.tar.gz"
done < "$X/commits.txt"
while read -r sha; do
  paths="python"
  for d in $REASK_DIRS; do g cat-file -e "$sha:results/$d" 2>/dev/null && paths="$paths results/$d"; done
  # shellcheck disable=SC2086
  g archive --format=tar "$sha" -- $paths | gzip -n -9 > "$S/commits/reask-$sha.tar.gz"
done < "$X/reask.txt"

# 5. The listed git logs' containers, as they are at b992566
CONTAINERS=(); while IFS= read -r c; do CONTAINERS+=("$c"); done < "$X/containers.txt"   # one call: one tar stream
g archive --format=tar "$CUR" -- "${CONTAINERS[@]}" | tar -x -C "$S/logs"
[ "$(find "$S/logs" -type f | wc -l | tr -d ' ')" = "$(wc -l < "$X/containers.txt" | tr -d ' ')" ] || { echo "containers missing"; exit 1; }

# 6. The engine bundle of every commit built here, with the repo's locked esbuild, in the machine's folder layout
#    (env/ beside battle-city/), so the machine's builds must come out byte for byte the same (code_check.py)
[ "$("$ESB" --version)" = 0.25.12 ] || { echo "esbuild is not 0.25.12"; exit 1; }
printf 'commit\tserver_sha256\n' > "$S/job/data/expected_bundles.tsv"
for sha in $(awk '$2 == "full" { print $1 }' "$X/commits.txt") d4f2c3bfd88998f314c1c23178904355cd1368bf; do
  rm -rf "$X/b" && mkdir -p "$X/b"
  g archive --format=tar "$sha" -- env battle-city | tar -x -C "$X/b"
  (cd "$X/b/env" && "$ESB" src/server.ts --bundle --platform=node --format=esm --target=node18 \
     --outfile=dist/server.mjs --log-level=warning)
  printf '%s\t%s\n' "$sha" "$(sha256sum "$X/b/env/dist/server.mjs" | cut -d' ' -f1)" >> "$S/job/data/expected_bundles.tsv"
done
rm -rf "$X/b"

# 7. No link, nothing of the laptop's: checked, not assumed
if grep -rlE 'X-Am[z]-|amazonaws\.co[m]/|[?&]Signatur[e]=' "$S/job"; then echo "a link-like string is in the job"; exit 1; fi
if grep -E '_human-' "$S/job/data/game_list.tsv" | grep -vq '_human-withheld_'; then echo "a name is not withheld"; exit 1; fi
if find "$S/logs" -type f | grep -vq "^$S/logs/results/"; then echo "a log from outside results/"; exit 1; fi

# 8. The manifest, inputs.tar and its SHA-256
chmod -R u=rwX,go=rX "$S"
(cd "$S" && find . -type f ! -name inputs_manifest.sha256 | LC_ALL=C sort | xargs sha256sum) > "$OUT/inputs-files.sha256"
cp "$OUT/inputs-files.sha256" "$S/job/inputs_manifest.sha256"
COPYFILE_DISABLE=1 tar --no-mac-metadata --no-xattrs --uid 0 --gid 0 --uname root --gname root -cf "$OUT/inputs.tar" -C "$S" .
sha256sum "$OUT/inputs.tar" | cut -d' ' -f1 > "$OUT/inputs.sha256"
rm -rf "$X"
echo "tools commit $TC"
echo "files $(wc -l < "$OUT/inputs-files.sha256" | tr -d ' '); inputs.tar $(wc -c < "$OUT/inputs.tar" | tr -d ' ') bytes, sha256 $(cat "$OUT/inputs.sha256")"
cat "$S/job/data/expected_bundles.tsv"
