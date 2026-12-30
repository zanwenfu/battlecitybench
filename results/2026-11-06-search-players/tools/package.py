"""Packs a finished set of search games the way every archived set is packed, so the table builder and the replay check read them. No model and no key.
Usage: package.py WORK_DIR OUT_DIR COMMIT LABEL:ARCHIVE_NAME... (each LABEL has WORK_DIR/LABEL.jsonl, WORK_DIR/LABEL-plans.jsonl and the logs in WORK_DIR/runs-LABEL)
Writes OUT_DIR/logs/ARCHIVE_NAME.tar.xz, per-game/ARCHIVE_NAME.jsonl, plans/ARCHIVE_NAME.jsonl.xz, sweeps/ARCHIVE_NAME.json and validation.json."""
import hashlib, json, lzma, subprocess, sys
from pathlib import Path

work, out, commit = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
for d in ("logs", "per-game", "plans", "sweeps"):
    (out / d).mkdir(parents=True, exist_ok=True)
checked, sets = [], []
for item in sys.argv[4:]:
    label, _, name = item.partition(":")
    rows = [json.loads(line) for line in (work / f"{label}.jsonl").read_text().splitlines() if line.strip()]
    plans = [json.loads(line) for line in (work / f"{label}-plans.jsonl").read_text().splitlines() if line.strip()]
    runs = work / f"runs-{label}"
    assert len(rows) == len(plans) == len(list(runs.glob("*.jsonl"))), label
    settings = plans[0]["settings"]
    assert all(p["settings"] == settings for p in plans), label
    assert all(r["as_predicted"] and not r["problems"] for r in rows), label
    subprocess.run(["tar", "-cJf", str(out / "logs" / f"{name}.tar.xz"), "-C", str(runs), *sorted(p.name for p in runs.glob("*.jsonl"))], check=True)
    (out / "per-game" / f"{name}.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    (out / "plans" / f"{name}.jsonl.xz").write_bytes(lzma.compress("".join(json.dumps(p) + "\n" for p in plans).encode()))
    (out / "sweeps" / f"{name}.json").write_text(json.dumps({"label": name, "commit": commit, "games": [{"stage": r["stage"], "seed": r["seed"], "log": r["log"]} for r in rows], "settings": settings,
                                                            "note": "A search player, no model and no key (results/2026-11-06-search-players)."}, indent=1))
    sets.append(name)
    for r in rows:
        checked.append({"label": name, "log": r["log"], "stage": r["stage"], "seed": r["seed"], "result": r["result"], "turns": r["turns"], "sha256": hashlib.sha256((runs / r["log"]).read_bytes()).hexdigest(), "problems": []})
(out / "validation.json").write_text(json.dumps({"commit": commit, "sets": sets, "games": checked, "problems": 0}, indent=1))
print(f"{len(checked)} games in {len(sets)} sets packed")
