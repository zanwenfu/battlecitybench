"""The Watch page's games: a small set of the paper's saved games, copied byte for byte from the archived, validated logs
in results/ (results/*/logs/*.tar.xz, listed by the sweep records in results/*/sweeps/), each gzip-compressed for the
site, plus public/games/index.json describing them.

    python3 -I site/scripts/curate.py          (from the repository root, or anywhere)

The set: every agent of the paper's solo table on maps 1 and 14, variation 6 (the first of the three variations every
agent played), and the team of two Claude Haiku 5.5 tanks on the same two games.
"""

from __future__ import annotations

import gzip
import hashlib
import json
import tarfile
from pathlib import Path

SITE = Path(__file__).resolve().parents[1]
REPO = SITE.parent
OUT = SITE / "public" / "games"

# (sweep label, short name, label shown, team?) in the order of the paper's solo table, then the team.
AGENTS = [
    ("opus-v1.2", "opus", "Claude Opus 5.5", False),
    ("sol-v1.2-105", "sol", "GPT-6.1 Sol", False),
    ("sonnet-v1.2-125", "sonnet", "Claude Sonnet 5.5", False),
    ("haiku-v1.2-125", "haiku", "Claude Haiku 5.5", False),
    ("luna-v1.2-125", "luna", "GPT-6 Luna", False),
    ("glm5-v1.2", "glm5", "GLM 5", False),
    ("jev-v1.2", "jev", "TypeSafe Jev 1.14", False),
    ("team-haiku", "team-haiku", "Two Claude Haiku 5.5 tanks", True),
]
MAPS = (1, 14)
VARIATION = 6


def manifests() -> dict[str, tuple[str, dict]]:
    return {p.stem: (p.parts[-3], json.loads(p.read_text())) for p in sorted(REPO.glob("results/*/sweeps/*.json"))}


def validated() -> set[str]:
    good: set[str] = set()
    for path in REPO.glob("results/*/validation.json"):
        good |= {g["log"] for g in json.loads(path.read_text())["games"] if not g["problems"]}
    return good


def archived(folder: str, name: str) -> bytes:
    """The log from its sweep's own archives, else from the one archive elsewhere that has it."""
    folders = [REPO / "results" / folder] + [p for p in sorted((REPO / "results").iterdir()) if p.name != folder]
    for base in folders:
        for archive in sorted(base.glob("logs/*.tar.xz")):
            with tarfile.open(archive) as tar:
                for member in tar.getmembers():
                    if member.isfile() and member.name.rsplit("/", 1)[-1] == name:
                        return tar.extractfile(member).read()
    raise FileNotFoundError(name)


def facts(records: list[dict]) -> dict:
    config, summary = records[0], records[-1]
    assert config["type"] == "config" and summary["type"] == "summary", "a complete log starts with its config and ends with its summary"
    kills = sum(summary["kills"].values()) + (sum(summary["p2"]["kills"].values()) if "p2" in summary else 0)
    deaths = summary["deaths"] + (summary["p2"]["deaths"] if "p2" in summary else 0)
    llm = config["provider"] in ("anthropic", "openai")
    return {
        "map": int(config["stage"]), "variation": int(config["seed"]), "result": summary["result"], "kills": kills,
        "lives_lost": deaths, "turns": sum(1 for r in records if r.get("type") == "turn"),
        "game_seconds": summary["game_seconds"], "cost_usd": summary.get("total_cost_usd"),
        # The identity check plays these through the Play page's pipeline (an LLM on a provider the page offers).
        "identity": llm and config["mode"] == "turn" and config.get("prompt_version") is None,
    }


def main() -> None:
    known, good = manifests(), validated()
    OUT.mkdir(parents=True, exist_ok=True)
    games, total = [], 0
    for label, short, shown, team in AGENTS:
        folder, manifest = known[label]
        for game in manifest["games"]:
            if (int(game["stage"]), int(game["seed"])) not in [(m, VARIATION) for m in MAPS]:
                continue
            assert game["log"] in good, f"{game['log']} is not a validated game"
            raw = archived(folder, game["log"])
            records = [json.loads(line) for line in raw.decode("utf-8").splitlines() if line.strip()]
            file = f"{short}-map{int(game['stage']):02d}-v{int(game['seed'])}.jsonl.gz"
            # mtime=0 and no file name inside: the same bytes every time, and nothing about the machine that made them.
            packed = gzip.compress(raw, compresslevel=9, mtime=0)
            (OUT / file).write_bytes(packed)
            total += len(packed)
            games.append({"file": file, "agent": shown, "team": team, "sweep": label,
                          "sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw), "packed_bytes": len(packed),
                          **facts(records)})
    games.sort(key=lambda g: (g["map"], [a[1] for a in AGENTS].index(g["file"].split("-map")[0])))
    index = {"note": "Saved games of the paper's study (prompt v1.2, turn mode, 0.5 s of game time an answer, 180 s at "
                     "most), copied unchanged from the validated archives; sha256 is the uncompressed log's.",
             "games": games}
    (OUT / "index.json").write_text(json.dumps(index, indent=1) + "\n")
    print(f"{len(games)} games, {total / 1e6:.2f} MB compressed ({sum(g['bytes'] for g in games) / 1e6:.1f} MB as logged)")


if __name__ == "__main__":
    main()
