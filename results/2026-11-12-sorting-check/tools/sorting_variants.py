"""The main finding under six ways of sorting kills (free; reads the turn tables and the traced kills; no replay).
Plan fixed first: research_notes/sorting_check_plan_2026-11-12.md.

    python3 -I results/2026-11-12-sorting-check/tools/sorting_variants.py TABLEDIR > outputs/sorting_variants.txt

V0 is results/2026-11-10-moments/tools/kill_report.classify unchanged. Kills a game are the game's credited kills
(results/paper/per_game.csv), as in results/2026-11-12-numbers. Intervals: the 35 maps resampled, 10,000 draws, seed 1.
"""
import csv
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
MOMENTS = ROOT / "results/2026-11-10-moments"
sys.path.insert(0, str(MOMENTS / "tools"))
import kill_report as KR  # noqa: E402

MODELS = ["Opus", "Sol", "Sonnet", "Haiku", "Luna", "GLM"]
TOP, FOUR = ["Opus", "Sol"], ["Sonnet", "Haiku", "Luna", "GLM"]
CSV = {"Claude Opus 5.5": "Opus", "gpt-6.1-sol": "Sol", "Claude Sonnet 5.5": "Sonnet", "Claude Haiku 5.5": "Haiku",
       "gpt-6-luna": "Luna", "GLM 5 (open weights)": "GLM"}
VARIANTS = [("V0", "as used"), ("V1", "strict: other = the enemy was not in the path when the bullet was fired"),
            ("V2", "loose match: a drive within 1.5 cells of a listed spot, any facing"),
            ("V3", "tight match: a drive within a quarter of a cell"),
            ("V4", "named at all: any first hit or any listed spot for that enemy"),
            ("V5", "one answer earlier too")]


def offered(row, letter, direction, tol, need_face):
    mv, cells, tf, fire = row["a"]
    for s in row.get("spots", []):
        if s[0] != letter or (need_face and s[6] != direction):
            continue
        if s[2] is None and (mv == "stop" or (mv or "").startswith("face_")):
            return True
        if s[2] == mv and cells is not None and s[3] is not None and abs(cells - s[3]) <= tol:
            return True
    return False


def shown(row, letter, direction):
    lof = row["lof"].get(direction)
    return bool(lof and lof[0] == "enemy" and lof[2] == letter)


def sort_kill(k, row, prev, v):
    """'hinted', 'other' or 'no shot' under variant v."""
    base, letter = KR.classify(k, row)
    if base == "no shot":
        return "no shot"
    if v == "V0":
        return "hinted" if base in ("shown", "offered") else "other"
    if v == "V1":
        return "other" if base in ("led", "at a spawn") else "hinted"
    in_path = base in ("shown", "offered", "own line")
    if v in ("V2", "V3"):
        if base == "shown":
            return "hinted"
        if in_path and row and letter and offered(row, letter, k["dir"], 1.5 if v == "V2" else 0.25, v == "V3"):
            return "hinted"
        return "other"
    if v == "V4":
        who = letter or KR.letter_at(row, k.get("target_at_start"))
        if row and who:
            if any(l and l[0] == "enemy" and l[2] == who for l in row["lof"].values()) or any(s[0] == who for s in row.get("spots", [])):
                return "hinted"
        return "other"
    if v == "V5":
        if base in ("shown", "offered"):
            return "hinted"
        if in_path and prev and prev.get("a"):
            who = letter or KR.letter_at(prev, k.get("target_at_start"))
            if who and (shown(prev, who, k["dir"]) or offered(prev, who, k["dir"], 0.5, True)):
                return "hinted"
        return "other"
    raise ValueError(v)


def load(tabledir):
    G = defaultdict(dict)
    for r in csv.DictReader(open(ROOT / "results/paper/per_game.csv")):
        if r["table"] == "common105" and r["player"] in CSV:
            G[CSV[r["player"]]][(int(r["map"]), int(r["variation"]))] = Counter(kills=float(r["kills"]))
    for p in MODELS:
        rows, _ = KR.table(tabledir, p)
        for k in map(json.loads, open(MOMENTS / "outputs" / f"kill_frames_{p}.jsonl")):
            key = (k["map"], k["variation"])
            if key not in G[p]:
                continue
            t = k.get("fired_turn")
            row = rows.get((k["map"], k["variation"], t))
            prev = rows.get((k["map"], k["variation"], t - 1)) if t is not None else None
            for v, _ in VARIANTS:
                G[p][key][f"{v} {sort_kill(k, row, prev, v)}"] += 1
    return G


def main(tabledir):
    G = load(tabledir)
    maps = sorted({k[0] for k in G["Opus"]})

    def mean(p, f, ms):
        tot = n = 0
        for m in ms:
            for k, g in G[p].items():
                if k[0] == m:
                    tot += g[f]
                    n += 1
        return tot / n

    def gap(f):
        return lambda ms: sum(mean(p, f, ms) for p in TOP) / 2 - sum(mean(p, f, ms) for p in FOUR) / 4

    def boot(fn):
        rnd = random.Random(1)
        xs = sorted(fn([maps[rnd.randrange(len(maps))] for _ in maps]) for _ in range(10000))
        return xs[250], xs[9749]

    print("The main finding under six ways of sorting kills. Base game, 105 games a model; per game; 95% intervals, the 35")
    print("maps resampled. Top two = mean of Opus and Sol; the four = mean of Sonnet, Haiku, Luna, GLM.")
    lo, hi = boot(gap("kills"))
    print(f"Lead in kills a game, top two minus the four: {gap('kills')(maps):+.2f} ({lo:+.2f} to {hi:+.2f})\n")
    for v, what in VARIANTS:
        f = f"{v} other"
        d = gap(f)
        lo, hi = boot(d)
        share = lambda ms: 100 * gap(f)(ms) / gap("kills")(ms)
        slo, shi = boot(share)
        h = gap(f"{v} hinted")
        hlo, hhi = boot(h)
        print(f"{v}  {what}")
        print("    other kills a game: " + ", ".join(f"{p} {mean(p, f, maps):.2f}" for p in MODELS))
        print(f"    top two minus the four, other kills: {d(maps):+.2f} ({lo:+.2f} to {hi:+.2f})   "
              f"{'HOLDS' if lo > 0 else 'DOES NOT HOLD'};   share of the lead {share(maps):.0f}% ({slo:.0f} to {shi:.0f});   "
              f"hinted kills: {h(maps):+.2f} ({hlo:+.2f} to {hhi:+.2f})")
        tot = sum(G[p][k][f"{v} other"] + G[p][k][f"{v} hinted"] for p in MODELS for k in G[p])
        oth = sum(G[p][k][f"{v} other"] for p in MODELS for k in G[p])
        print(f"    of all traced kills of the six models, sorted as other: {100 * oth / tot:.0f}%\n")


if __name__ == "__main__":
    main(sys.argv[1])
