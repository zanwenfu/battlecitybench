"""Each real-time model game's answer delays, in frames, for search.mjs seq=FILE. Reads the archived logs; no model and no key.
Usage (from the repo root): model_delays.py OUT_DIR. Writes OUT_DIR/NAME.json: {"STAGE-SEED": [frames, ...]}. A game that ended before its first answer gets the game's whole length as its one delay."""
import glob, json, sys, tarfile
from pathlib import Path

out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)
SETS = {"opus": ["rt35-opus"], "sol": ["rt35-sol"], "luna": ["rt35-luna"], "haiku": ["rt35-haiku"], "sonnet": ["rt35-sonnet"], "glm5": ["rt35-glm5"], "jev": ["rt35-jev"],
        "opus-low": ["rtl-a2-opus", "rtl-bo-opus"], "sol-low": ["rtl-a-sol", "rtl-bs-sol"], "luna-low": ["rtl-a-luna", "rtl-bl-luna"], "haiku-low": ["rtl-a2-haiku", "rtl-bh-haiku"]}
wanted = {}
for name, labels in SETS.items():
    for label in labels:
        manifest = glob.glob(f"results/*/sweeps/{label}.json")[0]
        for g in json.loads(Path(manifest).read_text())["games"]:
            wanted[Path(g["log"]).name] = (name, f"{g['stage']}-{g['seed']}")
found = {name: {} for name in SETS}
for archive in glob.glob("results/*/logs/*.tar.xz"):
    if not any(k in archive for k in ("/rt35-", "/rtl-")):
        continue
    with tarfile.open(archive) as t:
        for m in t.getmembers():
            base = Path(m.name).name
            if m.isfile() and base in wanted:
                recs = [json.loads(x) for x in t.extractfile(m).read().decode().splitlines() if x.strip()]
                name, key = wanted[base]
                seq = [r["tick"] - r["asked_tick"] for r in recs if r.get("type") == "turn"]
                found[name][key] = [max(1, d) for d in seq] or [recs[-1]["end_tick"]]
for name, games in found.items():
    assert len(games) == 35, (name, len(games))
    (out / f"{name}.json").write_text(json.dumps(games))
    all_d = [d for s in games.values() for d in s]
    print(name, len(all_d), "answers, mean", round(sum(all_d) / len(all_d) / 60, 2), "s")
