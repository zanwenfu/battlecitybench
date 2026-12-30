"""How much of each real-time game the player's order had the gun firing, against its kills. Reads the archived logs; no model and no key.
Exploratory: the blind review of 6 Nov noticed this in the logs, so it isn't a planned test.
Run from the repo root: firing.py OUT_DIR. Writes OUT_DIR/per-game.jsonl and OUT_DIR/firing.md."""
import collections, glob, importlib.util, json, sys, tarfile
from pathlib import Path

spec = importlib.util.spec_from_file_location("stats", "results/2026-11-04-statistics/tools/stats.py")
rank_stats = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rank_stats)
out = Path(sys.argv[1])
out.mkdir(parents=True, exist_ok=True)
MODELS = {"Opus, medium": ["rt35-opus"], "Sol, medium": ["rt35-sol"], "Luna, medium": ["rt35-luna"], "Haiku, medium": ["rt35-haiku"], "Sonnet, medium": ["rt35-sonnet"], "GLM 5, none set": ["rt35-glm5"], "Jev, none": ["rt35-jev"],
          "Opus, low": ["rtl-a2-opus", "rtl-bo-opus"], "Sol, low": ["rtl-a-sol", "rtl-bs-sol"], "Luna, low": ["rtl-a-luna", "rtl-bl-luna"], "Haiku, low": ["rtl-a2-haiku", "rtl-bh-haiku"]}
DELAYS = (15, 30, 60, 120, 240, 480, 960)
OTHERS = {f"Search, free thinking, {n / 60:g} s": [f"search-fair-delay-{n}"] for n in DELAYS} | {f"Search, limited thinking, {n / 60:g} s": [f"rt-budget-{n}"] for n in DELAYS} | {f"Search, rules only, limited, {n / 60:g} s": [f"rt-rules-{n}"] for n in DELAYS}
OTHERS |= {f"Search on {name}'s delays": [f"rt-seq-{name}"] for name in ("opus", "sol", "luna", "haiku", "sonnet", "glm5", "jev", "opus-low", "sol-low", "luna-low", "haiku-low")}


def game(lines):
    recs = [json.loads(x) for x in lines if x.strip()]
    s = recs[-1]
    end = s.get("end_tick") or recs[-2].get("tick")
    inputs = [r for r in recs if r.get("type") == "input"]
    firing, moving = 0, 0
    for r, nxt in zip(inputs, inputs[1:] + [{"tick": end}]):
        firing += (nxt["tick"] - r["tick"]) * bool(r["action"].get("fire"))
        moving += (nxt["tick"] - r["tick"]) * (r["action"].get("move") in ("up", "down", "left", "right"))
    kills = s["kills"] if isinstance(s["kills"], int) else sum(s["kills"].values())
    return {"stage": int(s["stage"]), "seed": s["seed"], "result": s["result"], "kills": kills, "end_tick": end, "fire_share": firing / end, "fire_after_first": firing / max(1, end - inputs[0]["tick"]) if inputs else 0.0, "drive_order_share": moving / end, "answers": len(inputs), "first_answer_s": (inputs[0]["tick"] / 60 if inputs else end / 60)}


def read_sets(sets):
    found = {}
    for name, labels in sets.items():
        rows = []
        for label in labels:
            folder = Path(glob.glob(f"results/*/sweeps/{label}.json")[0]).parents[1]
            wanted = {Path(g["log"]).name for g in json.loads((folder / "sweeps" / f"{label}.json").read_text())["games"]}
            for archive in (folder / "logs").glob("*.tar.xz"):
                if not (archive.stem.removesuffix(".tar") == label or label.startswith("rtl-")):
                    continue
                with tarfile.open(archive) as t:
                    for m in t.getmembers():
                        if m.isfile() and Path(m.name).name in wanted:
                            rows.append(game(t.extractfile(m).read().decode().splitlines()) | {"player": name})
        rows = [r for r in rows if r["result"] != "error"]
        found[name] = {r["stage"]: r for r in rows}
        assert len(found[name]) == 35, (name, len(found[name]))
    return found


players = read_sets(MODELS) | read_sets(OTHERS)
with tarfile.open("results/2026-11-05-realtime-delay/logs/delay-curve.tar.xz") as t:
    for m in t.getmembers():
        base = Path(m.name).name
        if m.isfile() and base.startswith("delay-"):
            policy, delay = base.split("_")[0].removeprefix("delay-").rsplit("-", 1)
            players.setdefault(f"{'Never-moving tank' if policy == 'turret' else 'Careful script'}, {delay}", {})
            r = game(t.extractfile(m).read().decode().splitlines())
            players[f"{'Never-moving tank' if policy == 'turret' else 'Careful script'}, {delay}"][r["stage"]] = r | {"player": policy}
(out / "per-game.jsonl").write_text("".join(json.dumps(r | {"player": name}) + "\n" for name, g in players.items() for r in g.values()))

mean = lambda xs: sum(xs) / len(xs)
models = list(MODELS)
map_mean = {m: mean([players[n][m]["kills"] for n in models]) for m in range(1, 36)}
L = ["# The gun in real time: how much of a game the order had it firing", "",
     "Exploratory. Fire share is frames under an order with fire on, over the game's frames; the frames before the first answer count as not firing, so a long game raises it for any player, even the tank that always fires. So the second share and the correlations that matter count only from the first answer on. Rank correlations across a player's 35 games (one game a map).", "",
     "| Player | Kills / game | Fire share, whole game | Fire share, after first answer | Drive order share | Answers / game | First answer, s | Whole-game share with kills | After-first share with kills | ...with kills, map mean removed | ...with kills a minute |", "|---|---|---|---|---|---|---|---|---|---|---|"]
order = lambda name: (name not in models, float(name.rsplit(" ", 1)[1].rstrip("s")) if name.split(",")[0] in ("Never-moving tank", "Careful script") else 0)
for name in sorted(players, key=order):
    g = [players[name][m] for m in range(1, 36)]
    fs, fa, ks = [r["fire_share"] for r in g], [r["fire_after_first"] for r in g], [r["kills"] for r in g]
    corr = lambda xs, ys: "-" if max(xs) - min(xs) < 0.02 or len(set(ys)) == 1 else f"{rank_stats.spearman(xs, ys):+.2f}"
    L.append(f"| {name} | {mean(ks):.2f} | {mean(fs):.2f} | {mean(fa):.2f} | {mean([r['drive_order_share'] for r in g]):.2f} | {mean([r['answers'] for r in g]):.1f} | {mean([r['first_answer_s'] for r in g]):.1f} | {corr(fs, ks)} | {corr(fa, ks)} | {corr(fa, [r['kills'] - map_mean[r['stage']] for r in g])} | {corr(fa, [r['kills'] / (r['end_tick'] / 3600) for r in g])} |")
L += ["", f"Across the 11 model settings, rank correlation of mean after-first fire share with mean kills: {rank_stats.spearman([mean([players[n][m]['fire_after_first'] for m in range(1, 36)]) for n in models], [mean([players[n][m]['kills'] for m in range(1, 36)]) for n in models]):+.2f}."]
text = "\n".join(L) + "\n"
(out / "firing.md").write_text(text)
print(text)
