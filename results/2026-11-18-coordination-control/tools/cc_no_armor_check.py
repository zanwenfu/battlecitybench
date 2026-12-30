"""A check of the counted run's design: maps 1 and 7 send no armor tank, so the rule changes nothing there, and each search
team's games on them must be its base-game games answer for answer (the base game: results/2026-11-17-holdfire-control,
plans in outputs/holdfire_plans_games.tar.xz).

    python3 -I results/2026-11-18-coordination-control/tools/cc_no_armor_check.py RULE_PLANS_DIR [OUT]

RULE_PLANS_DIR holds the counted run's plans, one file a game: <team>-pair180-<map>-<variation>.jsonl, team joint, strong or
separate.
"""
import json
import sys
import tarfile
from pathlib import Path

R = Path(__file__).resolve().parents[2]


def main(folder, out=None):
    base = {}
    with tarfile.open(R / "2026-11-17-holdfire-control/outputs/holdfire_plans_games.tar.xz") as tar:
        for name in ("plans-v6b.jsonl", "plans-v6sb.jsonl", "plans-v78.jsonl", "plans-v78s.jsonl"):
            for line in tar.extractfile(name).read().decode().splitlines():
                if line.strip():
                    r = json.loads(line)
                    team = "joint" if r["arm"] == "joint" else ("strong" if r["settings"]["k"] == 5 else "separate")
                    key = (team, r["stage"], r["seed"])
                    assert key not in base, ("two base plans for", key)
                    base[key] = r
    L, ok = [], True
    for team in ("joint", "strong", "separate"):
        for m in (1, 7):
            for v in (6, 7, 8):
                new = json.loads(open(Path(folder) / f"{team}-pair180-{m}-{v}.jsonl").readline())
                old = base[(team, m, v)]
                same = new["answers"] == old["answers"] and all(new[k] == old[k] for k in ("result", "kills", "lives_lost", "turns"))
                ok = ok and same and new["armor_kills"] == [0, 0]
                L.append(f"  {team:9} map {m} variation {v}: {new['turns']:3d} turns, {new['result']:6}, the base game's answers and outcome: {'same' if same else 'DIFFERENT'}")
    L.append(f"Maps without armor tanks play exactly as in the base game: {'yes' if ok else 'NO'}")
    text = "\n".join(L)
    print(text)
    if out:
        Path(out).write_text(text + "\n")


if __name__ == "__main__":
    main(*sys.argv[1:])
