"""Limited bullets: how much the rule's second part, one bullet an answer, could change unchanged play (free: no model,
no key; replays on the engine; exploratory, written after the third round-2 outside review of 10 Nov 2026, which asked
for a bound for each model instead of one taken from the scripts).

    nice -n 10 python3 results/2026-11-09-adaptation/tools/one_bullet_check.py      # from the repo root; about a minute

The gain from adapting (bullets_counterfactual.py) is measured against cf1, the base game replayed with the stock of 30
alone. The rule also allows one bullet an answer, which the base game cannot be replayed under. That part matters only
through the bullets an answer fires after its first: without them, unchanged play spends its 30 bullets over more
answers. This tool measures it on the same base games (35 maps, variation 6) for the six LLMs and Jev, and on the
scripted players' base games (results/2026-11-04-baselines/logs, the same maps and variation), whose play under the full
rule is known (results/2026-11-08-limited-bullets/scripts.md: full rule minus stock alone, +0.15 to +0.64 kills a game
on the practice variations):
- extra: of the first 30 bullets of each base game, the share fired as a second or later bullet of one answer;
- stretch: answers to the 30th firing answer minus answers to the 30th bullet, a game's extra time under the full rule
  if play did not change;
- cf1 and cf2 (as in bullets_counterfactual.py: cf2 keeps the base game up to its 30th firing answer, plus 3 turns, with
  every bullet), and cf3, the logged answers replayed under the full rule (stock and one bullet an answer). cf3 is the
  base game until the first bullet the limit withholds; after that the logged answers play on in a game that has
  drifted from the one they were given for, so it is neither exact nor a bound.
The scripts are then played again, as programs that see each new state, on the same 35 maps and variation: with no
limit (which must give their logged base games), with the stock alone (which must give cf1, their play not reacting
to the stock) and under the full rule, their true unchanged play under it. Their three estimates are scored against
that truth, on the same games. Scripted games are logged to a scratch folder given as the first argument (default: a
temporary folder), not to runs/.
Writes outputs/one_bullet_check.txt and outputs/one_bullet_check.json beside tools/.
"""
import importlib.util
import json
import sys
import tarfile
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parents[1] / "outputs"
R = ROOT / "results"
sys.path.insert(0, str(ROOT / "python"))
sys.path.insert(0, str(R / "2026-11-08-limited-bullets/tools"))
from battle_city_bench.env import BattleCityEnv  # noqa: E402
from read_paid import TABLE1, records  # noqa: E402

SHORT = {"claude-opus-5-5": "Opus", "global.openai.gpt-6.1-sol": "Sol", "claude-sonnet-5-5": "Sonnet", "claude-haiku-5-5": "Haiku",
         "global.openai.gpt-6-luna": "Luna", "zai.glm-5": "GLM", "jev-1.14.0": "Jev"}
SCRIPTS = {"baseline-hint-safe.tar.xz": "Scripted (careful hint follower)", "baseline-turret.tar.xz": "Turret (never moves)"}
STOCK, FLIGHT = 30, 3
lines = []


def say(text=""):
    lines.append(text)
    print(text)


wanted = {}
for model, label in TABLE1.items():
    manifest = json.loads(next(R.glob(f"*/sweeps/{label}.json")).read_text())
    for g in manifest["games"]:
        if int(g["seed"]) == 6:
            wanted[g["log"]] = (SHORT[model], int(g["stage"]))
games = {}
for archive in sorted(R.glob("*/logs/*.tar.xz")):
    script = SCRIPTS.get(archive.name) if archive.parent.parent.name == "2026-11-04-baselines" else None
    with tarfile.open(archive) as tar:
        for member in tar:
            key = None
            if member.name in wanted:
                key = wanted[member.name]
            elif script and member.isfile() and member.name.endswith("_seed6.jsonl"):
                key = (script, int(member.name.rsplit("_stage", 1)[1].split("_", 1)[0]))
            if key and key not in games:
                games[key] = records(tar.extractfile(member).read().decode())
players = list(SHORT.values()) + list(SCRIPTS.values())
assert all(sum(k[0] == p for k in games) == 35 for p in players), {p: sum(k[0] == p for k in games) for p in players}


def kills_of(obs):
    return sum(obs["players"][0]["kills"].values())


def play(env, rows, ammo=None, once=False):
    config = rows[0]
    obs, _ = env.reset(stage=config["stage"], seed=config["seed"], players=config["players"], ticks_per_step=config["decision_ticks"],
                       max_ticks=int(config.get("max_seconds", 180) * 60), text=False,
                       **({"ammo": ammo} if ammo else {}), **({"fire_once": True} if once else {}))
    shots, kills, done = [], [], False
    for turn in (r for r in rows if r["type"] == "turn"):
        obs, _, terminated, truncated, info = env.step([turn["action"]])
        shots.append(info["events"][0]["shots"])
        kills.append(kills_of(obs))
        if terminated or truncated:
            done = True
            break
    extra = 0
    while ammo and not done and extra < 20:
        obs, _, terminated, truncated, info = env.step([{"move": "stop", "fire": False}])
        extra += 1
        done = terminated or truncated
    return shots, kills, kills_of(obs)


per = {}
with BattleCityEnv() as env:
    for (player, stage), rows in sorted(games.items()):
        shots, kills, base = play(env, rows)
        _, _, cf1 = play(env, rows, STOCK)
        _, _, cf3 = play(env, rows, STOCK, once=True)
        total, extra, t30 = 0, 0, None
        for i, s in enumerate(shots):
            take = min(s, STOCK - total)
            extra += max(0, take - (1 if take else 0))
            total += take
            if total >= STOCK:
                t30 = i
                break
        firing = [i for i, s in enumerate(shots) if s > 0]
        f30 = firing[STOCK - 1] if len(firing) >= STOCK else None
        cf2 = base if f30 is None else kills[min(f30 + FLIGHT, len(kills) - 1)]
        per[(player, stage)] = {"bullets": total, "extra": extra, "stretch": (f30 - t30) if t30 is not None and f30 is not None else None,
                                "reaches": t30 is not None, "base": base, "cf1": cf1, "cf2": cf2, "cf3": cf3}

# The scripts played again as programs, on the same maps and variation.
spec = importlib.util.spec_from_file_location("play_ammo", R / "2026-11-08-limited-bullets/tools/play_ammo.py")
play_ammo = importlib.util.module_from_spec(spec)
spec.loader.exec_module(play_ammo)
scratch = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(tempfile.mkdtemp())
truth = {}
for policy, p in (("hint-safe", SCRIPTS["baseline-hint-safe.tar.xz"]), ("turret", SCRIPTS["baseline-turret.tar.xz"])):
    for kind, ammo, once in (("none", None, False), ("stock", STOCK, False), ("full", STOCK, True)):
        for m in range(1, 36):
            r = play_ammo.play((str(ROOT / "python"), str(scratch), policy, ammo, once, m, 6, f"onebullet-{policy}-{kind}_stage{m}_seed6.jsonl"))
            truth[(p, m, kind)] = r["kills"]
    assert all(truth[(p, m, "none")] == per[(p, m)]["base"] for m in range(1, 36)), f"{p}: played again, not its logged base games"
    assert all(truth[(p, m, "stock")] == per[(p, m)]["cf1"] for m in range(1, 36)), f"{p}: the stock alone, played, is not cf1"

say("Limited bullets: the second part of the rule, one bullet an answer, on each player's own base games")
say("(35 maps, variation 6; the scripted players' base games on the same maps and variation).")
say()
say(f"{'Player':34} {'extra of first 30':>18} {'reach 30':>9} {'stretch':>8} {'base':>6} {'cf1':>6} {'cf2':>6} {'cf3':>6} {'cf2-cf1':>8} {'cf3-cf1':>8}")
summary = {}
for p in players:
    rs = [per[(p, m)] for m in range(1, 36)]
    fired = sum(r["bullets"] for r in rs)
    ex = sum(r["extra"] for r in rs) / fired if fired else 0.0
    st = [r["stretch"] for r in rs if r["stretch"] is not None]
    reach = sum(r["reaches"] for r in rs)
    b, c1, c2, c3 = (sum(r[k] for r in rs) / 35 for k in ("base", "cf1", "cf2", "cf3"))
    summary[p] = {"extra_share": ex, "reach30": reach, "stretch_answers": sum(st) / len(st) if st else None, "base": b, "cf1": c1,
                  "cf2": c2, "cf3": c3}
    say(f"{p:34} {ex:17.0%} {reach:6} of 35 {summary[p]['stretch_answers'] or 0:8.1f} {b:6.2f} {c1:6.2f} {c2:6.2f} {c3:6.2f} "
        f"{c2 - c1:+8.2f} {c3 - c1:+8.2f}")
say()
say("extra: share of the first 30 bullets fired as a second or later bullet of one answer. reach 30: games that fired 30")
say("bullets. stretch: mean answers from the 30th bullet to the 30th firing answer, in the games that reach both.")
say()
say("The scripts played again on the same games (checked: with no limit they give their logged base games, and with the")
say("stock alone they give cf1). Their true score under the full rule against the three estimates, kills a game:")
for p in SCRIPTS.values():
    full = sum(truth[(p, m, "full")] for m in range(1, 36)) / 35
    s = summary[p]
    s["full_true"] = full
    say(f"  {p:34} full rule {full:.2f}; cf1 {s['cf1']:.2f} ({s['cf1'] - full:+.2f}), cf2 {s['cf2']:.2f} ({s['cf2'] - full:+.2f}), "
        f"cf3 {s['cf3']:.2f} ({s['cf3'] - full:+.2f}); the limit's true effect, full rule minus stock alone, {full - s['cf1']:+.2f}")
OUT.mkdir(exist_ok=True)
(OUT / "one_bullet_check.txt").write_text("\n".join(lines) + "\n")
(OUT / "one_bullet_check.json").write_text(json.dumps(summary, indent=1) + "\n")
