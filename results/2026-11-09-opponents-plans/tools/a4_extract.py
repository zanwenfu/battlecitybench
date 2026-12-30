"""Analysis 4, step 1: pull every turn's plan (and move/fire) from the limited-bullets, standing-still and (as a
control) hints-off logs into one compact JSONL. Streams tar members; nothing unpacked to disk.
Usage: python a4_extract.py <repo root> <out.jsonl>
"""
import json, sys, tarfile
from collections import Counter
from pathlib import Path

ROOT = Path(sys.argv[1]) / "results"
OUT = Path(sys.argv[2])
SHORT = {"claude-opus-5-5": "Opus", "global.openai.gpt-6.1-sol": "Sol", "claude-sonnet-5-5": "Sonnet",
         "claude-haiku-5-5": "Haiku", "global.openai.gpt-6-luna": "Luna", "zai.glm-5": "GLM", "jev-1.14.0": "Jev"}
SETS = {"1.2-ammo2": "ammo", "1.2-still": "still", "1.2-still2": "still2", "1.2-nohints": "nohints"}
counts = Counter(); fmt = Counter()


def handle(name, lines, out):
    cfg = json.loads(lines[0])
    if cfg.get("type") != "config" or cfg.get("prompt_version") not in SETS:
        return
    st, model, stage = SETS[cfg["prompt_version"]], SHORT[cfg["model"]], int(cfg["stage"])
    counts[(st, model)] += 1
    for line in lines[1:]:
        if not line.strip():
            continue
        r = json.loads(line)
        if r.get("type") != "turn":
            continue
        d = r.get("decision") or {}
        plan = d.get("plan") if "plan" in d else r.get("plan")
        fmt["decision.plan" if "plan" in d else "plan" if "plan" in r else "none"] += 1
        out.write(json.dumps({"set": st, "model": model, "map": stage, "seed": cfg.get("seed"), "log": Path(name).name,
                              "turn": r.get("turn"), "plan": plan, "move": d.get("move"), "fire": d.get("fire"),
                              "error": d.get("error"), "outcome": r.get("outcome")}) + "\n")


with open(OUT, "w") as out:
    for p in sorted((ROOT / "2026-11-08-limited-bullets/logs-paid-once").glob("*.jsonl")):
        with open(p) as fh:
            handle(p.name, fh.read().splitlines(), out)
    for arc in ["2026-11-08-final-runs/logs/final-results.tar.xz", "2026-11-08-new-rules-2/logs/still-results.tar.xz",
                "2026-11-08-new-rules-2/logs/still2-results.tar.xz"]:
        with tarfile.open(ROOT / arc, "r|xz") as tar:
            for m in tar:
                base = Path(m.name).name
                if not m.isfile() or not base.endswith(".jsonl") or base.startswith("._"):
                    continue
                handle(m.name, tar.extractfile(m).read().decode().splitlines(), out)
for k, v in sorted(counts.items()):
    print(k, v)
print(dict(fmt))
