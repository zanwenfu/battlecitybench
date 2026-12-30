"""How play changes without hints: for each model, all answers of the same games with prompt v1.2 (the archived Table 1
logs) and with 1.2-nohints (logs/hints-off.tar.xz): how often it stands still, how long its answers are, how long they take.

Run from the repo root: python results/2026-11-04-hints-off/tools/behaviour.py [OUT.md]"""
import json
import re
import sys
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
V12 = {"Claude Haiku 5.5": ["results/2026-11-01-allmaps/logs/allmaps-v1.2-haiku.tar.xz", "results/2026-11-01/logs/confirm-v1.2-haiku.tar.xz"],
       "gpt-6-luna": ["results/2026-11-02/logs/luna-v1.2-maps5-35.tar.xz", "results/2026-11-02/logs/luna-v1.2-maps1-4.tar.xz"]}
NOHINTS = "results/2026-11-04-hints-off/logs/hints-off.tar.xz"
NAME = re.compile(r"_stage(\d+)_seed(\d+)\.jsonl$")


def games(archive: str, want=None):
    with tarfile.open(ROOT / archive) as tar:
        for m in tar.getmembers():
            n = Path(m.name).name
            hit = NAME.search(n)
            if not m.isfile() or n.startswith("._") or not hit or (want and want not in n):
                continue
            if int(hit.group(2)) in (6, 7, 8):
                yield [json.loads(line) for line in tar.extractfile(m).read().decode().splitlines() if line.strip()]


def row(label: str, logs) -> str:
    n = still = idle = out = secs = count = 0
    for recs in logs:
        count += 1
        for r in recs:
            if r.get("type") != "turn":
                continue
            d = r["decision"]
            n += 1
            still += d["move"] == "stop"
            idle += d["move"] == "stop" and not d["fire"]
            out += (d.get("usage") or {}).get("output_tokens", 0)
            secs += d["latency_s"]
    return (f"| {label} | {count} | {n} | {100 * still / n:.0f}% | {100 * idle / n:.0f}% | {out / n:.0f} | {secs / n:.1f} |")


def main() -> None:
    lines = ["| Player | Games | Answers | Standing still | Standing still, not firing | Output tokens an answer | Seconds an answer |",
             "|---|---|---|---|---|---|---|"]
    for name, want in (("Claude Haiku 5.5", "claude-haiku"), ("gpt-6-luna", "gpt-6-luna")):
        lines.append(row(f"{name}, with hints", (g for a in V12[name] for g in games(a))))
        lines.append(row(f"{name}, without hints", games(NOHINTS, want)))
    text = "\n".join(lines) + "\n"
    if len(sys.argv) > 1:
        Path(sys.argv[1]).write_text(text)
    print(text)


if __name__ == "__main__":
    main()
