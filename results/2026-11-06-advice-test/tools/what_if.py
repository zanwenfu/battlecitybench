"""What if the same answers, at the same frames, had held the gun on, or never driven? Free: the engine replays each real-time game with
its logged orders changed by rule. Not a prediction of what a model would do: it wouldn't choose the same later orders once the game
differs. It only prices firing and staying home for these answers, at this timing. Exploratory.
Usage: what_if.py CODE_DIR OUT_DIR [WORKERS] [MAX_GAMES] (run with the code's own Python). Writes per-game.jsonl and what_if.md."""
import glob
import json
import random
import statistics as st
import sys
import tarfile
from multiprocessing import Pool
from pathlib import Path

code, out = Path(sys.argv[1]), Path(sys.argv[2])
workers = int(sys.argv[3]) if len(sys.argv) > 3 else 14
sys.path.insert(0, str(code / "python"))

from battle_city_bench.env import BattleCityEnv  # noqa: E402
from battle_city_bench.llm.prompt import my_tank  # noqa: E402
from battle_city_bench.llm.replay import _reset  # noqa: E402

DRIVE = ("up", "down", "left", "right")
MEDIUM = {"opus": "Opus", "sol": "Sol", "luna": "Luna", "haiku": "Haiku", "sonnet": "Sonnet", "glm5": "GLM 5", "jev": "Jev"}
LOW = {"Opus, low": ("rtl-a2-opus", "rtl-bo-opus"), "Sol, low": ("rtl-a-sol", "rtl-bs-sol"), "Luna, low": ("rtl-a-luna", "rtl-bl-luna"), "Haiku, low": ("rtl-a2-haiku", "rtl-bh-haiku")}
VARIANTS = ("as logged", "gun on", "no driving", "no driving, gun on", "stands, faces up, gun on")


def tasks():
    found = []
    for m, name in MEDIUM.items():
        archive = code / ("results/2026-11-02-jev/logs/rt35-jev.tar.xz" if m == "jev" else f"results/2026-11-02-realtime/logs/rt35-{m}.tar.xz")
        with tarfile.open(archive) as t:
            found += [(name, str(archive), x.name) for x in t.getmembers() if x.isfile() and x.name.endswith(".jsonl")]
    low = code / "results/2026-11-05-realtime-low"
    for name, labels in LOW.items():
        wanted = {Path(g["log"]).name for label in labels for g in json.loads((low / "sweeps" / f"{label}.json").read_text())["games"]}
        for archive in glob.glob(str(low / "logs/*.tar.xz")):
            with tarfile.open(archive) as t:
                found += [(name, archive, x.name) for x in t.getmembers() if x.isfile() and Path(x.name).name in wanted]
    return found


def final_facing(a, me):
    if a.get("face"):
        return a["face"]
    if a.get("move") in DRIVE:
        return a["move"]
    return me["direction"] if me else None


def safe(obs, direction):
    """False if a shot that way from where the tank stands now hits its own eagle first."""
    me = my_tank(obs)
    return not (me and direction and me["sight"][direction]["kind"] == "eagle")


def change(action, variant, obs):
    a = dict(action)
    me = my_tank(obs)
    if variant in ("no driving", "no driving, gun on"):
        direction = final_facing(a, me)
        a = {"move": "stop", "fire": a.get("fire", False)}
        if direction:
            a["face"] = direction
        if not safe(obs, direction):
            a["fire"] = False
    if variant in ("gun on", "no driving, gun on"):
        direction = final_facing(a, me)
        a["fire"] = safe(obs, direction)
    if variant == "stands, faces up, gun on":
        a = {"move": "stop", "face": "up", "fire": True}
    return a


def play(task):
    player, archive, member, variant = task
    with tarfile.open(archive) as t:
        recs = [json.loads(line) for line in t.extractfile(member).read().decode().splitlines() if line.strip()]
    config = next(r for r in recs if r["type"] == "config")
    summary = next(r for r in recs if r["type"] == "summary")
    inputs = {r["tick"]: r["action"] for r in recs if r["type"] == "input" and r.get("player", 0) == 0}
    logged_end = summary["end_tick"]
    kills = deaths = shots = by_end = 0
    info = {}
    done = False
    with BattleCityEnv() as env:
        obs = _reset(env, config, 1)
        for tick in sorted(inputs):
            if done:
                break
            if tick > obs["tick"]:
                obs, _, terminated, truncated, info = env.step([None], ticks=tick - obs["tick"])
                done = terminated or truncated
                for ev in info["events"][:1]:
                    kills += sum(ev["kills"].values()); deaths += ev["deaths"]; shots += ev["shots"]
                by_end = kills if obs["tick"] <= logged_end else by_end
            if done or obs["tick"] != tick:
                break
            action = inputs[tick] if variant == "as logged" else change(inputs[tick], variant, obs)
            obs, _, terminated, truncated, info = env.step([action], ticks=1)
            done = terminated or truncated
            for ev in info["events"][:1]:
                kills += sum(ev["kills"].values()); deaths += ev["deaths"]; shots += ev["shots"]
            by_end = kills if obs["tick"] <= logged_end else by_end
        # The log's orders have run out. As logged, the game ends where it ended; otherwise the last order holds to the game's natural end.
        stop_at = logged_end if variant == "as logged" else int(config.get("max_seconds", 180) * 60)
        while not done and obs["tick"] < stop_at:
            step = min(60, stop_at - obs["tick"])
            if variant != "as logged" and obs["tick"] < logged_end:
                step = min(step, logged_end - obs["tick"])
            obs, _, terminated, truncated, info = env.step([None], ticks=step)
            done = terminated or truncated
            for ev in info["events"][:1]:
                kills += sum(ev["kills"].values()); deaths += ev["deaths"]; shots += ev["shots"]
            by_end = kills if obs["tick"] <= logged_end else by_end
    logged = summary["kills"] if isinstance(summary["kills"], int) else sum(summary["kills"].values())
    return {"player": player, "stage": int(config["stage"]), "seed": config["seed"], "variant": variant, "kills": kills, "kills_by_logged_end": by_end, "logged_kills": logged, "result": info.get("result"), "won": info.get("result") == "won", "deaths": deaths, "shots": shots, "end": obs["tick"], "logged_end": logged_end}


def boot(by_map, n=4000):
    rng, maps = random.Random(0), sorted(by_map)
    means = sorted(st.mean(by_map[rng.choice(maps)] for _ in maps) for _ in range(n))
    return means[int(0.025 * n)], means[int(0.975 * n) - 1]


if __name__ == "__main__":
    games = tasks()
    if len(sys.argv) > 4:
        games = games[:int(sys.argv[4])]
    work = [g + (v,) for g in games for v in VARIANTS]
    with Pool(workers) as pool:
        rows = pool.map(play, work, chunksize=3)
    out.mkdir(parents=True, exist_ok=True)
    (out / "per-game.jsonl").write_text("".join(json.dumps(r) + "\n" for r in rows))
    bad = [r for r in rows if r["variant"] == "as logged" and (r["kills"] != r["logged_kills"] or r["end"] != r["logged_end"])]
    index = {(r["player"], r["stage"], r["variant"]): r for r in rows}
    names = list(dict.fromkeys(r["player"] for r in rows))
    L = ["# What if the same answers had held the gun on, or never driven?", "", "The engine replays each real-time game with the logged orders changed by rule, at the same frames. Exploratory: a model wouldn't choose the same later orders once the game differs, and after the log's last order the last order holds. Fire is left off when that way hits the tank's own eagle, as seen when the order lands. Differences are against the game as logged, paired by map, 95% by map.", "",
         f"{len(games)} games x {len(VARIANTS)} versions. As logged reproduces the log's kills and end frame in {len(games) - len(bad)} of {len(games)}.", ""]
    L += ["| Player | As logged, kills | " + " | ".join(f"{v}" for v in VARIANTS[1:]) + " |", "|---|---|" + "---|" * (len(VARIANTS) - 1)]
    for name in names:
        maps = sorted(r["stage"] for r in rows if r["player"] == name and r["variant"] == "as logged")
        base = [index[(name, m, "as logged")]["kills"] for m in maps]
        cells = []
        for v in VARIANTS[1:]:
            d = {m: index[(name, m, v)]["kills"] - index[(name, m, "as logged")]["kills"] for m in maps}
            lo, hi = boot(d)
            vals = [index[(name, m, v)] for m in maps]
            cells.append(f"{st.mean(r['kills'] for r in vals):.2f} ({st.mean(d.values()):+.2f}, {lo:+.2f} to {hi:+.2f}); wins {sum(r['won'] for r in vals)}, eagle {sum(r['result'] == 'eagle' for r in vals)}")
        L.append(f"| {name} | {st.mean(base):.2f} | " + " | ".join(cells) + " |")
    L += ["", "Kills counted only up to the frame the logged game ended, so no credit for frames after the log's orders ran out:", "", "| Player | As logged | " + " | ".join(VARIANTS[1:]) + " |", "|---|---|" + "---|" * (len(VARIANTS) - 1)]
    for name in names:
        maps = sorted(r["stage"] for r in rows if r["player"] == name and r["variant"] == "as logged")
        L.append(f"| {name} | " + " | ".join(f"{st.mean(index[(name, m, v)]['kills_by_logged_end'] for m in maps):.2f}" for v in VARIANTS) + " |")
    text = "\n".join(L) + "\n"
    (out / "what_if.md").write_text(text)
    print(text)
    for r in bad[:10]:
        print("DIFFERS", {k: r[k] for k in ("player", "stage", "kills", "logged_kills", "end", "logged_end")})
