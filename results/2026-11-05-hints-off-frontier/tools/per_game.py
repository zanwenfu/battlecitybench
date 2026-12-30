"""One line per no-hints game of the frontier models, from the archived logs, in the format of
results/2026-11-04-hints-off/per-game/hints-off.jsonl (so its compare.py reads both).

Run from the repo root: python results/2026-11-05-hints-off-frontier/tools/per_game.py LOGS.tar.xz OUT.jsonl"""
import json
import re
import sys
import tarfile
from pathlib import Path

NAME = re.compile(r"_nf-[a-z]+-(opus|sol)(?:-b)?_.*_stage(\d+)_seed(\d+)\.jsonl$")


def main() -> None:
    rows = []
    with tarfile.open(sys.argv[1]) as tar:
        for m in tar.getmembers():
            name = Path(m.name).name
            hit = NAME.search(name)
            if not m.isfile() or name.startswith("._") or not hit:
                continue
            recs = [json.loads(line) for line in tar.extractfile(m).read().decode().splitlines() if line.strip()]
            config, s = recs[0], recs[-1]
            assert config["type"] == "config" and config.get("prompt_version") == "1.2-nohints", name
            assert s["type"] == "summary" and s["result"] in ("won", "eagle", "dead", "timeout"), (name, s.get("result"))
            rows.append({"model": hit.group(1), "stage": int(hit.group(2)), "seed": int(hit.group(3)), "result": s["result"],
                         "kills": sum(s["kills"].values()), "lives_lost": s["deaths"], "score": s["score"],
                         "game_seconds": s["game_seconds"], "turns": s["turns"], "invalid": s["invalid_replies"],
                         "cost_usd": s["total_cost_usd"], "log": name})
    rows.sort(key=lambda r: (r["model"], r["stage"], r["seed"]))
    keys = [(r["model"], r["stage"], r["seed"]) for r in rows]
    assert len(keys) == len(set(keys)), "a game appears twice"
    Path(sys.argv[2]).write_text("".join(json.dumps(r) + "\n" for r in rows))
    print(f"{len(rows)} games: " + ", ".join(f"{m} {sum(r['model'] == m for r in rows)}" for m in ("opus", "sol")))


if __name__ == "__main__":
    main()
