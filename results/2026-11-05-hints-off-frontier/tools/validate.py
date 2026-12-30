"""Replay every game of a hint-study folder from its archived logs and write the folder's validation.json, in the format
results/paper/make_tables.py reads. Run from the repo root, with the engine built:
  python results/2026-11-05-hints-off-frontier/tools/validate.py results/2026-11-04-hints-off results/2026-11-05-hints-off-frontier"""
import hashlib
import json
import sys
import tarfile
import tempfile
from pathlib import Path

from battle_city_bench.llm.replay import verify_log


def main() -> None:
    for folder in map(Path, sys.argv[1:]):
        labels = {g["log"]: json.loads(p.read_text())["label"] for p in sorted((folder / "sweeps").glob("*.json"))
                  for g in json.loads(p.read_text())["games"]}
        commits = {json.loads(p.read_text())["label"]: json.loads(p.read_text())["commit"] for p in (folder / "sweeps").glob("*.json")}
        games = []
        with tempfile.TemporaryDirectory() as tmp:
            for archive in sorted((folder / "logs").glob("*.tar.xz")):
                with tarfile.open(archive) as tar:
                    tar.extractall(tmp, filter="data")
            for path in sorted(Path(tmp).glob("*.jsonl")):
                recs = [json.loads(line) for line in path.read_text().splitlines() if line.strip()]
                games.append({"label": labels[path.name], "log": path.name, "stage": int(recs[0]["stage"]), "seed": recs[0]["seed"],
                              "result": recs[-1]["result"], "turns": recs[-1]["turns"], "commit": commits[labels[path.name]],
                              "sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "bytes": path.stat().st_size,
                              "problems": [str(x) for x in verify_log(str(path))]})
        assert set(labels) == {g["log"] for g in games}, "the manifests and the archive list different games"
        (folder / "validation.json").write_text(json.dumps({"sets": sorted(commits), "games": games}, indent=1) + "\n")
        print(folder.name, len(games), "games replayed;", sum(bool(g["problems"]) for g in games), "with problems")


if __name__ == "__main__":
    main()
