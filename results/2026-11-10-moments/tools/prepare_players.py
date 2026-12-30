"""Any player's saved games, made ready for the moment tools (free; no model; exploratory, 11 Nov 2026).

    python -I results/2026-11-10-moments/tools/prepare_players.py WORKERS LOGROOT TABLEDIR NAME=LABEL[,LABEL...] ...

For each NAME: the games of the given sweeps (in order, a later sweep's game replacing an earlier one's; only
validated logs; stopped games skipped; base games only: maps 1-35, variations 6-8, turn mode), written out of the
results folders' log archives to LOGROOT/NAME/; then each game replayed exactly with the prompt-v1.2 turn text rebuilt
at every turn, hints included (search_turns.game_job, force_assist=True), as the turn table TABLEDIR/turns_NAME.jsonl.gz.
Used for the scripted baselines (results/2026-11-04-baselines, results/2026-11-02-baselines).
"""
import gzip
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from hintsoff import ROOT, logs_by_folder  # noqa: E402
from search_turns import game_job  # noqa: E402


def main(workers, logroot, tabledir, specs):
    import tarfile
    manifests, folder_of = {}, {}
    for p in sorted((ROOT / "results").glob("*/sweeps/*.json")):
        if p.name.startswith("._"):
            continue
        manifests[p.stem], folder_of[p.stem] = json.loads(p.read_text()), p.parts[-3]
    validated = set()
    for v in (ROOT / "results").glob("*/validation.json"):
        validated |= {g["log"] for g in json.loads(v.read_text())["games"] if not g["problems"]}
    where = logs_by_folder()
    for spec in specs:
        name, labels = spec.split("=", 1)
        chosen = {}
        for label in labels.split(","):
            for g in manifests[label]["games"]:
                key = (int(g["stage"]), int(g["seed"]))
                if not (1 <= key[0] <= 35 and 6 <= key[1] <= 8):
                    continue
                assert g["log"] in validated, g["log"]
                own = where.get(folder_of[label], {})
                arch, member = own[g["log"]] if g["log"] in own else next(f[g["log"]] for f in where.values() if g["log"] in f)
                with tarfile.open(arch) as tar:
                    text = tar.extractfile(member).read().decode()
                lines = text.strip().splitlines()
                if json.loads(lines[-1]).get("result") == "stopped" or json.loads(lines[0]).get("mode") != "turn":
                    continue
                chosen[key] = (g["log"], text)
        d = Path(logroot) / name
        d.mkdir(parents=True, exist_ok=True)
        for log, text in chosen.values():
            (d / log).write_text(text)
        paths = sorted(d.glob("*.jsonl"))
        Path(tabledir).mkdir(parents=True, exist_ok=True)
        n = 0
        with ProcessPoolExecutor(max_workers=workers) as pool, gzip.open(Path(tabledir) / f"turns_{name}.jsonl.gz", "wt") as out:
            for head, rows in pool.map(partial(game_job, force_assist=True), paths):
                head["player"] = name
                out.write(json.dumps(head) + "\n")
                for row in rows:
                    out.write(json.dumps(row, separators=(",", ":")) + "\n")
                    n += 1
        print(name, len(paths), "games,", n, "answers", flush=True)


if __name__ == "__main__":
    main(int(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4:])
