"""The arithmetic of the 30-bullet rule on each map (free; reads the stage files and saved per-game results).
Found after the rule-aware script's games were seen (not planned): results/2026-11-12-bullets-why/README.md, Part 4.

    python3 -I results/2026-11-12-bullets-why/tools/ceiling.py TABLEDIR > outputs/ceiling.txt      # repo root

Engine facts used: an armor tank has 4 hp and every other enemy 1 (prompt.py ENEMY_HP, checked against the engine by
EngineConstantsTest); each hit by a player's bullet removes 1 hp whatever the player's stars (BattleScene.applyHit:
target.hp -= 1); a stage has 20 enemies. So clearing a map with a armor tanks needs at least 20 + 3a bullets, and 30
bullets that all hit, spent on ordinary tanks first, destroy min(20, (20 - a) + (10 + a) // 4) enemies. A grenade
destroys every enemy on the field without a bullet, so this ceiling can be passed with one; no game here passes it.
"""
import gzip
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parents[1] / "outputs"


def armor(stage):
    bots = json.load(open(ROOT / "battle-city/src/stages" / f"stage-{stage}.json", encoding="utf-8-sig"))["bots"]
    return sum(int(b.split("*")[0]) for b in bots if b.split("*")[1] == "armor")


def main(tabledir):
    A = {m: armor(m) for m in range(1, 36)}
    C = {m: min(20, (20 - a) + (10 + a) // 4) for m, a in A.items()}
    can = sorted(m for m, a in A.items() if 20 + 3 * a <= 30)
    print("The 30-bullet rule by arithmetic, the 35 maps.")
    print(f"Armor tanks among a map's 20 enemies: none on {sum(a == 0 for a in A.values())} maps, 1 to 3 on {sum(1 <= a <= 3 for a in A.values())}, "
          f"4 or more on {sum(a >= 4 for a in A.values())} (up to {max(A.values())}).")
    print(f"Bullets needed to clear a map (20 + 3 for each armor tank): {sum(20 + 3 * a for a in A.values()) / 35:.1f} on average; "
          f"30 are enough on {len(can)} of 35 maps: {can}.")
    print(f"So on {35 - len(can)} of 35 maps a win is out of reach with 30 bullets even if every bullet hits (short of a grenade).")
    print(f"The most 30 bullets can destroy if every one hits, ordinary tanks first: {sum(C.values()) / 35:.2f} a game on average (15 to 20 by map).\n")
    print("player        kills a game   share of that ceiling   wins (map: armor tanks)                above the ceiling on any map")
    players = {}
    for p in ("Sol", "Opus", "Haiku", "Luna", "Sonnet", "GLM"):
        k, won = {}, []
        for line in gzip.open(Path(tabledir) / f"turns_{p}-am.jsonl.gz", "rt"):
            r = json.loads(line)
            if r["type"] == "game":
                k[r["map"]] = sum((r["kills"] or {}).values())
                if r["result"] == "won":
                    won.append(r["map"])
        players[p] = (k, won)
    for name, f in (("thrifty script", "scripts35_thrifty_30-once.jsonl"), ("aware script", "aware_test_aware.jsonl"), ("aware-last script", "aware_test_aware-last.jsonl")):
        rows = [json.loads(l) for l in open(OUT / f)]
        players[name] = ({r["stage"]: r["kills"] for r in rows}, [r["stage"] for r in rows if r["result"] == "won"])
    for p, (k, won) in players.items():
        print(f"{p:18s} {sum(k.values()) / 35:5.2f}        {100 * sum(k.values()) / sum(C.values()):3.0f}%                 "
              f"{', '.join(f'{m}: {A[m]}' for m in sorted(won)) or 'none':36s}  {'no' if all(k[m] <= C[m] for m in k) else [m for m in k if k[m] > C[m]]}")
    print("\nBy armor tanks on the map, kills a game and the ceiling:")
    for label, ms in (("none", [m for m in A if A[m] == 0]), ("1 to 3", [m for m in A if 1 <= A[m] <= 3]), ("4 or more", [m for m in A if A[m] >= 4])):
        print(f"  {label:10s} ({len(ms):2d} maps): ceiling {sum(C[m] for m in ms) / len(ms):.1f}; "
              + ", ".join(f"{p} {sum(k[m] for m in ms) / len(ms):.1f}" for p, (k, _) in players.items()))


if __name__ == "__main__":
    main(sys.argv[1])
