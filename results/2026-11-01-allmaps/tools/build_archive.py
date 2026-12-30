"""Archive validated result sets into results/<date>/ in the repo: one .tar.xz of logs per sweep, the sweep
manifests, reports rebuilt from the archived logs, the validation output, and SHA256SUMS. Refuses to build if
any game failed validation or any Mac copy differs from the validated copy on the cluster."""
import hashlib, io, json, subprocess, sys, tarfile
from pathlib import Path

REPO = Path("${BCB_REPO}")
RUNS = REPO / "runs"
validation = json.loads(Path(sys.argv[1]).read_text())
dest = REPO / "results" / sys.argv[2]
labels = list(validation["sets"])

bad = [g for g in validation["games"] if g["problems"]]
if bad:
    sys.exit(f"refusing: {len(bad)} games failed validation, e.g. {bad[0]['log']}: {bad[0]['problems'][:2]}")
sha = lambda p: hashlib.sha256(p.read_bytes()).hexdigest()
expected = {g["log"]: g["sha256"] for g in validation["games"]}
for log, digest in expected.items():
    if sha(RUNS / log) != digest:
        sys.exit(f"refusing: the Mac copy of {log} differs from the validated copy")

(dest / "logs").mkdir(parents=True, exist_ok=True)
(dest / "sweeps").mkdir(exist_ok=True)
(dest / "reports").mkdir(exist_ok=True)
for label in labels:
    manifest = RUNS / "sweeps" / f"{label}.json"
    (dest / "sweeps" / manifest.name).write_bytes(manifest.read_bytes())
    if label.endswith("-final"):
        continue  # its logs are in the sweeps it was built from
    logs = sorted({g["log"] for g in json.loads(manifest.read_text())["games"]})
    with tarfile.open(dest / "logs" / f"{label}.tar.xz", "w:xz", preset=9) as tar:
        for log in logs:
            tar.add(RUNS / log, arcname=log)
# Reports are rebuilt from the archived logs, so they match what is stored.
py = str(REPO / ".venv" / "bin" / "python")
for label in labels:
    text = subprocess.run([py, "-m", "battle_city_bench.llm.sweep", "--report", label, "--out", str(RUNS)],
                          cwd=REPO / "python", capture_output=True, text=True, check=True).stdout
    (dest / "reports" / f"{label}.txt").write_text(text)
(dest / "validation.json").write_text(json.dumps(validation, indent=1))
lines = [f"{g['sha256']}  logs/{g['log']}" for g in sorted(validation["games"], key=lambda g: g["log"])]
lines = sorted(set(lines))
for p in sorted(dest.rglob("*")):
    if p.is_file() and p.name != "SHA256SUMS":
        lines.append(f"{sha(p)}  {p.relative_to(dest)}")
(dest / "SHA256SUMS").write_text("\n".join(lines) + "\n")
size = sum(p.stat().st_size for p in dest.rglob("*") if p.is_file())
print(f"archived {len(labels)} sets, {len(expected)} logs, {size / 1e6:.1f} MB in {dest.relative_to(REPO)}")
