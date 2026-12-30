#!/usr/bin/env python3
"""
Index the study's saved games for the app's library, without unpacking them.

The games of the study live in results/<folder>/: some as loose run logs (*.jsonl), most inside compressed archives
(*.tar.xz, *.tar.gz). This script reads every one once, keeps each game's config line and summary line, and writes one
line per game to runs-study/index.jsonl (git-ignored). The app's dev server reads that index (env/viewer/library.ts) and
takes a single game out of its archive only when someone opens it.

Kept: every game in which a language model, the commercial decision model or a person plays. Left out: games played
only by scripts or search programs (about 11,000 control games), dry runs, and anything that is not a run log.

Run from the repository root:  nice -n 10 python3 -I env/viewer/tools/index_study.py
"""
from __future__ import annotations

import json
import re
import sys
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
RESULTS = ROOT / "results"
OUT_DIR = ROOT / "runs-study"
OUT = OUT_DIR / "index.jsonl"
BIG_STRING = 300  # config strings longer than this (the rules text) are dropped from the index


def models_of(config: dict) -> list[str]:
    out = [str(config.get("model", ""))]
    p2 = config.get("p2")
    if isinstance(p2, dict):
        out.append(str(p2.get("model", "")))
    for seat in config.get("seats") or []:
        if isinstance(seat, dict):
            out.append(str(seat.get("model", "")))
    return out


# A game is kept when one of its players is played by one of these: a language model (through Anthropic, an
# OpenAI-compatible API, or the Claude command line), the commercial decision model (TypeSafe), or a person.
REAL_PLAYERS = {"anthropic", "openai", "typesafe", "claude-cli", "human", "meta", "bedrock", "xai"}


def providers_of(config: dict) -> list[str]:
    out = [str(config.get("provider", ""))]
    p2 = config.get("p2")
    if isinstance(p2, dict):
        out.append(str(p2.get("provider", "")))
    for seat in config.get("seats") or []:
        if isinstance(seat, dict):
            out.append(str(seat.get("provider", "")))
    return out


def scripts_only(config: dict) -> bool:
    return not any(p in REAL_PLAYERS for p in providers_of(config))


def trim(record: dict) -> dict:
    out = {}
    for key, value in record.items():
        if key in ("system", "p2_system", "seat_settings", "prompt", "tokens"):
            continue
        if isinstance(value, str) and len(value) > BIG_STRING:
            continue
        out[key] = value
    return out


def first_and_last(data: bytes) -> tuple[dict | None, dict | None]:
    newline = data.find(b"\n")
    head = data if newline < 0 else data[:newline]
    try:
        config = json.loads(head)
    except ValueError:
        return None, None
    if not isinstance(config, dict) or config.get("type") != "config":
        return None, None
    summary = None
    lines = [line for line in data.rstrip(b"\n").rsplit(b"\n", 2)[-2:] if line.strip()]
    if lines:
        try:
            last = json.loads(lines[-1])
            if isinstance(last, dict) and last.get("type") == "summary":
                summary = last
        except ValueError:
            pass
    return config, summary


def skip_path(path: str) -> bool:
    return bool(re.search(r"(^|[/_-])dry([/_.-]|$)", path, re.I))


def main() -> int:
    OUT_DIR.mkdir(exist_ok=True)
    seen: set[str] = set()
    kept = skipped_scripts = not_logs = 0
    with OUT.open("w", encoding="utf-8") as out:

        def add(name: str, collection: str, source: dict, data: bytes) -> None:
            nonlocal kept, skipped_scripts, not_logs
            if name in seen:
                return
            config, summary = first_and_last(data)
            if config is None:
                not_logs += 1
                return
            if scripts_only(config):
                skipped_scripts += 1
                return
            seen.add(name)
            record = {"name": name, "collection": collection, "source": source, "config": trim(config),
                      "summary": trim(summary) if summary else None}
            out.write(json.dumps(record, ensure_ascii=False) + "\n")
            kept += 1

        folders = sorted(p for p in RESULTS.iterdir() if p.is_dir())
        # Loose logs first (they need no unpacking), then the archives.
        for folder in folders:
            for path in sorted(folder.rglob("*.jsonl")):
                rel = str(path.relative_to(ROOT))
                if skip_path(rel) or not re.match(r"^[\w.-]+\.jsonl$", path.name):
                    continue
                add(path.name, folder.name, {"kind": "file", "path": rel}, path.read_bytes())
        for folder in folders:
            archives = sorted([*folder.rglob("*.tar.xz"), *folder.rglob("*.tar.gz")])
            for archive in archives:
                rel = str(archive.relative_to(ROOT))
                if skip_path(rel):
                    continue
                try:
                    with tarfile.open(archive, "r|*") as tar:
                        for member in tar:
                            base = member.name.rsplit("/", 1)[-1]
                            if not member.isfile() or not re.match(r"^[\w.-]+\.jsonl$", base) or skip_path(member.name):
                                continue
                            handle = tar.extractfile(member)
                            if handle is None:
                                continue
                            add(base, folder.name, {"kind": "tar", "archive": rel, "member": member.name}, handle.read())
                except (tarfile.TarError, OSError, EOFError) as error:
                    print(f"skipped {rel}: {error}", file=sys.stderr)
                print(f"{rel}: {kept} games kept so far", file=sys.stderr, flush=True)
    print(f"kept {kept} games; left out {skipped_scripts} script-only games and {not_logs} files that are not run logs")
    print(f"index: {OUT.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
