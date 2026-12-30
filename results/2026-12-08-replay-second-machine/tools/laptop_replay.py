"""The laptop part of A2 (plan section 5.3), one batch per call, one process, run by jobs/laptop_part.sh.

    A2_CODE_PY=... BATTLE_CITY_SERVER=... python3 -I laptop_replay.py models REPO LIST OUT.jsonl TMPDIR SECONDS
    A2_CODE_PY=... BATTLE_CITY_SERVER=... python3 -I laptop_replay.py laptop4 RUNS LIST OUT.jsonl RUN ROLE
    python3 -I laptop_replay.py break-items RUNS LIST ITEMS.jsonl
    python3 -I laptop_replay.py name-check RUNS LIST PATH...

models: the 2,118 model games in git with the current code b992566 (with A2_DRY_GAMES set, the laptop dry run: only
the model games among the games that file names), read from the commit with `git show` (nothing is
unpacked: each log is written to one temporary file, replayed and deleted). It stops starting games after SECONDS and
exits 3 while games are left, so the driver can pause and check the laptop between batches; it resumes from OUT.
laptop4: the 4 laptop files of 10 Nov, read in place in runs/ (never written there), found by the list's SHA-256.
break-items: the first laptop file of each laptop family-kind pair, for break_check.py.
name-check (Amendment 2): the other person's name, read in memory from the runs/ file names, must occur in no file
of PATH (any case); only counts are printed.
Rows name another person's files only as the list does ("human-withheld"); every text field is passed through the
same rule. Free: no model, no key.
"""
import hashlib, io, json, os, re, subprocess, sys, tarfile, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import a2common as A  # noqa: E402

KEEP = ("where", "source", "member", "tier", "folder", "family", "kind")


def clean(x):
    """Another person's name never reaches a row, whatever field it might hide in."""
    if isinstance(x, str):
        return A.withheld(x)
    if isinstance(x, list):
        return [clean(v) for v in x]
    if isinstance(x, dict):
        return {k: clean(v) for k, v in x.items()}
    return x


def laptop_files(runs, lst):
    """(list row, path in runs/) for the 4 laptop files, each found by its listed SHA-256."""
    out = []
    for r in (r for r in lst if r["where"] == "laptop"):
        pat = re.escape(r["member"]).replace("human\\-withheld", "human-[^_]+").replace("human-withheld", "human-[^_]+")
        hits = [f for f in os.listdir(runs) if re.fullmatch(pat, f) and A.sha256_file(os.path.join(runs, f)) == r["sha256_or_bytes"]]
        if len(hits) != 1:
            raise SystemExit(f"{len(hits)} files in runs/ for {r['member']}")
        out.append((r, os.path.join(runs, hits[0])))
    return out


def row_for(r, data_path, code, role, run):
    from full_state import replay_one   # imported here: break-items needs no game code
    data = Path(data_path).read_bytes()
    cfg = A.first_record(data) or {}
    row = {k: r[k] for k in KEEP}
    row.update(role=role, code=code, run=run, log_sha256=hashlib.sha256(data).hexdigest(), bytes=len(data),
               kind_read=A.kind_of(cfg) if cfg else None)
    row["bytes_as_listed"] = row["log_sha256"] == r["sha256_or_bytes"]
    row["turns"], row["checkpoints_in_log"] = A.checkpoints(cfg, data) if cfg else (None, None)
    frames, conflicts = A.checkpoint_frames(cfg, data) if cfg else (None, None)   # real time only (criterion 3)
    if frames is not None:
        row["checkpoint_frames"], row["checkpoint_conflicts"] = frames, conflicts
    row.update(replay_one(data_path))
    return clean(row)


def models(repo, lst, out, tmp, seconds):
    done = {(json.loads(x)["source"], json.loads(x)["member"]) for x in open(out)} if os.path.exists(out) else set()
    todo = [r for r in lst if r["where"] == "git" and "/model/" in r["kind"] and (r["source"], r["member"]) not in done]
    if os.environ.get("A2_DRY_GAMES"):   # the laptop dry run only: the model games among the games it named
        keep = {A.gid(r) for r in A.read_tsv(os.environ["A2_DRY_GAMES"])}
        todo = [r for r in todo if A.gid(r) in keep]
    t0, n = time.time(), 0
    os.makedirs(tmp, exist_ok=True)
    tmpf = os.path.join(tmp, "game.jsonl")
    by_src = {}
    for r in todo:
        by_src.setdefault(r["source"], []).append(r)
    with open(out, "a") as f:
        for src, rows in by_src.items():
            if time.time() - t0 > seconds:
                break
            blob = subprocess.run(["git", "-C", repo, "show", f"{A.CURRENT}:{src}"], capture_output=True, check=True).stdout
            want = {r["member"]: r for r in rows}
            members = {}
            if src.endswith(A.ARCHIVES):
                with tarfile.open(fileobj=io.BytesIO(blob), mode="r:*") as tf:
                    for m in tf:
                        if m.name in want:
                            members[m.name] = tf.extractfile(m).read()
            else:
                members[""] = blob
            for name, r in want.items():
                if time.time() - t0 > seconds:
                    break
                Path(tmpf).write_bytes(members[name])
                f.write(json.dumps(row_for(r, tmpf, "git:" + A.CURRENT[:12], "current", "laptop")) + "\n")
                f.flush()
                n += 1
    if os.path.exists(tmpf):
        os.unlink(tmpf)
    left = len(todo) - n
    print(f"batch: {n} games in {time.time() - t0:.0f} s; {left} left", flush=True)
    return 3 if left else 0


def main():
    cmd = sys.argv[1]
    lst = A.read_tsv(sys.argv[3])
    if cmd == "models":
        sys.exit(models(sys.argv[2], lst, sys.argv[4], sys.argv[5], float(sys.argv[6])))
    if cmd == "laptop4":
        out, run, role = sys.argv[4], sys.argv[5], sys.argv[6]
        code = "git:" + (A.LAPTOP_D4F if role == "played" else A.CURRENT)[:12]
        with open(out, "a") as f:
            for r, path in laptop_files(sys.argv[2], lst):
                f.write(json.dumps(row_for(r, path, code, role, run)) + "\n")
        print(f"laptop files: 4 replayed ({run}, {role})")
    elif cmd == "break-items":
        first, with_turn = {}, {}   # as plan_pass.py breaks, with Amendment 2's first log with a turn
        for r, path in laptop_files(sys.argv[2], lst):
            data = Path(path).read_bytes()
            n = A.checkpoints(A.first_record(data) or {}, data)[0]
            pair, it = (r["family"], r["kind"]), dict(r, path=path, code="git:" + A.LAPTOP_D4F[:12])
            if pair not in first:
                first[pair] = (n, it)
            elif first[pair][0] == 0 and pair not in with_turn and n > 0:
                with_turn[pair] = it
        with open(sys.argv[4], "w") as f:
            for pair in first:
                for it in [first[pair][1]] + ([with_turn[pair]] if pair in with_turn else []):
                    f.write(json.dumps(it) + "\n")
        print(f"laptop family-kind pairs: {len(first)}; first log with no turn: "
              f"{sum(1 for n, _ in first.values() if n == 0)}, of which {len(with_turn)} also break a log with a turn")
    elif cmd == "name-check":
        sys.exit(name_check(sys.argv[2], lst, sys.argv[4:]))
    else:
        raise SystemExit(__doc__)


def name_check(runs, lst, paths):
    """Amendment 2: the other person's name, read in memory from the runs/ file names the list points to, must occur
    nowhere in PATHS (files, or folders read whole; .xz and .gz read decompressed), in any case, as it is or as JSON
    escapes it. Only counts are printed, never the name. Exit 1 if it occurs."""
    import gzip, lzma
    names = set()
    for _, path in laptop_files(runs, lst):
        m = re.search(r"_human-([^_]+)_", os.path.basename(path))
        if m:
            names.add(m.group(1))
    if not names:
        print("name check: no withheld name found among the laptop files (expected one)")
        return 1
    forms = {f.lower().encode() for n in names for f in (n, json.dumps(n)[1:-1])}
    files = []
    for p in paths:
        if os.path.isdir(p):
            files += sorted(os.path.join(d, f) for d, _, fs in os.walk(p) for f in fs)
        elif os.path.exists(p):
            files.append(p)
    def xz_bytes(f):
        """Every xz stream of the file, decompressed; zero padding after a stream is skipped (some of the repo's
        .tar.xz files end in padding, which lzma.open reports as a cut-off file)."""
        data, out = open(f, "rb").read(), []
        while data:
            dec = lzma.LZMADecompressor()
            out.append(dec.decompress(data))
            if not dec.eof:
                raise EOFError("an xz stream is cut off")
            data = dec.unused_data.lstrip(b"\0")
        return b"".join(out)

    hits = {}
    for f in files:
        try:
            if f.endswith(".xz"):
                data = xz_bytes(f).lower()
            else:
                with (gzip.open if f.endswith(".gz") else open)(f, "rb") as fh:
                    data = fh.read().lower()
        except (OSError, EOFError, lzma.LZMAError) as e:
            print(f"name check: cannot read {os.path.basename(f)} ({type(e).__name__}); counted as a match")
            hits[f] = 1
            continue
        n = sum(data.count(x) for x in forms)
        if n:
            hits[f] = n
    shown = sorted({A.withheld(os.path.basename(f)) for f in hits})
    for n in names:   # a file name holding the name is never shown either
        shown = [re.sub(re.escape(n), "withheld", s, flags=re.I) for s in shown]
    print(f"name check: {len(names)} name read in memory from runs/; {sum(hits.values())} matches in {len(hits)} of "
          f"{len(files)} files read" + (f": {shown[:10]}" if hits else ""))
    return 1 if hits else 0


if __name__ == "__main__":
    main()
