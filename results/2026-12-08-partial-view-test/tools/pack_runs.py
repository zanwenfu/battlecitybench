"""Pack runs/ into outputs/test_runs.tar.xz and check every member byte for byte against runs/ (task step 6). runs/ is
kept. Paced for the shared laptop: the tar stream (uncompressed, in the scratch folder) is cut into pieces and each is
compressed by its own `nice -n 10 xz` (each piece well under 2 minutes, a load and memory check before each, a 15 s
pause between). The .xz pieces are joined into one file of concatenated xz streams, which xz, tar and Python's tarfile
read as one archive. Then the archive is read back member by member and compared with runs/.

usage: python3 -I -B pack_runs.py SCRATCH_DIR
"""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import tarfile
import time
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import paced  # noqa: E402

TEST = Path("${BCB_REPO}/results/2026-12-08-partial-view-test")
RUNS = TEST / "runs"
ARCHIVE = TEST / "outputs/test_runs.tar.xz"
PIECE = 96 * 1024 * 1024


def main() -> int:
    scratch = Path(sys.argv[1])
    scratch.mkdir(parents=True, exist_ok=True)
    names = sorted(p.name for p in RUNS.glob("*.jsonl"))
    tar_path = scratch / "test_runs.tar"
    t0 = time.time()
    with tarfile.open(tar_path, "w", format=tarfile.PAX_FORMAT) as tar:
        for n in names:
            tar.add(RUNS / n, arcname=f"runs/{n}")
    print(f"{paced.now_et()}: tar of {len(names)} logs, {tar_path.stat().st_size} bytes, {time.time() - t0:.1f} s", flush=True)
    pieces = []
    with tar_path.open("rb") as f:
        k = 0
        while chunk := f.read(PIECE):
            piece = scratch / f"piece{k:03d}"
            piece.write_bytes(chunk)
            pieces.append(piece)
            k += 1
    xz_log = []
    for i, piece in enumerate(pieces):
        load1, free = paced.wait_for_room()
        t0, start = time.time(), paced.now_et()
        subprocess.run(["nice", "-n", "10", "xz", "-6", "-T2", "-f", str(piece)], check=True)
        wall = time.time() - t0
        xz_log.append({"piece": i, "start": start, "wall_s": round(wall, 1), "load1_before": load1,
                       "memory_free_pct_before": free})
        print(f"{paced.now_et()}: piece {i + 1} of {len(pieces)} compressed in {wall:.1f} s", flush=True)
        if i + 1 < len(pieces):
            time.sleep(15)
    with ARCHIVE.open("wb") as out:
        for piece in pieces:
            xzp = piece.with_name(piece.name + ".xz")
            out.write(xzp.read_bytes())
            xzp.unlink()
    tar_path.unlink()
    # Check: every member byte for byte against runs/, and nothing missing or extra.
    load1, free = paced.wait_for_room()
    t0 = time.time()
    seen, bad = set(), []
    with tarfile.open(ARCHIVE, "r:xz") as tar:
        for m in tar:
            name = m.name.removeprefix("runs/")
            data = tar.extractfile(m).read()
            if data != (RUNS / name).read_bytes():
                bad.append(name)
            seen.add(name)
    check = {"archive": str(ARCHIVE), "bytes": ARCHIVE.stat().st_size,
             "sha256": hashlib.sha256(ARCHIVE.read_bytes()).hexdigest(), "logs_in_runs": len(names),
             "members": len(seen), "members_differing": bad, "missing_from_archive": sorted(set(names) - seen),
             "extra_in_archive": sorted(seen - set(names)), "check_wall_s": round(time.time() - t0, 1),
             "xz_pieces": xz_log, "checked": paced.now_et()}
    check["ok"] = not bad and seen == set(names)
    (TEST / "outputs/test_runs_check.json").write_text(json.dumps(check, indent=1) + "\n")
    print(json.dumps({k: v for k, v in check.items() if k != "xz_pieces"}, indent=1))
    return 0 if check["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
