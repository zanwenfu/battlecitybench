"""Unpack the duel round robin's logs from the archives into one folder (not runs/), skipping macOS "._" files.
Usage, from the repository root: python results/2026-11-04-duel-diagnosis/tools/unpack.py OUTDIR"""
import sys
import tarfile
from pathlib import Path

ARCHIVES = ["results/2026-11-04-duel-35-maps/logs/duel-cheap-27-maps.tar.xz",
            "results/2026-11-04-duel-35-maps/logs/duel-jev-reruns.tar.xz",
            "results/2026-11-04-duel-35-maps/logs/duel-opus.tar.xz",
            "results/2026-11-04-duel-35-maps/logs/duel-sol.tar.xz",
            "results/2026-11-03-versus/logs/duel-versus-4-mirrored.tar.xz",
            "results/2026-11-04-duel-cut8/logs/duel-cut8.tar.xz"]

out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)
n = 0
for archive in ARCHIVES:
    with tarfile.open(archive) as tar:
        for m in tar.getmembers():
            name = Path(m.name).name
            if m.isfile() and name.endswith(".jsonl") and not name.startswith("._"):
                (out / name).write_bytes(tar.extractfile(m).read())
                n += 1
print(n, "logs unpacked to", out)
