"""The scripted race games (per-game/race-floor.jsonl) next to the models' race games of Table V4 (the archived logs of
sweeps rf-*, r7-*: collect-2, mirrored rules, variations 6 and 7, 8 maps). Points are power-ups taken in the 60 s.

The models against the script (logs/race-vs-script.tar.xz, tools/race_vs_script.py) get their own table, with the
margin by map and variation (model minus script, both sides added).

Run from the repo root: python results/2026-11-04-race-floor/tools/compare.py"""
import collections
import json
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parents[1]
NAMES = {"haiku": "Claude Haiku 5.5", "luna": "gpt-6-luna", "jev": "TypeSafe Jev 1.14", "text": "Text-following script",
         "random": "Random moves", "shooter": "Shooting script"}
SHORT = {"h": "haiku", "l": "luna", "j": "jev"}


def model_games():
    """(p1, p2, stage, seed, p1 points, p2 points) of every finished model race game of Table V4 and the self-play."""
    out = []
    for archive in ("race-mirrored.tar.xz", "race-mirrored-variation-7.tar.xz"):
        with tarfile.open(ROOT / "results/2026-11-03-versus/logs" / archive) as tar:
            for m in tar.getmembers():
                name = Path(m.name).name
                if not m.isfile() or name.startswith("._") or not name.endswith(".jsonl"):
                    continue
                recs = [json.loads(line) for line in tar.extractfile(m).read().decode().splitlines() if line.strip()]
                s = recs[-1]
                assert s["type"] == "summary" and s["result"] in ("p1", "p2", "draw", "timeout"), (name, s["result"])
                p1, p2 = name.split("_stage")[0].split("_")[-3::2]
                out.append((p1, p2, int(s["stage"]), s["seed"], *s["collected"]))
    return out


def versus_script_games():
    """(p1, p2, stage, seed, p1 points, p2 points) of the models against the script, from the archive if present."""
    archive = HERE / "logs/race-vs-script.tar.xz"
    if not archive.exists():
        return []
    out = []
    with tarfile.open(archive) as tar:
        for m in tar.getmembers():
            name = Path(m.name).name
            if not m.isfile() or name.startswith("._") or not name.endswith(".jsonl"):
                continue
            s = json.loads([line for line in tar.extractfile(m).read().decode().splitlines() if line.strip()][-1])
            assert s["type"] == "summary" and s["result"] in ("p1", "p2", "draw", "timeout"), (name, s["result"])
            p1, p2 = name.split("_stage")[0].split("_")[-3::2]
            out.append((p1, p2, int(s["stage"]), s["seed"], *s["collected"]))
    return out


def margins(games):
    """Per player: the margin over the text-following script, summed over both sides of each map and variation."""
    cells = collections.defaultdict(lambda: collections.defaultdict(int))
    for p1, p2, stage, seed, a, b in games:
        if "text" not in (p1, p2) or p1 == p2:
            continue
        model, diff = (p1, a - b) if p2 == "text" else (p2, b - a)
        cells[model][(stage, seed)] += diff
    lines = ["", "| Player | Map-variations | Ahead of the text-following script | Level | Behind | Mean margin a game |",
             "|---|---|---|---|---|---|"]
    for model, by in sorted(cells.items()):
        v = list(by.values())
        lines.append(f"| {NAMES[model]} | {len(v)} | {sum(x > 0 for x in v)} | {sum(x == 0 for x in v)} | "
                     f"{sum(x < 0 for x in v)} | {sum(v) / (2 * len(v)):+.2f} |")
    return "\n".join(lines) + "\n"


def script_games():
    rows = [json.loads(line) for name in ("race-floor.jsonl", "race-shooter.jsonl")
            for line in (HERE / "per-game" / name).read_text().splitlines()]
    return [(r["p1"], r["p2"], r["stage"], r["seed"], *r["collected"]) for r in rows]


def table(games, title):
    """Per player and opponent: games, points a game for and against, won-drawn-lost."""
    acc = collections.defaultdict(lambda: [0, 0, 0, 0, 0, 0])  # games, for, against, won, drawn, lost
    for p1, p2, _, _, a, b in games:
        for me, them, mine, theirs in ((p1, p2, a, b), (p2, p1, b, a)):
            key = (me, "itself" if me == them else them)
            row = acc[key]
            row[0] += 1
            row[1] += mine
            row[2] += theirs
            row[3 if mine > theirs else 4 if mine == theirs else 5] += 1
    lines = [f"### {title}", "", "| Player | Against | Games | Points a game | Opponent's points | Won-drawn-lost |",
             "|---|---|---|---|---|---|"]
    for (me, them), (n, f, a, w, d, l) in sorted(acc.items()):
        lines.append(f"| {NAMES[me]} | {NAMES.get(them, them)} | {n} | {f / n:.1f} | {a / n:.1f} | {w}-{d}-{l} |")
    return "\n".join(lines) + "\n"


def main():
    models, script = model_games(), script_games()
    assert len(models) == 120, len(models)  # 96 between different models, 24 self-play (variation 6)
    assert len(script) == 112, len(script)  # 64 scripted games, 48 with the shooting script
    text = [table(models, "The models (Table V4 games and the self-play of variation 6)"),
            table(script, "The scripts, on the same 8 maps and variations 6 and 7, same rules")]
    text.append(margins(script))
    vs = versus_script_games()
    if vs:
        assert len(vs) == 64, len(vs)
        text.append(table(vs, "The models against the text-following script, both sides, same games and rules")
                    + margins(vs))
    # Self-play side split: without fair pickups, P1 takes a power-up both tanks touch in the same frame.
    for name in NAMES:
        own = [g for g in models + script if g[0] == g[1] == name]
        if own:
            text.append(f"{NAMES[name]} against itself: P1 won {sum(g[4] > g[5] for g in own)}, P2 won "
                        f"{sum(g[4] < g[5] for g in own)}, drawn {sum(g[4] == g[5] for g in own)} of {len(own)} games\n")
    text.append("(In the tables a game against itself counts once from each side.)\n")
    out = "\n".join(text)
    (HERE / "comparison.md").write_text(out)
    print(out)


if __name__ == "__main__":
    main()
