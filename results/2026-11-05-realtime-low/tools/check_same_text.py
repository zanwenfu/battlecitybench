"""Does a real-time game at low effort read the same rules and first turn as its Table 6 game? And does every log replay?
Usage: check_same_text.py CODE_DIR OUT_DIR BATCH (run with the code's own Python)."""
import glob
import json
import sys
import tarfile
from pathlib import Path

from battle_city_bench.llm.replay import verify_log

code, out, batch = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3]
NAMES = {"opus": "rt35-opus", "sol": "rt35-sol", "haiku": "rt35-haiku", "luna": "rt35-luna"}


def table6(label, stage, seed):
    for archive in glob.glob(str(code / f"results/2026-11-02-realtime/logs/{label}*.tar.xz")):
        with tarfile.open(archive) as tar:
            for m in tar.getmembers():
                if m.name.endswith(f"_stage{stage}_seed{seed}.jsonl"):
                    return [json.loads(line) for line in tar.extractfile(m).read().decode().splitlines() if line.strip()]
    return None


for who, label in NAMES.items():
    if not (out / "sweeps" / f"rtl-{batch}-{who}.json").exists():
        continue
    manifest = json.loads((out / "sweeps" / f"rtl-{batch}-{who}.json").read_text())
    paths = [out / g["log"] for g in manifest["games"]]
    problems = sum(len(verify_log(p)) for p in paths)
    results, same_rules, same_first = {}, [], []
    for g, p in zip(manifest["games"], paths):
        recs = [json.loads(line) for line in p.read_text().splitlines() if line.strip()]
        results[recs[-1].get("result")] = results.get(recs[-1].get("result"), 0) + 1
        old = table6(label, g["stage"], g["seed"])
        if old is None:
            continue
        same_rules.append(recs[0].get("system") == old[0].get("system"))
        new_turn = next((r for r in recs if r.get("type") == "turn" and r.get("prompt")), None)
        old_turn = next((r for r in old if r.get("type") == "turn" and r.get("prompt")), None)
        if new_turn and old_turn and new_turn.get("asked_tick") == old_turn.get("asked_tick"):
            same_first.append(new_turn["prompt"] == old_turn["prompt"])
    s = manifest["settings"]
    print(f"{who}: {len(paths)} logs; replay problems {problems}; results {results}; rules same as Table 6 {sum(same_rules)}/{len(same_rules)}; "
          f"first turn same {sum(same_first)}/{len(same_first)}; effort {s['effort']}, cache_rules {s['cache_rules']}, cap {s['max_output_tokens']}")
