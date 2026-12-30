"""The real-time advice test, read as research_notes/analysis_plan_advice_test_2026-11-06.md fixes in advance: no advice minus current,
paired by map, the map as the unit. No model and no key: archived logs, replayed frame by frame for what the tank really did.
Usage: compare_advice.py CODE_DIR OUT_DIR[,OUT_DIR...] [REPORT.md] (run with the code's own Python). Each OUT_DIR holds logs and sweeps/ of adv-* sweeps."""
import importlib.util
import json
import sys
import tarfile
from multiprocessing import Pool
from pathlib import Path

code = Path(sys.argv[1])
sys.path.insert(0, str(code / "python"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from frames import play_frames  # noqa: E402

spec = importlib.util.spec_from_file_location("hints_compare", code / "results/2026-11-04-hints-off/tools/compare.py")
stats = importlib.util.module_from_spec(spec)
spec.loader.exec_module(stats)
spec = importlib.util.spec_from_file_location("rank_stats", code / "results/2026-11-04-statistics/tools/stats.py")
rank_stats = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rank_stats)
NAMES = {"haiku": "Claude Haiku 5.5", "luna": "gpt-6-luna", "sol": "gpt-6.1-sol"}
BOUND = 2.0  # kills: about half the smallest gap to the tank
FIRE_MIN, FAR_MIN = 0.05, 0.5  # the smallest behaviour change that counts: 5 points of the game with no fire order, half a cell from the start
FAILED = ("error", "stopped", "cost_limit", "invalid")
mean = lambda xs: sum(xs) / len(xs) if xs else float("nan")


def read_game(recs):
    s = recs[-1]
    f = play_frames(recs)
    alive = max(1, f["alive"])
    return {"kills": f["kills"], "won": bool(s.get("won")), "eagle": s.get("result") == "eagle", "lives": s.get("deaths", 0), "answers": f["answers"], "latency": s.get("mean_latency_s") or 0.0, "cost": s.get("total_cost_usd") or 0.0, "seconds": f["end"] / 60,
            "no_fire": 1 - f["fire_order"] / alive, "far": f["far_cells"] / alive, "moving": f["moving"] / alive, "still_fire": f["still_fire"] / alive, "still_no_fire": f["still_no_fire"] / alive, "shots_min": f["shots"] / (alive / 3600), "same_as_log": f["kills"] == f["replay_kills"] and f["end"] == f["last_tick"]}


def load(task):
    model, arm, path = task
    recs = [json.loads(line) for line in Path(path).read_text().splitlines() if line.strip()]
    return (model, arm, int(recs[0]["stage"]), recs[-1].get("result"), read_game(recs) if recs[-1].get("type") == "summary" and recs[-1].get("result") not in FAILED else None, path)


def load_old(task):
    model, archive, member = task
    with tarfile.open(archive) as t:
        recs = [json.loads(line) for line in t.extractfile(member).read().decode().splitlines() if line.strip()]
    return model, int(recs[0]["stage"]), read_game(recs)


if __name__ == "__main__":
    work = []
    for folder in sys.argv[2].split(","):
        out = Path(folder)
        for path in sorted((out / "sweeps").glob("adv-*.json")):
            manifest = json.loads(path.read_text())
            _, _, model, arm, _ = manifest["label"].rsplit("-", 4)
            work += [(model, arm, str(out / g["log"])) for g in manifest["games"]]
    with Pool(15) as pool:
        loaded = pool.map(load, work, chunksize=2)
        old_work = []
        for model in {m for m, _, _ in work}:
            archive = code / f"results/2026-11-02-realtime/logs/rt35-{model}.tar.xz"
            with tarfile.open(archive) as t:
                old_work += [(model, str(archive), x.name) for x in t.getmembers() if x.isfile() and x.name.endswith(".jsonl")]
        old_games = pool.map(load_old, old_work, chunksize=2)
    arms, failed = {}, []
    for model, arm, stage, result, game, path in loaded:
        if game is None:
            failed.append(f"{model} {arm} map {stage}: {result}")
        elif stage in arms.setdefault(model, {}).setdefault(arm, {}):
            raise SystemExit(f"{model} {arm} map {stage} was played twice and neither failed: {path}")
        else:
            arms[model][arm][stage] = game
    L = ["# The real-time advice test", "", "Read as the plan fixes in advance. No advice minus current, paired by map; 95% ranges resample maps; exact sign-flip tests on per-map sums; Holm over the models. What the tank did comes from replaying each log frame by frame.", ""]
    L.append(f"Games with no result, left out and listed: {len(failed)}." + ("".join(f" {x}." for x in failed)))
    L += ["", "| Model | Maps | Kills, current | Kills, no advice | Difference (95% by map) | p | Holm | Wins | Eagle lost | Lives lost | Game s | s an answer | Answers a game | $ a game |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    per_map, rows, ps = {}, [], []
    for model in NAMES:
        if model not in arms:
            continue
        cur, noa = arms[model].get("cur", {}), arms[model].get("noa", {})
        common = sorted(set(cur) & set(noa))
        d = {m: [noa[m]["kills"] - cur[m]["kills"]] for m in common}
        for m in common:
            per_map.setdefault(m, {})[model] = (cur[m], noa[m])
        p = stats.sign_flip([d[m][0] for m in common]) if common else float("nan")
        ps.append(p)
        rows.append((model, cur, noa, common, d, p))
    adjusted = stats.holm(ps) if ps else []
    for (model, cur, noa, common, d, p), h in zip(rows, adjusted):
        lo, hi = stats.boot(d) if common else (float("nan"),) * 2
        get = lambda arm, key: mean([arm[m][key] for m in common])
        pair = lambda key, form: f"{get(cur, key):{form}}, {get(noa, key):{form}}"
        L.append(f"| {NAMES[model]} | {len(common)} | {get(cur, 'kills'):.2f} | {get(noa, 'kills'):.2f} | {get(noa, 'kills') - get(cur, 'kills'):+.2f} ({lo:+.2f} to {hi:+.2f}) | {p:.3f} | {h:.3f} | {sum(cur[m]['won'] for m in common)}, {sum(noa[m]['won'] for m in common)} | {sum(cur[m]['eagle'] for m in common)}, {sum(noa[m]['eagle'] for m in common)} | {pair('lives', '.2f')} | {pair('seconds', '.1f')} | {pair('latency', '.1f')} | {pair('answers', '.1f')} | {pair('cost', '.3f')} |")
    complete = {m: v for m, v in per_map.items() if len(v) == len(rows)}
    pooled_diff = lambda key: {m: [mean([noa_[key] - cur_[key] for cur_, noa_ in v.values()])] for m, v in complete.items()}
    verdict = "No maps with both versions yet."
    L += ["", "## Did the edit change behaviour?", "", "Share of frames from the first answer on, while alive, from the replay. No fire order: the gun is off. Cells from start: how far the tank is from where it starts.", "",
          "| Model | Version | Moving | Still, gun on | Still, gun off | No fire order | Shots a minute | Cells from start |", "|---|---|---|---|---|---|---|---|"]
    for model, cur, noa, common, d, p in rows:
        for arm, data in (("current", cur), ("no advice", noa)):
            get = lambda key: mean([data[m][key] for m in common])
            L.append(f"| {NAMES[model]} | {arm} | {100 * get('moving'):.0f}% | {100 * get('still_fire'):.0f}% | {100 * get('still_no_fire'):.0f}% | {100 * get('no_fire'):.0f}% | {get('shots_min'):.0f} | {get('far'):.1f} |")
    if complete:
        kills = pooled_diff("kills")
        lo, hi = stats.boot(kills)
        centre = mean([v[0] for v in kills.values()])
        p = stats.sign_flip([v[0] * len(rows) for v in kills.values()])
        no_fire, far = pooled_diff("no_fire"), pooled_diff("far")
        nf, fa = mean([v[0] for v in no_fire.values()]), mean([v[0] for v in far.values()])
        nf_lo, nf_hi = stats.boot(no_fire)
        fa_lo, fa_hi = stats.boot(far)
        moved_fire = nf_hi < 0 and nf <= -FIRE_MIN
        moved_far = fa_hi < 0 and fa <= -FAR_MIN
        behaviour = moved_fire or moved_far
        L += ["", f"Pooled, no advice minus current: no fire order {100 * nf:+.1f} points (95% by map {100 * nf_lo:+.1f} to {100 * nf_hi:+.1f}); cells from start {fa:+.2f} ({fa_lo:+.2f} to {fa_hi:+.2f}). Behaviour moved, as the plan defines it: {'yes' if behaviour else 'no'} (gun {'yes' if moved_fire else 'no'}, position {'yes' if moved_far else 'no'}).",
              "", f"**Main measure, pooled over {len(rows)} models with equal weight, {len(complete)} maps: {centre:+.2f} kills (95% by map {lo:+.2f} to {hi:+.2f}), p {p:.3f}.**"]
        if hi < 0:
            verdict = "**The advice helped:** removing it clearly lowered kills."
        elif lo > 0:
            verdict = "**The advice hurt:** removing it clearly raised kills." if behaviour else "**Can't tell:** kills clearly rose, but behaviour didn't move as the plan defines it, so the rise can't be put down to the advice."
        elif not behaviour:
            verdict = "**The edit didn't take:** behaviour didn't move as the plan defines it, so the kills say nothing about the advice."
        elif hi < BOUND:
            verdict = f"**The advice isn't a main cause of the gap to the tank** (the pooled range includes 0 and ends below +{BOUND:g} kills, and behaviour moved)."
        else:
            verdict = "**Can't tell:** behaviour moved, but the pooled range includes 0 and reaches +2 kills or more."
    L += ["", "## Reading, as the plan fixes it", "", verdict, ""]
    L += ["## A first repeat of model games: the current version against Table 6", "", "Same maps and variation, a different day; Sol and Luna have their rules cached here and didn't in Table 6, and Haiku runs on a different account's key. So this is a partial repeat.", "",
          "| Model | Maps | Table 6 kills | Current, now | Difference (95% by map) | Rank correlation of kills over maps | Same kills on a map |", "|---|---|---|---|---|---|---|"]
    old = {}
    for model, stage, game in old_games:
        old.setdefault(model, {})[stage] = game
    for model, cur, noa, common, d, p in rows:
        both = sorted(set(old.get(model, {})) & set(cur))
        if not both:
            continue
        diff = {m: [cur[m]["kills"] - old[model][m]["kills"]] for m in both}
        lo, hi = stats.boot(diff)
        a, b = [old[model][m]["kills"] for m in both], [cur[m]["kills"] for m in both]
        rho = rank_stats.spearman(a, b) if len(both) > 2 and len(set(a)) > 1 and len(set(b)) > 1 else float("nan")
        L.append(f"| {NAMES[model]} | {len(both)} | {mean(a):.2f} | {mean(b):.2f} | {mean(b) - mean(a):+.2f} ({lo:+.2f} to {hi:+.2f}) | {rho:+.2f} | {sum(x == y for x, y in zip(a, b))} |")
    L += ["", f"Replays matching the log: {sum(g['same_as_log'] for model in arms for arm in arms[model].values() for g in arm.values())} of {sum(len(arm) for model in arms for arm in arms[model].values())}."]
    text = "\n".join(L) + "\n"
    if len(sys.argv) > 3:
        Path(sys.argv[3]).write_text(text)
    print(text)
