"""The hunting scripts against the careful script and the models on Table 1's 105 games, map as the unit, with a replay check of every game.
Usage: hunter_compare.py RUNS_DIR GAMES.jsonl... -- PER_GAME_CSV CODE_PYTHON_DIR COMPARE_PY_DIR [OUT.md]"""
import collections, csv, json, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

cut = sys.argv.index("--")
runs, files = Path(sys.argv[1]), sys.argv[2:cut]
per_game, code, tools = sys.argv[cut + 1:cut + 4]
sys.path[:0] = [code, tools]
from battle_city_bench.llm.replay import verify_log
from compare import boot, sign_flip


def check(log):
    recs = [json.loads(x) for x in (runs / log).read_text().splitlines() if x.strip()]
    plans = collections.Counter((r["decision"].get("plan") or "?").rstrip(".") for r in recs if r.get("type") == "turn")
    return len(verify_log(runs / log)), plans


if __name__ == "__main__":
    table = collections.defaultdict(dict)
    for r in csv.DictReader(open(per_game)):
        if r["table"] == "common105":
            table[r["player"]][(int(r["map"]), int(r["variation"]))] = {"won": r["result"] == "won", "eagle": r["result"] == "eagle", "kills": int(r["kills"]), "lives": int(r["lives_lost"])}
    L = ["# Does hunting explain the top models' lead?", ""]
    rows, notes = {}, []
    for f in files:
        games = [json.loads(x) for x in open(f)]
        name = "Hunting script" if games[0]["policy"] == "hunt" else "Hunting script, firing as it drives"
        rows[name] = {(g["stage"], g["seed"]): {"won": g["result"] == "won", "eagle": g["result"] == "eagle", "kills": g["kills"], "lives": g["lives_lost"]} for g in games}
        with ProcessPoolExecutor(8) as pool:
            out = list(pool.map(check, [g["log"] for g in games]))
        plans = sum((c for _, c in out), collections.Counter())
        total = sum(plans.values())
        notes.append(f"- {name}: {len(games)} games, replay problems {sum(p for p, _ in out)}. Share of answers: " + ", ".join(f"{k} {100 * v / total:.0f}%" for k, v in plans.most_common()) + ".")
    show = {**rows, "Hint follower, careful (baseline)": table["Hint follower, careful (baseline)"], "Turret (baseline)": table["Turret (baseline)"], "Claude Opus 5.5": table["Claude Opus 5.5"], "gpt-6.1-sol": table["gpt-6.1-sol"],
            "gpt-6-luna": table["gpt-6-luna"], "Claude Haiku 5.5": table["Claude Haiku 5.5"], "Claude Sonnet 5.5": table["Claude Sonnet 5.5"]}
    keys = sorted(next(iter(rows.values())))
    assert len(keys) == 105
    L += ["| Player | Wins | Eagle lost | Kills / game | Lives lost / game |", "|---|---|---|---|---|"]
    for name, g in show.items():
        L.append(f"| {name} | {sum(g[k]['won'] for k in keys)} | {sum(g[k]['eagle'] for k in keys)} | {sum(g[k]['kills'] for k in keys) / 105:.1f} | {sum(g[k]['lives'] for k in keys) / 105:.2f} |")
    L += ["", "## Paired, map as the unit", "", "| Comparison | Wins / game (95%), p | Kills / game (95%), p | Eagle lost / game (95%), p |", "|---|---|---|---|"]
    for a in rows:
        for b in ("Hint follower, careful (baseline)", "Claude Opus 5.5", "gpt-6.1-sol", "gpt-6-luna", "Claude Haiku 5.5", "Claude Sonnet 5.5"):
            cells = []
            for field in ("won", "kills", "eagle"):
                by = collections.defaultdict(list)
                for k in keys:
                    by[k[0]].append(float(show[a][k][field]) - float(show[b][k][field]))
                lo, hi = boot(by)
                cells.append(f"{sum(map(sum, by.values())) / 105:+.3f} ({lo:+.3f} to {hi:+.3f}), p {sign_flip([sum(v) for v in by.values()]):.4f}")
            L.append(f"| {a} vs {b} | " + " | ".join(cells) + " |")
    L += ["", "## Checks", ""] + notes
    text = "\n".join(L) + "\n"
    if len(sys.argv) > cut + 4:
        Path(sys.argv[cut + 4]).write_text(text)
    print(text)
