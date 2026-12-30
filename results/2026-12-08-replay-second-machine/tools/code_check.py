"""The code check (plan section 4), in every run, before any replay. Every code a machine game uses is checked against
what the records say it must be, and the SHA-256 of its Python package files and its server is written down:

- a Duke folder: the text of its COMMIT file where it has one, its server's size, and the first 16 hex digits of the
  server's SHA-256 where a job log printed them (the values below are plan section 4's, checked against code_map.tsv;
  code36's COMMIT text is Amendment 3's);
- a git commit built here: its server must equal the laptop's build of the same commit (expected_bundles.tsv), so the
  bundle is byte-identical on Intel, on Arm and on the laptop (Amendment 1);
- every code: its battle_city_bench package holds env.py and llm/replay.py, and its server exists;
- (Amendment 2) every server's real path, after any link, is printed, and it must lie inside the machine's work
  folder: a link still pointing at a Duke path (setup_duke points those at the unpacked copy) stops the run here.
The table in code_check.md shows, for each Duke folder with a COMMIT file, the text the machine found (Amendment 3).

    python3 -I code_check.py LIST CODEMAP WORK EXPECTED_BUNDLES.tsv OUTDIR
Writes OUTDIR/code_hashes.tsv and OUTDIR/code_check.md. Exit 1 on any mismatch: the run stops before any replay.
"""
import os, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import a2common as A  # noqa: E402

S259, S4596 = 259713, "4596c5aca704455d"
DUKE = {  # plan section 4 (code36's COMMIT text: Amendment 3)
    "code22": {"bytes": 240373}, "code35": {"bytes": 256083, "sha16": "108c9872353cac3b"},
    # Amendment 3: code36's COMMIT file holds the branch commit 01fb61e, which master merged as a05279c with the same
    # python/, env/ and battle-city/ (results/2026-11-08-new-rules-2: cluster/still.sbatch lines 10-11 and 52, the
    # job's log in logs/still-results.tar.xz, README line 158). The 8 Dec text expected a05279c; run 1 stopped on it.
    "code36": {"commit": ("01fb61e",), "bytes": S259, "sha16": S4596},
    "code37": {"commit": ("1902d15",), "bytes": S259, "sha16": S4596},
    "code38": {"commit": ("6239dca", "a7f85e0"), "bytes": S259, "sha16": S4596},
    "code42": {"commit": ("2e93407",), "bytes": S259, "sha16": S4596},
    **{f: {"bytes": S259} for f in ("moments-2026-11-11", "model-vs-script-2026-11-14", "talk-2026-11-14",
                                    "positive-control-2026-11-15", "joint-2026-11-17", "luna-2026-11-17")},
}


def main(argv):
    lst, cmap, work, exp_p, out = A.read_tsv(argv[0]), A.read_tsv(argv[1]), argv[2], argv[3], argv[4]
    work_real = os.path.realpath(work)
    os.makedirs(out, exist_ok=True)
    expected = {r["commit"]: r["server_sha256"] for r in A.read_tsv(exp_p)}
    problems = []

    # The table above must say what code_map.tsv says (sizes, hash prefixes, COMMIT texts), or this tool is wrong.
    for cm in cmap:
        folder = cm["server"].split("/")[0]
        text = cm["must_find_before_pass_1"]
        if folder in DUKE and text and not text.startswith("as the row above"):
            e = DUKE[folder]
            size = re.search(r"server (\d+) bytes", text)
            if (not size or int(size.group(1)) != e["bytes"]
                    or set(re.findall(r"SHA-256 ([0-9a-f]{16})", text)) != ({e["sha16"]} if "sha16" in e else set())
                    or set(re.findall(r"'([0-9a-f]{7})'", text)) != set(e.get("commit", ()))):
                problems.append(f"code_map.tsv and this tool disagree for {folder}: {text}")

    machine = sorted({cid for r in lst if r["where"] != "laptop" for _, cid in A.codes_for(r, cmap)})
    sha12_to_40 = {cm["code"][:12]: cm["code"] for cm in cmap if cm["code_kind"] != "duke-folder"}
    hashes, table = [], []
    for cid in machine:
        py, server = A.code_paths(cid, work)
        pkg = Path(py, "battle_city_bench")
        files = sorted(p for p in pkg.rglob("*") if p.is_file() and "__pycache__" not in p.parts) if pkg.is_dir() else []
        for p in files:
            hashes.append((cid, str(p.relative_to(Path(py).parent)), p.stat().st_size, A.sha256_file(p)))
        for need in ("env.py", "llm/replay.py"):
            if not (pkg / need).is_file():
                problems.append(f"{cid}: battle_city_bench/{need} is missing")
        real = os.path.realpath(server)
        inside = real.startswith(work_real + os.sep)
        shown = os.path.relpath(real, work_real) if inside else real
        print(f"{cid}: server {os.path.relpath(server, work)} is {shown}" + ("" if inside else " (outside the work folder)"))
        if not os.path.isfile(server):
            links = [str(q) for q in [Path(server), *Path(server).parents] if q.is_symlink()]
            problems.append(f"{cid}: no server at {server} (real path {real}; links on the way: "
                            f"{[(os.path.relpath(q, work), os.readlink(q)) for q in links] or 'none'})")
            table.append((cid, "-", "-", "MISSING", shown))
            continue
        if not inside:
            problems.append(f"{cid}: the server's real path {real} is outside the work folder")
        s_bytes, s_sha = os.path.getsize(server), A.sha256_file(server)
        hashes.append((cid, "server.mjs (" + os.path.relpath(real, work_real) + ")", s_bytes, s_sha))
        want, found = [], f"{s_bytes} bytes, {s_sha[:16]}..."
        duke = cid.split("duke:")[1] if "duke:" in cid else None
        if duke:
            e = DUKE[duke]
            want.append(f"{e['bytes']} bytes" + (f", {e['sha16']}..." if "sha16" in e else ""))
            if s_bytes != e["bytes"] or ("sha16" in e and not s_sha.startswith(e["sha16"])):
                problems.append(f"{cid}: server {s_bytes} bytes {s_sha[:16]}, expected {want[-1]}")
            if "commit" in e:
                cf = Path(work, "duke", duke, "COMMIT")
                got = cf.read_text().strip() if cf.is_file() else None
                want.append("COMMIT " + " or ".join(e["commit"]))
                found += "; COMMIT " + (got if got is not None else "(no file)")
                if got not in e["commit"]:
                    problems.append(f"{cid}: COMMIT file says {got!r}, expected {' or '.join(e['commit'])}")
        else:
            sha40 = sha12_to_40[cid[4:16]]
            want.append("the laptop's build " + expected.get(sha40, "(none)")[:16] + "...")
            if expected.get(sha40) != s_sha:
                problems.append(f"{cid}: server {s_sha[:16]}..., the laptop's build of {sha40[:12]} is {expected.get(sha40, 'none')[:16]}")
        table.append((cid, found, "; ".join(want), f"{len(files)} files", shown))

    with open(os.path.join(out, "code_hashes.tsv"), "w") as f:
        f.write("code\tfile\tbytes\tsha256\n")
        for h in hashes:
            f.write("\t".join(map(str, h)) + "\n")
    L = ["# Code check (plan section 4)", "", "| Code | Found | Must be | Python package | Server's real path |",
         "|---|---|---|---|---|"]
    L += [f"| {a} | {b} | {c} | {d} | {e} |" for a, b, c, d, e in table]
    L += ["", f"**{'PASS: every code is what the records say.' if not problems else 'STOP: ' + str(len(problems)) + ' mismatches (below). No replay starts.'}**", ""]
    L += [f"- {p}" for p in problems]
    Path(out, "code_check.md").write_text("\n".join(L) + "\n")
    print("\n".join(L[-len(problems) - 2:]))
    # the last line is the one the console shows for this step
    print(f"code check: {len(machine)} codes, {'PASS' if not problems else 'STOP: ' + str(len(problems)) + ' mismatches'}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
