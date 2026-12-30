"""v1.3a small test against v1.2 on the same 24 games: builds combined manifests, prints the paired report,
and timidity measures (share of turns standing still or only turning, kills per game minute)."""
import json, subprocess, statistics
from pathlib import Path
REPO = Path("${BCB_REPO}")
RUNS = REPO / "runs"
sw = lambda label: json.loads((RUNS / "sweeps" / f"{label}.json").read_text())
new = [g for label in ("v1.3a-small-a", "v1.3a-small-b") for g in sw(label)["games"]]
keys = {(g["stage"], g["seed"]) for g in new}
old = [g for label in ("confirm-v1.2-haiku", "allmaps-v1.2-haiku") for g in sw(label)["games"] if (g["stage"], g["seed"]) in keys]
assert len(new) == len(old) == 24, (len(new), len(old))
base = sw("v1.3a-small-a")
for label, games, commit, settings in (("v1.3a-small", new, base["commit"], base["settings"]),
                                       ("v1.2-haiku-small", old, sw("allmaps-v1.2-haiku")["commit"], sw("allmaps-v1.2-haiku")["settings"])):
    (RUNS / "sweeps" / f"{label}.json").write_text(json.dumps({"label": label, "started": base["started"], "commit": commit,
        "games": games, "settings": settings, "note": "combined for the v1.3a small test by compare_small.py"}, indent=1))
py = str(REPO / ".venv/bin/python")
print(subprocess.run([py, "-m", "battle_city_bench.llm.sweep", "--report", "v1.2-haiku-small", "--against", "v1.3a-small", "--out", str(RUNS)],
                     cwd=REPO / "python", capture_output=True, text=True).stdout)
def behaviour(games):
    still, total, kills, minutes, shown = 0, 0, 0, 0, 0
    for g in games:
        recs = [json.loads(l) for l in open(RUNS / g["log"])]
        turns = [r for r in recs if r["type"] == "turn"]
        s = recs[-1]
        for t in turns:
            m = t["decision"].get("move") or ""
            total += 1
            still += m == "stop" or m.startswith("face_")
            shown += "could get into your line" in (t.get("prompt") or "")
        kills += sum(s["kills"].values()); minutes += s["game_seconds"] / 60
    return still / total, kills / minutes, shown / total
for name, games in (("v1.2", old), ("v1.3a", new)):
    st, kpm, sh = behaviour(games)
    print(f"{name}: standing still or only turning on {100 * st:.0f}% of turns; {kpm:.1f} kills per game minute; look-ahead warning on {100 * sh:.0f}% of turns")
