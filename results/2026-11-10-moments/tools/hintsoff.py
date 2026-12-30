"""Games played with the engine's hints off (prompt 1.2-nohints), made ready for the moment tools (free; no model;
exploratory, 11 Nov 2026).

    python -I results/2026-11-10-moments/tools/hintsoff.py WORKERS LOGROOT TABLEDIR     # repo root

1. Picks each model's hint-off games exactly as results/paper/make_tables.py does (the same sweeps in the same order, a
   later sweep's game replacing an earlier one's; only validated logs; stopped games skipped) and writes them, out of
   the results folders' log archives, to LOGROOT/<Player>-nh/.
2. Replays each game exactly and rebuilds, at every turn, the prompt-v1.2 turn text WITH the hints the player was not
   shown (search_turns.game_job with force_assist=True), as the turn table TABLEDIR/turns_<Player>-nh.jsonl.gz. The
   table's plan, answer and outcome are the player's own.
"""
import json
import sys
import tarfile
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from search_turns import game_job  # noqa: E402

NOHINTS = {"Opus": ("nf-a-opus", "nf-b-opus", "nf-b-opus-b", "q12-q-opus-nh", "q12-q-opus-nh2-v6", "q12-q-opus-nh2-v7",
                    "q12-q-opus-nh2-v8"),
           "Sol": ("nf-a-sol", "nf-b-sol", "nf-b-sol-b", "q12-q-sol-nh"),
           "Luna": ("nh-s-luna", "nh-c-luna", "nh-c-luna-b", "nh-d-luna"),
           "Haiku": ("nh-s-haiku", "nh-c-haiku", "nh-c-haiku-b", "nh-d-haiku"),
           "Sonnet": ("q12-s-sonnet-nh", "q12-r-sonnet-nh-a", "q12-r-sonnet-nh-b", "fin-s-sonnet-nh", "fin-r-sonnet-nh-a",
                      "fin-r-sonnet-nh-b"),
           "GLM": ("q12-s-glm-nh", "q12-r-glm-nh-a", "q12-r-glm-nh-b"),
           "Jev": ("q12-s-jev-nh", "q12-r-jev-nh-a", "q12-r-jev-nh-b", "fin-s-jev-nh", "fin-r-jev-nh-a", "fin-r-jev-nh-b")}


def logs_by_folder():
    out = {}
    for archive in sorted(a for a in (ROOT / "results").glob("*/logs/*.tar.xz") if not a.name.startswith("._")):
        with tarfile.open(archive) as tar:
            for m in tar.getmembers():
                if m.name.endswith(".jsonl") and not m.name.rsplit("/", 1)[-1].startswith("._"):
                    out.setdefault(archive.parts[-3], {})[m.name.rsplit("/", 1)[-1]] = (archive, m.name)
    return out


def main(workers, logroot, tabledir):
    manifests, folder_of = {}, {}
    for p in sorted((ROOT / "results").glob("*/sweeps/*.json")):
        if p.name.startswith("._"):  # macOS metadata files a copy can leave behind
            continue
        manifests[p.stem], folder_of[p.stem] = json.loads(p.read_text()), p.parts[-3]
    validated = set()
    for v in (ROOT / "results").glob("*/validation.json"):
        validated |= {g["log"] for g in json.loads(v.read_text())["games"] if not g["problems"]}
    where = logs_by_folder()
    for player, labels in NOHINTS.items():
        chosen = {}
        for label in labels:
            for g in manifests[label]["games"]:
                assert g["log"] in validated, g["log"]
                own = where.get(folder_of[label], {})
                arch, member = own[g["log"]] if g["log"] in own else next(f[g["log"]] for f in where.values() if g["log"] in f)
                with tarfile.open(arch) as tar:
                    text = tar.extractfile(member).read().decode()
                if json.loads(text.strip().splitlines()[-1]).get("result") == "stopped":
                    continue
                chosen[(int(g["stage"]), int(g["seed"]))] = (g["log"], text)
        d = Path(logroot) / f"{player}-nh"
        d.mkdir(parents=True, exist_ok=True)
        for name, text in chosen.values():
            (d / name).write_text(text)
        print(player, len(chosen), "hint-off games", flush=True)
    for player in NOHINTS:
        d = Path(logroot) / f"{player}-nh"
        paths = sorted(d.glob("*.jsonl"))
        Path(tabledir).mkdir(parents=True, exist_ok=True)
        import gzip
        n = 0
        with ProcessPoolExecutor(max_workers=workers) as pool, \
                gzip.open(Path(tabledir) / f"turns_{player}-nh.jsonl.gz", "wt") as out:
            for head, rows in pool.map(partial(game_job, force_assist=True), paths):
                head["player"] = f"{player}-nh"
                out.write(json.dumps(head) + "\n")
                for row in rows:
                    out.write(json.dumps(row, separators=(",", ":")) + "\n")
                    n += 1
        print(f"{player}-nh", len(paths), "games,", n, "answers", flush=True)


if __name__ == "__main__":
    main(int(sys.argv[1]), sys.argv[2], sys.argv[3])
