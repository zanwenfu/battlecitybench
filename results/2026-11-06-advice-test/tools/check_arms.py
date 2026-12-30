"""Did each game of the advice test read the text of its version, with Table 6's settings, and does every log replay?
Usage: check_arms.py CODE_DIR OUT_DIR BATCH MODEL MAPS [--swap] (run with the code's own Python). MAPS is every map each version
must have played, e.g. 1,15. --swap checks the versions the wrong way round, and must fail. Prints what it found; exits 1 on any problem."""
import json
import sys
import tarfile
from pathlib import Path

code, out, batch, model = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3], sys.argv[4]
sys.path.insert(0, str(code / "python"))  # the shared environment's own copy of the package is an older commit

from battle_city_bench.llm.prompt import build_rules, build_rules_without_advice  # noqa: E402
from battle_city_bench.llm.replay import verify_log  # noqa: E402
from battle_city_bench.llm.sweep import parse_range  # noqa: E402

expected_maps = sorted(parse_range(sys.argv[5]))
swap = "--swap" in sys.argv
TABLE6 = code / f"results/2026-11-02-realtime/logs/rt35-{model}.tar.xz"
CAPS = {"haiku": None, "luna": 4096, "sol": 2048}
WANT = {"cur": ("1.2", build_rules(30, realtime=True, speed=1.0, while_thinking="hold")), "noa": ("1.2-noadvice", build_rules_without_advice(30))}
if swap:
    WANT = {"cur": WANT["noa"], "noa": WANT["cur"]}


def table6():
    found = {}
    with tarfile.open(TABLE6) as tar:
        for m in tar.getmembers():
            if m.isfile() and m.name.endswith(".jsonl"):
                recs = [json.loads(line) for line in tar.extractfile(m).read().decode().splitlines() if line.strip()]
                found[int(recs[0]["stage"])] = recs
    return found


old = table6()
problems, maps = [], {"cur": [], "noa": []}
first_same = first_compared = logs = 0
for path in sorted((out / "sweeps").glob(f"adv-{batch}-{model}-*.json")):
    manifest = json.loads(path.read_text())
    arm = manifest["label"].split("-")[-2]
    version, text = WANT[arm]
    s = manifest["settings"]
    if s["prompt_version"] != version:
        problems.append(f"{manifest['label']}: settings say version {s['prompt_version']}, want {version}")
    dry = s["dry_run"]
    if (s["effort"], s["mode"], s["decision_ticks"], s["max_seconds"]) != ("medium", "realtime", 30, 180):
        problems.append(f"{manifest['label']}: settings {s}")
    if not dry and s["max_output_tokens"] != CAPS[model]:
        problems.append(f"{manifest['label']}: output cap {s['max_output_tokens']}")
    for g in manifest["games"]:
        logs += 1
        p = out / g["log"]
        if not p.exists():
            problems.append(f"{g['log']}: no log")
            continue
        recs = [json.loads(line) for line in p.read_text().splitlines() if line.strip()]
        c = recs[0]
        maps[arm].append(g["stage"])
        if c.get("system") != text:
            problems.append(f"{g['log']}: the rules aren't version {version}'s")
        if c.get("prompt_version", "1.2") != version:
            problems.append(f"{g['log']}: logged version {c.get('prompt_version', '1.2')}, want {version}")
        if g["seed"] != 6:
            problems.append(f"{g['log']}: variation {g['seed']}")
        if not dry and c.get("model") != old[g["stage"]][0].get("model"):
            problems.append(f"{g['log']}: model {c.get('model')}")
        if recs[-1].get("type") != "summary" or recs[-1].get("result") in ("error", "stopped", "cost_limit", "invalid"):
            problems.append(f"{g['log']}: ended {recs[-1].get('result')}")
        for trouble in verify_log(p):
            problems.append(f"{g['log']}: replay: {trouble}")
        turn = next((r for r in recs if r.get("type") == "turn" and r.get("prompt")), None)
        was = next((r for r in old[g["stage"]] if r.get("type") == "turn" and r.get("prompt")), None)
        if turn and was and turn.get("asked_tick") == was.get("asked_tick"):
            first_compared += 1
            first_same += turn["prompt"] == was["prompt"]
for arm in ("cur", "noa"):
    if sorted(maps[arm]) != expected_maps:
        problems.append(f"{arm} played maps {sorted(maps[arm])}, want {expected_maps}")
if first_same != first_compared:
    problems.append(f"first turns differ from Table 6 in {first_compared - first_same} of {first_compared}")
print(f"{model}, batch {batch}: {logs} logs; maps {len(maps['cur'])} a version; first turn same as Table 6's {first_same}/{first_compared} asked at the same frame; problems {len(problems)}")
for line in problems[:20]:
    print("  " + line[:220])
sys.exit(1 if problems else 0)
