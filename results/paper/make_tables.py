"""Build the paper's result tables from the archived, validated logs (results/*/logs/*.tar.xz) and the built-in AI
games (results/2026-11-01-allmaps/builtin-ai). Writes tables.md, tables.tex, per_game.csv and per_map.csv here.

Every model game in these tables: turn mode, 30 frames (0.5 s) an answer, 180 s limit, one player, hints on (Table 8 also
plays them with the hints off).
Run from the repo root: .venv/bin/python results/paper/make_tables.py"""
import collections
import csv
import importlib.util
import io
import json
import math
import random
import statistics
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent
BOOT = 10_000

# --- data ------------------------------------------------------------------------------------------------------
logs: dict[str, dict[str, list[dict]]] = collections.defaultdict(dict)  # results folder -> file name -> records
for archive in sorted(ROOT.glob("*/logs/*.tar.xz")):
    with tarfile.open(archive) as tar:
        for member in tar.getmembers():
            if not member.name.endswith(".jsonl"):  # some archives also hold the sweeps' text reports
                continue
            text = tar.extractfile(member).read().decode()
            # By file name (the archives of 8 Nov keep the job's folders, paid/, paid2/...), within the results folder.
            logs[archive.parts[-3]][member.name.rsplit("/", 1)[-1]] = [json.loads(line) for line in text.splitlines() if line.strip()]
manifests, folder_of = {}, {}
for _p in sorted(ROOT.glob("*/sweeps/*.json")):
    manifests[_p.stem], folder_of[_p.stem] = json.loads(_p.read_text()), _p.parts[-3]


def log_of(label: str, name: str) -> list[dict]:
    """A sweep's game log, from the archives of the sweep's own results folder, else from the one other folder that has it.
    Names recur across folders with other games: the repeat of the real-time script games (2026-11-06-search-players,
    script-repeat) reuses the delay curve's names (2026-11-05-realtime-delay) for new plays, and until 9 Nov the tables
    read the later archive's copy for both."""
    own = logs[folder_of[label]]
    if name in own:
        return own[name]
    found = [f for f in logs if name in logs[f]]
    assert found and all(logs[f][name] == logs[found[0]][name] for f in found), (label, name, found)
    return logs[found[0]][name]
validated = set()
for v in ROOT.glob("*/validation.json"):
    validated |= {g["log"] for g in json.loads(v.read_text())["games"] if not g["problems"]}


def model_set(*labels: str) -> dict[tuple[int, int], dict]:
    """(map, variation) -> one game's numbers, from these sweeps' archived logs."""
    out = {}
    for label in labels:
        for g in manifests[label]["games"]:
            assert g["log"] in validated, f"{g['log']} is not a validated game"
            recs = log_of(label, g["log"])
            s = recs[-1]
            if s.get("result") == "stopped":
                continue  # stopped on purpose (32 Opus games on 8 Nov, the key switch); a replay under another label stands in
            assert s["type"] == "summary" and s["result"] in ("won", "dead", "eagle", "timeout"), (g["log"], s.get("result"))
            tok = s["tokens"]
            out[(int(g["stage"]), int(g["seed"]))] = {
                "result": s["result"], "kills": sum(s["kills"].values()), "lives": s["deaths"], "seconds": s["game_seconds"],
                # A real-time game can end before a slow model's first answer: no latency then.
                "answers": s["turns"], "latency": s["mean_latency_s"] or 0.0, "cost": s["total_cost_usd"] or 0.0,
                "output_tokens": tok.get("output_tokens", 0), "invalid": s["invalid_replies"],
                "thinking": sum(bool((r["decision"].get("thinking") or "").strip()) for r in recs if r.get("type") == "turn"),
            }
    return out


builtin = {}
for line in open(ROOT / "2026-11-01-allmaps/builtin-ai/autopilot-maps1-35-variations6-13.jsonl"):
    r = json.loads(line)
    builtin[(int(r["stage"]), int(r["seed"]))] = {"result": r["result"], "kills": r["kills"], "lives": r["lives_lost"],
                                                  "seconds": r["game_seconds"]}

MAIN = {"gpt-6-luna": model_set("luna-v1.2-125"), "Claude Haiku 5.5": model_set("haiku-v1.2-125"),
        "Claude Sonnet 5.5": model_set("sonnet-v1.2-125")}
KEYS = sorted(MAIN["gpt-6-luna"])
assert len(KEYS) == 125 and all(sorted(d) == KEYS for d in MAIN.values())
MAIN = {"Built-in game AI": {k: builtin[k] for k in KEYS}, **MAIN}
# The common set: every map x variations 6-8, played by every player, gpt-6.1-sol included.
SOL = model_set("sol-v1.2-105")
CKEYS = sorted(SOL)
assert CKEYS == sorted((m, v) for m in range(1, 36) for v in (6, 7, 8)) and all(set(CKEYS) <= set(d) for d in MAIN.values())
OPUS = model_set("opus-v1.2")
assert sorted(OPUS) == CKEYS
GLM = model_set("glm5-v1.2")
assert sorted(GLM) == CKEYS
# TypeSafe Jev 1.14: a decision model that writes no text; it answers the move, fire, distance and final turn as typed
# questions over the same rules and turn text (python/battle_city_bench/llm/typesafe.py), so it keeps no plan.
JEV = model_set("jev-v1.2")
assert sorted(JEV) == CKEYS
# Trivial baselines, no model: "idle" never moves or fires; "random" picks a uniformly random move and fire each answer.
# Only the game numbers are kept, so their rows show no answers, latency or cost.
BASELINES = {name: {k: {f: g[f] for f in ("result", "kills", "lives", "seconds")} for k, g in model_set(label).items()}
             for name, label in (("Random moves (baseline)", "baseline-random"), ("Standing still (baseline)", "baseline-idle"))}
# Stronger scripted baselines (2026-11-04, results/2026-11-04-baselines): no model; each reads only the turn text a model
# gets and answers in the models' format. The turret faces up and fires every answer and never moves; the hint followers
# act on the engine hints (tools/play_baselines.py): "careful" skips firing spots an enemy aims at and drives into a line
# of fire (chosen on variations 1-3, not on these games), "literal" takes every hint, "stays home" never leaves for a
# firing spot or a power-up.
BASELINES |= {name: {k: {f: g[f] for f in ("result", "kills", "lives", "seconds")} for k, g in model_set(label).items()}
              for name, label in (("Turret (baseline)", "baseline-turret"),
                                  ("Hint follower, careful (baseline)", "baseline-hint-safe"),
                                  ("Hint follower, literal (baseline)", "baseline-hint"),
                                  ("Hint follower, stays home (baseline)", "baseline-guard"))}
# Players that try answers on exact copies of the game (2026-11-06, results/2026-11-06-search-players): no model and no text; they read the game's state and have the engine as a perfect simulator.
# One knows about the enemies only what the rules text says; one runs the real enemy code without the enemies' current plans; one knows those plans; one also knows the game's random stream, so it sees the future.
BASELINES |= {name: {k: {f: g[f] for f in ("result", "kills", "lives", "seconds")} for k, g in model_set(label).items()}
              for name, label in (("Search, rules text only (baseline)", "search-rules"), ("Search, no enemy plans (baseline)", "search-fair"), ("Search that knows the enemies' plans (baseline)", "search-plans"),
                                  ("Search that sees the future (baseline)", "search-ahead"))}
# The built-in AI deciding only once every 30 frames, the models' pace (tools/autopilot_pace.ts; at one decision a frame
# the same wrapper reproduces every game of builtin-ai/ exactly).
paced = {}
for line in open(ROOT / "2026-11-04-baselines/autopilot-pace/pace30.jsonl"):
    r = json.loads(line)
    paced[(int(r["stage"]), int(r["seed"]))] = {"result": r["result"], "kills": r["kills"], "lives": r["lives_lost"],
                                                "seconds": r["game_seconds"]}
BASELINES["Built-in game AI at the models' pace (baseline)"] = paced
assert all(sorted(d) == CKEYS for d in BASELINES.values())
COMMON = {"Built-in game AI": MAIN["Built-in game AI"], "Claude Opus 5.5": OPUS, "gpt-6.1-sol": SOL,
          **{k: v for k, v in MAIN.items() if k != "Built-in game AI"}, "GLM 5 (open weights)": GLM,
          "TypeSafe Jev 1.14": JEV, **BASELINES}
EFFORT = {"Claude Haiku 5.5, medium": model_set("confirm-v1.2-haiku"), "Claude Haiku 5.5, high": model_set("confirm-v1.2-haiku-high"),
          "Claude Sonnet 5.5, medium": model_set("confirm-v1.2-sonnet"),
          "Claude Sonnet 5.5, high": model_set("confirm-v1.2-sonnet-high-final"),
          "gpt-6-luna, medium": model_set("luna-v1.2-maps1-4")}
EKEYS = sorted(EFFORT["Claude Haiku 5.5, medium"])
assert len(EKEYS) == 32 and all(sorted(d) == EKEYS for d in EFFORT.values())
EFFORT = {"Built-in game AI": {k: builtin[k] for k in EKEYS}, **EFFORT}
PROMPTS = {"v1.2 (locked)": model_set("v1.2-haiku-small"), "v1.3a: + own-tank look-ahead": model_set("v1.3a-small"),
           "v1.3: v1.3a + too close, ice, guard post, don't fire": model_set("v1.3-small"),
           "v1.3b: v1.3a + too close, ice": model_set("v1.3b-small-a", "v1.3b-small-b")}
PKEYS = sorted(PROMPTS["v1.2 (locked)"])
assert len(PKEYS) == 24 and all(sorted(d) == PKEYS for d in PROMPTS.values())
# Team mode: two copies of one model as P1 and P2 (no shared plans), turn mode, every map x variation 6; and the
# built-in AI as a pair (results/2026-11-02-team/autopilot-team-35.jsonl). Kills and lives count both tanks.
def team_set(label: str) -> dict[tuple[int, int], dict]:
    out = {}
    for g in manifests[label]["games"]:
        assert g["log"] in validated, f"{g['log']} is not a validated game"
        s = log_of(label, g["log"])[-1]
        m = s["p2"]
        answers = s["turns"] + m["turns"]
        out[(int(g["stage"]), int(g["seed"]))] = {
            "result": s["result"], "kills": sum(s["kills"].values()) + sum(m["kills"].values()), "lives": s["deaths"] + m["deaths"],
            "seconds": s["game_seconds"], "answers": answers, "cost": s["total_cost_usd"] or 0.0,
            "latency": ((s["mean_latency_s"] or 0) * s["turns"] + (m["mean_latency_s"] or 0) * m["turns"]) / max(1, answers),
            "output_tokens": s["tokens"].get("output_tokens", 0) + m["tokens"].get("output_tokens", 0),
            "invalid": s["invalid_replies"] + m["invalid_replies"]}
    return out


builtin_team = {}
for line in open(ROOT / "2026-11-02-team/autopilot-team-35.jsonl"):
    r = json.loads(line)
    builtin_team[(int(r["stage"]), int(r["seed"]))] = {"result": r["result"], "kills": r["kills"], "lives": r["lives_lost"],
                                                       "seconds": r["game_seconds"]}
TEAMS = {"Built-in game AI": builtin_team, "Claude Haiku 5.5": team_set("team-haiku"), "TypeSafe Jev 1.14": team_set("team-jev")}
TKEYS = [(m, 6) for m in range(1, 36)]
assert all(sorted(d) == TKEYS for d in TEAMS.values())
# Real time (the game doesn't wait; the tank keeps its last order while the model thinks): every map x variation 6.
REALTIME = {"Claude Opus 5.5": model_set("rt35-opus"), "gpt-6.1-sol": model_set("rt35-sol"), "gpt-6-luna": model_set("rt35-luna"),
            "Claude Haiku 5.5": model_set("rt35-haiku"), "Claude Sonnet 5.5": model_set("rt35-sonnet"),
            "GLM 5 (open weights)": model_set("rt35-glm5"), "TypeSafe Jev 1.14": model_set("rt35-jev")}
RKEYS = sorted(REALTIME["Claude Opus 5.5"])
assert RKEYS == [(m, 6) for m in range(1, 36)] and all(sorted(d) == RKEYS for d in REALTIME.values())


# --- statistics ------------------------------------------------------------------------------------------------
def wilson(k: int, n: int) -> tuple[float, float]:
    z = 1.96
    p, d = k / n, 1 + z * z / n
    c, h = (p + z * z / (2 * n)) / d, z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return 100 * (c - h), 100 * (c + h)


def paired(a: dict, b: dict, keys: list, value) -> tuple[float, float, float, int, int]:
    """Mean of value(a) - value(b) over the same games, bootstrap 95% CI, and games where a is better / worse."""
    diffs = [value(a[k]) - value(b[k]) for k in keys]
    rng = random.Random(0)
    means = sorted(sum(rng.choice(diffs) for _ in diffs) / len(diffs) for _ in range(BOOT))
    return (sum(diffs) / len(diffs), means[int(0.025 * BOOT)], means[int(0.975 * BOOT) - 1],
            sum(d > 0 for d in diffs), sum(d < 0 for d in diffs))


won = lambda g: float(g["result"] == "won")
eagle = lambda g: float(g["result"] == "eagle")


def row(name: str, games: dict, keys: list) -> dict:
    gs = [games[k] for k in keys]
    n, w = len(gs), sum(g["result"] == "won" for g in gs)
    lo, hi = wilson(w, n)
    model = "answers" in gs[0]
    answers = sum(g["answers"] for g in gs) if model else 0
    return {
        "name": name, "n": n, "wins": w, "win_pct": 100 * w / n, "ci": (lo, hi),
        "maps1_4": sum(games[k]["result"] == "won" for k in keys if k[0] <= 4), "n1_4": sum(k[0] <= 4 for k in keys),
        "maps5_35": sum(games[k]["result"] == "won" for k in keys if k[0] > 4), "n5_35": sum(k[0] > 4 for k in keys),
        "eagle": sum(g["result"] == "eagle" for g in gs), "dead": sum(g["result"] == "dead" for g in gs),
        "timeout": sum(g["result"] == "timeout" for g in gs),
        "kills": sum(g["kills"] for g in gs) / n, "lives": sum(g["lives"] for g in gs) / n, "seconds": sum(g["seconds"] for g in gs) / n,
        "answers": answers / n if model else None,
        "latency": sum(g["latency"] * g["answers"] for g in gs) / answers if model else None,
        "out_tokens": sum(g["output_tokens"] for g in gs) / answers if model else None,
        "cost_game": sum(g["cost"] for g in gs) / n if model else None, "cost": sum(g["cost"] for g in gs) if model else None,
        "invalid": sum(g["invalid"] for g in gs) if model else None,
    }


common_rows = sorted((row(k, v, CKEYS) for k, v in COMMON.items()), key=lambda r: -r["kills"])
main_rows = sorted((row(k, v, KEYS) for k, v in MAIN.items()), key=lambda r: -r["kills"])
effort_rows = [row(k, v, EKEYS) for k, v in EFFORT.items()]
prompt_rows = [row(k, v, PKEYS) for k, v in PROMPTS.items()]
PAIRS = [("gpt-6-luna", "Claude Haiku 5.5"), ("gpt-6-luna", "Claude Sonnet 5.5"), ("Claude Haiku 5.5", "Claude Sonnet 5.5"),
         ("Built-in game AI", "gpt-6-luna")]
PAIRS = [("Claude Opus 5.5", "Built-in game AI"), ("Claude Opus 5.5", "gpt-6.1-sol"), ("Claude Opus 5.5", "Claude Sonnet 5.5"),
         ("gpt-6.1-sol", "Built-in game AI"), ("gpt-6.1-sol", "gpt-6-luna"), ("gpt-6.1-sol", "Claude Haiku 5.5"),
         ("gpt-6.1-sol", "Claude Sonnet 5.5")] + PAIRS + [
    ("Claude Haiku 5.5", "Random moves (baseline)"), ("Claude Sonnet 5.5", "Random moves (baseline)"),
    ("GLM 5 (open weights)", "Random moves (baseline)"), ("TypeSafe Jev 1.14", "Random moves (baseline)"),
    ("TypeSafe Jev 1.14", "GLM 5 (open weights)")] + [
    (model, base) for base in ("Search, no enemy plans (baseline)", "Hint follower, careful (baseline)", "Turret (baseline)")
    for model in ("Claude Opus 5.5", "gpt-6.1-sol", "gpt-6-luna", "Claude Haiku 5.5", "Claude Sonnet 5.5",
                  "GLM 5 (open weights)", "TypeSafe Jev 1.14")]
pair_rows = [(a, b, paired(COMMON[a], COMMON[b], CKEYS, won), paired(COMMON[a], COMMON[b], CKEYS, eagle),
              paired(COMMON[a], COMMON[b], CKEYS, lambda g: g["kills"])) for a, b in PAIRS]
rt_rows = [(row(k, v, RKEYS), row(k, COMMON[k], RKEYS), paired(v, COMMON[k], RKEYS, lambda g: g["kills"]),
            paired(v, COMMON[k], RKEYS, lambda g: g["lives"] / max(g["seconds"], 1) * 60)) for k, v in REALTIME.items()]
rt_builtin = row("Built-in game AI", COMMON["Built-in game AI"], RKEYS)
team_rows = [(row(k, v, TKEYS), row(k, COMMON[k], TKEYS), paired(v, COMMON[k], TKEYS, won),
              paired(v, COMMON[k], TKEYS, lambda g: g["kills"])) for k, v in TEAMS.items()]
# Fairness, from every real-time answer: applied before its thinking time had passed in game time (the game fell
# behind the wall clock), and requests that were retried (a provider's wait would count as thinking time).
rt_turns = [r for label in ("rt35-opus", "rt35-sol", "rt35-luna", "rt35-haiku", "rt35-sonnet", "rt35-glm5", "rt35-jev")
            for g in manifests[label]["games"] for r in log_of(label, g["log"]) if r["type"] == "turn"]
rt_early = sum(r["decision"]["latency_s"] - (r["tick"] - r["asked_tick"]) / 60 > 0.1 for r in rt_turns)
rt_retried = sum((r["decision"].get("retries") or 0) > 0 for r in rt_turns)
prompt_pairs = [(name, paired(PROMPTS[name], PROMPTS["v1.2 (locked)"], PKEYS, won),
                 paired(PROMPTS[name], PROMPTS["v1.2 (locked)"], PKEYS, eagle)) for name in list(PROMPTS)[1:]]
# Real time at low effort, and scripts with each answer held back a fixed time (no model).
RT_LOW = {"Claude Opus 5.5": model_set("rtl-a2-opus", "rtl-bo-opus"), "gpt-6.1-sol": model_set("rtl-a-sol", "rtl-bs-sol"),
          "gpt-6-luna": model_set("rtl-a-luna", "rtl-bl-luna"), "Claude Haiku 5.5": model_set("rtl-a2-haiku", "rtl-bh-haiku")}
assert all(sorted(d) == RKEYS for d in RT_LOW.values())
rt_low_rows = [(row(k, v, RKEYS), row(k, REALTIME[k], RKEYS), paired(v, REALTIME[k], RKEYS, lambda g: g["kills"])) for k, v in RT_LOW.items()]
DELAYS = collections.defaultdict(dict)
for line in (ROOT / "2026-11-05-realtime-delay/per-game/delay-curve.jsonl").read_text().splitlines():
    r = json.loads(line)
    DELAYS[(r["policy"], r["delay_s"])][r["stage"]] = r
DELAY_S = sorted({d for _, d in DELAYS})
# The search without enemy plans with each answer held back, on a game clock.
# The same search limited to the thinking its delay allows, one that also knows only the rules text, and a plain script that stands and aims.
SEARCH_RUNS = lambda name: [json.loads(line) for line in (ROOT / f"2026-11-06-search-players/per-game/{name}.jsonl").read_text().splitlines()]
for policy, prefix in (("search", "search-fair-delay"), ("limited", "rt-budget"), ("rules", "rt-rules"), ("aim", "rt-aim")):
    for n in (15, 30, 60, 120, 240, 480, 960):
        for r in SEARCH_RUNS(f"{prefix}-{n}"):
            DELAYS[(policy, r["delay_s"])][r["stage"]] = r

# What each row of Table 1 is: a model at one setting, on one route.
BILLED = {"gpt-6.1-sol": 1.22, "gpt-6-luna": 1.15, "GLM 5 (open weights)": 1.20}  # Amazon's bill against our logs (docs/handoff.md); every Table 1 game on these routes predates 5 Nov
SETTINGS = {"Claude Opus 5.5": ("medium", "Anthropic"), "gpt-6.1-sol": ("medium", "Amazon Bedrock"), "gpt-6-luna": ("medium", "Amazon Bedrock"),
            "Claude Haiku 5.5": ("medium", "Anthropic"), "Claude Sonnet 5.5": ("medium", "Anthropic"),
            "GLM 5 (open weights)": ("none sent", "Amazon Bedrock"), "TypeSafe Jev 1.14": ("none sent; another interface, no written plan", "TypeSafe")}


# The hint study: the same games with prompt 1.2-nohints, v1.2 without the engine-computed hints. Its intervals and tests have
# the map as the unit, as in results/2026-11-04-hints-off/tools/compare.py (so the numbers agree with its comparison.md).
_spec = importlib.util.spec_from_file_location("hint_compare", ROOT / "2026-11-04-hints-off/tools/compare.py")
hint_compare = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(hint_compare)
# 8 Nov evening (results/2026-11-08-q1q2, sweeps prefixed q12-) and the final runs (results/2026-11-08-final-runs, fin-):
# Opus and Sol on the other 23 maps, Sonnet, GLM and Jev on the 12 core maps, then Sonnet and Jev on the other 23.
NOHINTS = {"Claude Opus 5.5": model_set("nf-a-opus", "nf-b-opus", "nf-b-opus-b", "q12-q-opus-nh", "q12-q-opus-nh2-v6",
                                        "q12-q-opus-nh2-v7", "q12-q-opus-nh2-v8"),
           "gpt-6.1-sol": model_set("nf-a-sol", "nf-b-sol", "nf-b-sol-b", "q12-q-sol-nh"),
           "gpt-6-luna": model_set("nh-s-luna", "nh-c-luna", "nh-c-luna-b", "nh-d-luna"),
           "Claude Haiku 5.5": model_set("nh-s-haiku", "nh-c-haiku", "nh-c-haiku-b", "nh-d-haiku"),
           "Claude Sonnet 5.5": model_set("q12-s-sonnet-nh", "q12-r-sonnet-nh-a", "q12-r-sonnet-nh-b", "fin-s-sonnet-nh",
                                          "fin-r-sonnet-nh-a", "fin-r-sonnet-nh-b"),
           "GLM 5 (open weights)": model_set("q12-s-glm-nh", "q12-r-glm-nh-a", "q12-r-glm-nh-b"),
           "TypeSafe Jev 1.14": model_set("q12-s-jev-nh", "q12-r-jev-nh-a", "q12-r-jev-nh-b", "fin-s-jev-nh", "fin-r-jev-nh-a",
                                          "fin-r-jev-nh-b")}
HKEYS = sorted(NOHINTS["GLM 5 (open weights)"])  # the 12 core maps x variations 6-8, played by all seven
assert len(HKEYS) == 36 and all(set(HKEYS) <= set(d) for d in NOHINTS.values())
assert all(sorted(d) == CKEYS for n, d in NOHINTS.items() if n != "GLM 5 (open weights)")
HINT_MODELS = ("Claude Opus 5.5", "gpt-6.1-sol", "Claude Sonnet 5.5", "Claude Haiku 5.5", "gpt-6-luna", "GLM 5 (open weights)",
               "TypeSafe Jev 1.14")


def hint_row(name: str, keys: list) -> dict:
    by_map: dict[int, list[float]] = {}
    for k in keys:
        by_map.setdefault(k[0], []).append(NOHINTS[name][k]["kills"] - COMMON[name][k]["kills"])
    return {"with": row(name, COMMON[name], keys), "without": row(name, NOHINTS[name], keys), "ci": hint_compare.boot(by_map),
            "diff": sum(map(sum, by_map.values())) / len(keys), "p": hint_compare.sign_flip([sum(v) for v in by_map.values()])}


hint_rows = [hint_row(name, HKEYS) for name in HINT_MODELS]
full_rows = [hint_row(name, CKEYS) for name in HINT_MODELS if name != "GLM 5 (open weights)"]
# Planned (research_notes/analysis_plan_confirm_2026-11-08.md, A1): each model's full set, Holm over the 7 models.
full_sets = full_rows + [h for h in hint_rows if h["with"]["name"] == "GLM 5 (open weights)"]
_order = sorted(range(7), key=lambda i: full_sets[i]["p"])
_run = 0.0
for _rank, _i in enumerate(_order):
    _run = max(_run, min(1.0, (7 - _rank) * full_sets[_i]["p"]))
    full_sets[_i]["holm"] = _run
hint_rows += full_rows


def by_map(games: dict, value, other: dict | None = None, keys: list | None = None) -> dict[int, list[float]]:
    """map -> value per game (or the difference from the other player's same game)."""
    out = collections.defaultdict(list)
    for k in keys or CKEYS:
        out[k[0]].append(value(games[k]) - (value(other[k]) if other else 0))
    return out


kills = lambda g: g["kills"]
map_rows = [(name, {f: hint_compare.boot(by_map(COMMON[name], v)) for f, v in (("won", won), ("kills", kills), ("eagle", eagle))}) for name in (r["name"] for r in common_rows)]
# Maps 5-35: the prompt was developed on maps 1-4, and those maps are easier for everyone.
FRESH = [k for k in CKEYS if k[0] > 4]
fresh_rows = {name: (row(name, COMMON[name], FRESH), hint_compare.boot(by_map(COMMON[name], kills, keys=FRESH)), hint_compare.boot(by_map(COMMON[name], won, keys=FRESH))) for name in COMMON}
# Kills stop at 20, and about half of the top players' games reach that, so what happens inside the cap shows what kills can't.
CAP = 20
per_minute = lambda g: g["kills"] / max(g["seconds"], 1) * 60


def cap_row(name: str) -> dict:
    gs = [COMMON[name][k] for k in CKEYS]
    wins = [g for g in gs if g["result"] == "won"]
    return {"name": name, "at_cap": sum(g["kills"] >= CAP for g in gs), "wins": len(wins), "median_s": statistics.median(g["seconds"] for g in wins) if wins else None,
            "lives_won": sum(g["lives"] for g in wins) / len(wins) if wins else None, "per_minute": sum(per_minute(g) for g in gs) / len(gs),
            "per_minute_ci": hint_compare.boot(by_map(COMMON[name], per_minute))}


cap_rows = [cap_row(r["name"]) for r in common_rows]
both_won = [k for k in CKEYS if COMMON["Claude Opus 5.5"][k]["result"] == COMMON["gpt-6.1-sol"][k]["result"] == "won"]


def map_paired(a: str, b: str, value) -> tuple[float, float, float, float]:
    d = by_map(COMMON[a], value, COMMON[b])
    return (sum(map(sum, d.values())) / len(CKEYS), *hint_compare.boot(d), hint_compare.sign_flip([sum(v) for v in d.values()]))


map_pairs = [(a, b, map_paired(a, b, won), map_paired(a, b, eagle), map_paired(a, b, kills)) for a, b, *_ in pair_rows]


# --- output ----------------------------------------------------------------------------------------------------
dash = "-"
fmt = lambda x, f: dash if x is None else format(x, f)
md = io.StringIO()
p = lambda *a: print(*a, file=md)
p("# Battle City benchmark: results tables\n")
p("Generated by `results/paper/make_tables.py` from the archived, validated logs. Every model game: turn mode, one "
  "answer per 30 frames (0.5 s of game time), 180 s limit, one player, engine hints on (Table 8 also plays them off). 95% "
  "intervals: Wilson for win rates, paired bootstrap (10,000 resamples) for differences; Tables 1d, 1e and 2b resample maps, not games. "
  "**Main measure: kills per game**, the order of Table 1 (`results/2026-11-04-statistics`). It was chosen after seeing the data, it is capped at 20 (Table 1e), and among the models alone wins and lives lost rank about as steadily; "
  "wins, eagle lost and lives lost are reported beside it. Maps 1-4 were used to develop the prompt, so maps 5-35 (Table 1d) are the fresh ones.\n")
p("## Table 1. Main results: prompt v1.2, medium effort, the same 105 games for every player\n")
p("Games: every map 1-35 x variations 6-8. gpt-6.1-sol, gpt-6-luna and GLM 5 ran on Amazon Bedrock, the Claude models on "
  "Anthropic's API. GLM 5 was sent no effort setting (it answers without long reasoning). TypeSafe Jev 1.14 writes no "
  "text: it got the same rules and turn text and answered the move, fire, drive distance and final turn as typed "
  "questions, so it keeps no written plan between turns. The baselines call no model: one stands still and never "
  "fires; one answers a uniformly random move and fire, seeded per game; the turret faces up and fires every answer "
  "and never moves; three hint followers act on the engine hints in the turn text, the careful one skipping firing "
  "spots an enemy aims at and drives into a line of fire (chosen on other variations, 1-3), the literal one taking "
  "every hint, and one that never leaves home for a firing spot or power-up; and the built-in AI deciding only once "
  "every 30 frames, the models' pace, instead of every frame. Four more baselines read the game's state, not the text, and try answers on exact copies of the game, at the same pace and with the same answers: "
  "all have the engine's physics as a perfect simulator, for free, and spend far more computing than the models' time allows in real time. The first knows about the enemies only what the rules text says, in one reading of it; the second runs the real enemy code with random futures of its own and forgets what each enemy is planning, but keeps timers no model is shown (spawn timer, gun cooldowns); the third knows those plans; the fourth also knows the game's random stream, so it sees the future. None is a fair stand-in for a player reading the text, and more computing helps each (Table 1f). "
  "Their settings were fixed on variations 1-3 (`results/2026-11-06-search-players`).\n")
p("| Player | Wins | Win rate (95% CI) | Maps 1-4 | Maps 5-35 | Eagle lost | Out of lives | Time out | Kills / game | "
  "Lives lost / game | Game s | Answers / game | s / answer | Output tokens / answer | $ / game | $ total, logged | $ total, billed (about) |")
p("|" + "---|" * 17)
for r in common_rows:
    p(f"| {r['name']} | {r['wins']}/{r['n']} | {r['win_pct']:.1f}% ({r['ci'][0]:.0f}-{r['ci'][1]:.0f}%) | {r['maps1_4']}/{r['n1_4']} | "
      f"{r['maps5_35']}/{r['n5_35']} | {r['eagle']} | {r['dead']} | {r['timeout']} | {r['kills']:.1f} | {r['lives']:.2f} | "
      f"{r['seconds']:.0f} | {fmt(r['answers'], '.0f')} | {fmt(r['latency'], '.1f')} | {fmt(r['out_tokens'], '.0f')} | "
      f"{fmt(r['cost_game'], '.3f')} | {fmt(r['cost'], '.2f')} | {fmt(None if r['cost'] is None else r['cost'] * BILLED.get(r['name'], 1), '.0f')} |")
p("\nUnusable model answers: " + ", ".join(f"{r['name']} {r['invalid']}" for r in common_rows if r["invalid"] is not None) + ".\n")
p("*Billed (about)*: the logged cost times what Amazon billed above the logs for games before 5 Nov (Table 1c); the Claude and Jev rows are as logged.\n")
p("## Table 1d. Table 1's ranges with the map as the unit\n")
p("Three games on one map share its layout, so they aren't independent. These 95% ranges resample the maps (10,000 resamples) instead of treating games as independent, and they are the ones to quote. Table 1's Wilson intervals are kept for comparison. The last two columns leave out maps 1-4, where the prompt was developed: 31 maps, 93 games.\n")
p("| Player | Kills / game (95% by map) | Win rate (95% by map) | Eagle lost / game (95% by map) | Kills / game, maps 5-35 | Win rate, maps 5-35 |")
p("|---|---|---|---|---|---|")
for name, c in map_rows:
    r = next(x for x in common_rows if x["name"] == name)
    f, fk, fw = fresh_rows[name]
    p(f"| {name} | {r['kills']:.1f} ({c['kills'][0]:.1f}-{c['kills'][1]:.1f}) | {r['win_pct']:.1f}% ({100 * c['won'][0]:.0f}-{100 * c['won'][1]:.0f}%) | {r['eagle'] / r['n']:.3f} ({c['eagle'][0]:.3f}-{c['eagle'][1]:.3f}) | {f['kills']:.1f} ({fk[0]:.1f}-{fk[1]:.1f}) | {f['win_pct']:.1f}% ({100 * fw[0]:.0f}-{100 * fw[1]:.0f}%) |")
p()
p("## Table 1e. Inside the 20-kill cap\n")
ow, sw = [[COMMON[n][k] for k in both_won] for n in ("Claude Opus 5.5", "gpt-6.1-sol")]
p(f"A game stops at 20 kills, so kills can't separate players who often reach it. These measures can: how quickly they get there and what it costs. A win can have under 20 credited kills, because the engine credits a kill only while the tank that fired the bullet is still on the field (a bullet that lands after its tank was destroyed gets no credit; a bomb's kills are credited). On the {len(both_won)} games both won, Opus took a median {statistics.median(g['seconds'] for g in ow):.1f} s and lost {sum(g['lives'] for g in ow) / len(ow):.2f} lives a game, gpt-6.1-sol {statistics.median(g['seconds'] for g in sw):.1f} s and {sum(g['lives'] for g in sw) / len(sw):.2f}.\n")
p("| Player | Games at 20 kills | Wins | Median s to win | Lives lost / won game | Kills / minute (95% by map) |")
p("|---|---|---|---|---|---|")
for c in cap_rows:
    p(f"| {c['name']} | {c['at_cap']}/105 | {c['wins']} | {fmt(c['median_s'], '.1f')} | {fmt(c['lives_won'], '.2f')} | {c['per_minute']:.1f} ({c['per_minute_ci'][0]:.1f}-{c['per_minute_ci'][1]:.1f}) |")
p()
p("## Table 1f. What computing and knowledge buy: search players on Table 1's 105 games\n")
p("Each answer tries all 50 answers against this many random futures, looking 6 answers ahead: 9,000 simulated frames an answer per future. 20 futures is the setting fixed on variations 1-3; the other sizes are points on a curve, run once (the 50-future run came after the settings were locked; corrected 8 Nov from \"chosen in advance\"). \"Rules text only\" knows about the enemies only what the rules text says, in one reading of it. Opus has 15.7 kills and Sol 15.4 on these games (Table 1), and neither can be told from 20 futures or more without enemy plans. So a model's place against search is a point on this curve, not a level. CPU time is one cluster core.\n")
p("| Knows about the enemies | Futures | Simulated frames an answer | Kills / game (95% by map) | Wins | Eagle lost | Lives lost / game | CPU s an answer |")
p("|" + "---|" * 8)
for who, futures, name in (("Real code, no plans", 1, "curve-k1"), ("Real code, no plans", 3, "curve-k3"), ("Real code, no plans", 5, "curve-k5"), ("Real code, no plans", 12, "curve-k12"), ("Real code, no plans", 20, "search-fair"), ("Real code, no plans", 50, "curve-k50"), ("Real code, no plans", 100, "curve-k100"),
                           ("Rules text only", 20, "search-rules"), ("Rules text only", 50, "curve-rules-k50"), ("Rules text only", 100, "curve-rules-k100")):
    rows_c = SEARCH_RUNS(name)
    games_c = {(r["stage"], r["seed"]): r for r in rows_c}
    ci_c = hint_compare.boot(by_map(games_c, kills))
    p(f"| {who} | {futures} | {9000 * futures:,} | {sum(r['kills'] for r in rows_c) / 105:.2f} ({ci_c[0]:.1f}-{ci_c[1]:.1f}) | {sum(r['result'] == 'won' for r in rows_c)} | {sum(r['result'] == 'eagle' for r in rows_c)} | {sum(r['lives_lost'] for r in rows_c) / 105:.2f} | {sum(r['search_seconds'] for r in rows_c) / sum(r['turns'] for r in rows_c):.2f} |")
p()
p("## Table 1b. Maps 1-4 with 8 variations: 125 games per player (before gpt-6.1-sol)\n")
p("Games: maps 1-4 x variations 6-13 (32) and maps 5-35 x variations 6-8 (93).\n")
p("| Player | Wins | Win rate (95% CI) | Maps 1-4 | Maps 5-35 | Eagle lost | Out of lives | Time out | Kills / game | "
  "Lives lost / game | Game s | Answers / game | s / answer | Output tokens / answer | $ / game | $ total |")
p("|" + "---|" * 16)
for r in main_rows:
    p(f"| {r['name']} | {r['wins']}/{r['n']} | {r['win_pct']:.1f}% ({r['ci'][0]:.0f}-{r['ci'][1]:.0f}%) | {r['maps1_4']}/{r['n1_4']} | "
      f"{r['maps5_35']}/{r['n5_35']} | {r['eagle']} | {r['dead']} | {r['timeout']} | {r['kills']:.1f} | {r['lives']:.2f} | "
      f"{r['seconds']:.0f} | {fmt(r['answers'], '.0f')} | {fmt(r['latency'], '.1f')} | {fmt(r['out_tokens'], '.0f')} | "
      f"{fmt(r['cost_game'], '.3f')} | {fmt(r['cost'], '.2f')} |")
p("\nUnusable model answers: " + ", ".join(f"{r['name']} {r['invalid']}" for r in main_rows if r["invalid"] is not None) + ".\n")
p("## Table 1c. What each row of Table 1 is: a model at one setting, not the model in general\n")
p("Effort means different things across providers, so a ranking holds only at these settings. *Thinking text* is the share of answers with any thinking text returned; the other routes don't return it, so no share can be given for them (Sonnet at medium barely uses it; at high effort its wins on maps 1-4 rise from 11 to 18 of 32, Table 3). "
  "Costs in Tables 1-8 are as logged at the time. Amazon billed more than these logs for games before 5 Nov: about +22% for gpt-6.1-sol, +15% for gpt-6-luna, +20% for GLM 5.\n")
p("| Player | Effort | Route | Thinking text | Output tokens / answer |")
p("|---|---|---|---|---|")
for name, (effort, route) in SETTINGS.items():
    gs = [COMMON[name][k] for k in CKEYS]
    a = sum(g["answers"] for g in gs)
    p(f"| {name} | {effort} | {route} | {f"{100 * sum(g['thinking'] for g in gs) / a:.1f}%" if route == "Anthropic" else "not returned"} | {sum(g['output_tokens'] for g in gs) / a:.0f} |")
p()
p("## Table 2. Paired differences on the same 105 games (row player minus column player)\n")
p("| Comparison | Wins / game (95% CI) | Better / worse games | Eagle lost / game (95% CI) | Kills / game (95% CI) |")
p("|---|---|---|---|---|")
for a, b, w, e, k in pair_rows:
    p(f"| {a} vs {b} | {w[0]:+.3f} ({w[1]:+.3f} to {w[2]:+.3f}) | {w[3]} / {w[4]} | {e[0]:+.3f} ({e[1]:+.3f} to {e[2]:+.3f}) | "
      f"{k[0]:+.2f} ({k[1]:+.2f} to {k[2]:+.2f}) |")
p("\n## Table 2b. Table 2's differences with the map as the unit\n")
p("The same differences; the 95% ranges resample the 35 maps, and p is an exact sign-flip test on the per-map sums. No correction for the number of comparisons: with this many rows, a p near 0.05 on its own proves little. These are the ones to quote.\n")
p("| Comparison | Wins / game (95% by map), p | Eagle lost / game (95% by map), p | Kills / game (95% by map), p |")
p("|---|---|---|---|")
for a, b, w, e, k in map_pairs:
    p(f"| {a} vs {b} | {w[0]:+.3f} ({w[1]:+.3f} to {w[2]:+.3f}), {w[3]:.4f} | {e[0]:+.3f} ({e[1]:+.3f} to {e[2]:+.3f}), {e[3]:.4f} | {k[0]:+.2f} ({k[1]:+.2f} to {k[2]:+.2f}), {k[3]:.4f} |")
p("\n## Table 3. Reasoning effort: prompt v1.2, maps 1-4 x variations 6-13 (32 games each)\n")
p("| Player | Wins | Win rate (95% CI) | Eagle lost | Out of lives | Kills / game | Lives lost / game | s / answer | "
  "Output tokens / answer | $ / game | $ total |")
p("|" + "---|" * 11)
for r in effort_rows:
    p(f"| {r['name']} | {r['wins']}/{r['n']} | {r['win_pct']:.0f}% ({r['ci'][0]:.0f}-{r['ci'][1]:.0f}%) | {r['eagle']} | {r['dead']} | "
      f"{r['kills']:.1f} | {r['lives']:.2f} | {fmt(r['latency'], '.1f')} | {fmt(r['out_tokens'], '.0f')} | "
      f"{fmt(r['cost_game'], '.3f')} | {fmt(r['cost'], '.2f')} |")
eh = paired(EFFORT["Claude Haiku 5.5, high"], EFFORT["Claude Haiku 5.5, medium"], EKEYS, won)
es = paired(EFFORT["Claude Sonnet 5.5, high"], EFFORT["Claude Sonnet 5.5, medium"], EKEYS, won)
p(f"\nHigh minus medium, wins per game: Haiku {eh[0]:+.3f} ({eh[1]:+.3f} to {eh[2]:+.3f}); "
  f"Sonnet {es[0]:+.3f} ({es[1]:+.3f} to {es[2]:+.3f}).\n")
p("## Table 4. Prompt ablation: Claude Haiku 5.5, medium effort, 24 sample games\n")
p("Games: maps 1-4 x variations 6-8, and maps 5, 8, 10, 12, 13, 16, 17, 22, 24, 28, 31, 34 x variation 6. "
  "All versions have the engine hints on; later versions add hints.\n")
p("| Prompt | Wins | Eagle lost | Out of lives | Kills / game | Lives lost / game | Wins vs v1.2 / game (95% CI) | "
  "Eagle lost vs v1.2 / game (95% CI) | $ total |")
p("|" + "---|" * 9)
diffs = {name: (w, e) for name, w, e in prompt_pairs}
for r in prompt_rows:
    w, e = diffs.get(r["name"], (None, None))
    wtxt = dash if w is None else f"{w[0]:+.3f} ({w[1]:+.3f} to {w[2]:+.3f})"
    etxt = dash if e is None else f"{e[0]:+.3f} ({e[1]:+.3f} to {e[2]:+.3f})"
    p(f"| {r['name']} | {r['wins']}/{r['n']} | {r['eagle']} | {r['dead']} | {r['kills']:.1f} | {r['lives']:.2f} | {wtxt} | {etxt} | "
      f"{r['cost']:.2f} |")
p("\n## Table 6. Real time: the game doesn't wait, 35 games per model (every map x variation 6)\n")
p("Normal speed (60 frames a second of wall-clock time); the tank keeps its last order while the model thinks. Same prompt "
  "v1.2 hints, plus the real-time timing and danger text approved on 2026-11-02 (code fb317c7). Turn-mode columns are the "
  "same 35 games from Table 1. Differences are real time minus turn mode, paired, 95% bootstrap. Fairness checks: "
  f"{rt_early} of {len(rt_turns):,} answers took effect early (the game fell behind the clock) and {rt_retried} requests "
  "were retried. The built-in AI "
  f"acts every frame, so it plays the same in both modes: {rt_builtin['wins']}/35 wins, {rt_builtin['kills']:.1f} kills a game.\n")
p("| Player | Wins, real time | Wins, turn mode | Kills / game, real time | Kills / game, turn mode | Kills, real minus turn "
  "(95% CI) | Lives lost / min, real minus turn (95% CI) | Eagle lost | Game s | Answers / game | s / answer | $ / game | $ total |")
p("|" + "---|" * 13)
for r, tr, k, l in rt_rows:
    p(f"| {r['name']} | {r['wins']}/{r['n']} | {tr['wins']}/{tr['n']} | {r['kills']:.1f} | {tr['kills']:.1f} | "
      f"{k[0]:+.2f} ({k[1]:+.2f} to {k[2]:+.2f}) | {l[0]:+.2f} ({l[1]:+.2f} to {l[2]:+.2f}) | {r['eagle']} | {r['seconds']:.0f} | "
      f"{r['answers']:.1f} | {r['latency']:.1f} | {r['cost_game']:.3f} | {r['cost']:.2f} |")
p("\n## Table 7. Team mode: two copies of one player as P1 and P2, 35 games (every map x variation 6)\n")
p("Turn mode, prompt v1.2. The two models answer the same frozen state at the same time and see only what's on screen "
  "(never each other's plans or answers). With two players up to 6 enemies are on the field at once (4 alone), each "
  "player has its own lives, and a player out of lives can take one of its teammate's. Kills and lives lost count both "
  "tanks. *Alone* = the same 35 games with one player (Table 1). Differences are team minus alone, paired, 95% "
  "bootstrap. The built-in AI pair is the game's own two-player AI.\n")
p("| Team | Wins as a team | Wins alone | Wins, team minus alone (95% CI) | Kills / game, team | Kills / game, alone | "
  "Lives lost / game, team | Eagle lost | Answers / game | $ / game | $ total |")
p("|" + "---|" * 11)
for r, alone, w, k in team_rows:
    p(f"| {r['name']} | {r['wins']}/{r['n']} | {alone['wins']}/{alone['n']} | {w[0]:+.2f} ({w[1]:+.2f} to {w[2]:+.2f}) | "
      f"{r['kills']:.1f} | {alone['kills']:.1f} | {r['lives']:.2f} | {r['eagle']} | {fmt(r['answers'], '.0f')} | "
      f"{fmt(r['cost_game'], '.3f')} | {fmt(r['cost'], '.2f')} |")
p("\nUnusable model answers: " + ", ".join(f"{r['name']} {r['invalid']}" for r, *_ in team_rows if r["invalid"] is not None) + ".\n")
p("\n## Table 6b. Real time at low effort: the same 35 games\n")
p("Same prompt and games as Table 6, reasoning at low. gpt-6.1-sol and gpt-6-luna had their rules cached here, which Table 6 didn't. Differences are low minus medium, paired bootstrap on games.\n")
p("| Player | Wins, low | Wins, medium | Kills / game, low | Kills / game, medium | Kills, low minus medium (95% CI) | Eagle lost, low | Answers / game, low | s / answer, low | $ total, low |")
p("|" + "---|" * 10)
for r, m, k in rt_low_rows:
    p(f"| {r['name']} | {r['wins']}/{r['n']} | {m['wins']}/{m['n']} | {r['kills']:.1f} | {m['kills']:.1f} | {k[0]:+.2f} ({k[1]:+.2f} to {k[2]:+.2f}) | {r['eagle']} | {r['answers']:.1f} | {r['latency']:.1f} | {r['cost']:.2f} |")
p("\n## Table 6c. What delay alone costs: players with no model, the same 35 games in real time\n")
p("Each answer is held back a fixed time. *Turn mode* is the same player's Table 1 games on these 35. Every model in Tables 6 and 6b has fewer kills than the never-moving tank. Of the six players that drive or aim, none has clearly more kills than the tank from 2 s on (the five here on these 35 games, and on 105, every map x variations 6-8, in `results/2026-11-06-search-players/comparison.md`), the search that knows the enemies' plans included (+2.00 at 2 s, -0.03 to +4.03; clearly below at 16 s). Only the one that sees the future wasn't played in real time. Up to 1 s, on 105 games: the plan-knowing search is clearly above the tank at 0.25, 0.5 and 1 s (+5.96, +6.61, +6.05), and the free search without plans at 0.5 s (+4.36), not at 0.25 s (+2.56, Holm 0.073 over its seven); limited, it can't be told from the tank at 0.5 and 1 s (-1.25, +1.57); the aim script can't be told from it up to 1 s (+0.59, +0.22, -1.18) (`results/2026-11-06-search-players/comparison.md`). "
  "\"Free thinking\" spends 3-17 times the thinking its delay allows, at no game time; \"limited\" gets 50,000 simulated frames a second of delay, what one cluster core delivers. Each search plans for its own delay, which it knows exactly. The aim script stands, faces the nearest enemy and fires unless that line reaches its own eagle. "
  "Limits: the careful script was tuned on turn-mode text, and its dodge rule never fires in real time; the searches and the aim script ran on a game clock, the tank and the careful script on the wall clock, though both scripts repeat almost exactly (`results/2026-11-06-search-players/comparison.md`).\n")
p("| Player | Measure | Turn mode | " + " | ".join(f"{d:g} s" for d in DELAY_S) + " |")
p("|" + "---|" * (3 + len(DELAY_S)))
for policy, label, turn_name in (("turret", "Never-moving tank", "Turret (baseline)"), ("hint-safe", "Careful hint follower", "Hint follower, careful (baseline)"), ("search", "Search, no enemy plans, free thinking", "Search, no enemy plans (baseline)"),
                                 ("limited", "Search, no enemy plans, limited", None), ("rules", "Search, rules text only, limited", None), ("aim", "Aim script", None)):
    tm = COMMON[turn_name] if turn_name else None
    cell = lambda f: f(tm) if tm else dash
    p(f"| {label} | Kills / game | {cell(lambda t: f'{sum(t[k]["kills"] for k in RKEYS) / len(RKEYS):.1f}')} | " + " | ".join(f"{sum(g['kills'] for g in DELAYS[(policy, d)].values()) / 35:.1f}" for d in DELAY_S) + " |")
    p(f"| {label} | Wins | {cell(lambda t: str(sum(t[k]['result'] == 'won' for k in RKEYS)))} | " + " | ".join(str(sum(g['result'] == 'won' for g in DELAYS[(policy, d)].values())) for d in DELAY_S) + " |")
    p(f"| {label} | Eagle lost | {cell(lambda t: str(sum(t[k]['result'] == 'eagle' for k in RKEYS)))} | " + " | ".join(str(sum(g['result'] == 'eagle' for g in DELAYS[(policy, d)].values())) for d in DELAY_S) + " |")
p("\n## Table 6d. Each model against a search held to that model's own delays\n")
p("Each search game takes the delays of the model's game on that map, answer by answer, and isn't told the next one: it plans for the mean of its last three, as the model's text says. \"Limited\" is limited to the thinking those delays allow, on the rate in Table 6c; \"free\" has 20 futures an answer whatever the delay. Differences are model minus search, resampling maps; Holm over each column's eleven. Tank: the never-moving tank at the delay nearest the model's mean.\n")
p("| Model and effort | s / answer | Kills, model | Tank | No enemy plans, free | No enemy plans, limited | Model minus it (95% by map), Holm | Rules text only, free | Rules text only, limited | Model minus it (95% by map), Holm |")
p("|" + "---|" * 10)
seq_players = [(k, "medium", code, REALTIME[k]) for k, code in (("Claude Opus 5.5", "opus"), ("gpt-6.1-sol", "sol"), ("gpt-6-luna", "luna"), ("Claude Haiku 5.5", "haiku"), ("Claude Sonnet 5.5", "sonnet"), ("GLM 5 (open weights)", "glm5"), ("TypeSafe Jev 1.14", "jev"))]
seq_players += [(k, "low", code, RT_LOW[k]) for k, code in (("Claude Opus 5.5", "opus-low"), ("gpt-6.1-sol", "sol-low"), ("gpt-6-luna", "luna-low"), ("Claude Haiku 5.5", "haiku-low"))]
SEQ = lambda name: {(r["stage"], r["seed"]): r for r in SEARCH_RUNS(name)}
kills35 = lambda g: f"{sum(x['kills'] for x in g.values()) / 35:.1f}"
seq_tests = {name: [] for name in ("limited", "rules")}
for _, _, code, g in seq_players:
    for name, prefix in (("limited", "rt-seq"), ("rules", "rt-rules-seq")):
        d = by_map(g, kills, SEQ(f"{prefix}-{code}"), RKEYS)
        seq_tests[name].append((sum(map(sum, d.values())) / 35, *hint_compare.boot(d), hint_compare.sign_flip([sum(v) for v in d.values()])))
seq_holm = {name: hint_compare.holm([x[3] for x in tests]) for name, tests in seq_tests.items()}
for i, (k, effort, code, g) in enumerate(seq_players):
    delays = [d for game in json.loads((ROOT / f"2026-11-06-search-players/delays/{code}.json").read_text()).values() for d in game]
    latency = sum(delays) / len(delays) / 60
    nearest = min(DELAY_S, key=lambda d: abs(d - latency))
    a, b = seq_tests["limited"][i], seq_tests["rules"][i]
    effort = {"GLM 5 (open weights)": "none set", "TypeSafe Jev 1.14": "none"}.get(k, effort)
    p(f"| {k}, {effort} | {latency:.1f} | {kills35(g)} | {sum(x['kills'] for x in DELAYS[('turret', nearest)].values()) / 35:.1f} | {kills35(SEQ(f'rt-seqfree-{code}'))} | {kills35(SEQ(f'rt-seq-{code}'))} | {a[0]:+.2f} ({a[1]:+.2f} to {a[2]:+.2f}), {seq_holm['limited'][i]:.3f} | {kills35(SEQ(f'rt-rules-seqfree-{code}'))} | {kills35(SEQ(f'rt-rules-seq-{code}'))} | {b[0]:+.2f} ({b[1]:+.2f} to {b[2]:+.2f}), {seq_holm['rules'][i]:.3f} |")
p("\n## Table 8. The hint study: the same games with and without the engine-computed hints\n")
p("Medium effort, turn mode, each model's Table 1 games against the same games with prompt 1.2-nohints: v1.2 without RIGHT "
  "NOW, LINES OF FIRE, DRIVING, WHERE TO SHOOT FROM, DANGER and the power-up routes; the rules text and the full map stay. "
  "First block: the 12 core maps x variations 6-8 (36 games), all seven models. Second block: every map x variations 6-8 (105 "
  "games); GLM 5 played only the 36. The kill difference is without minus with, its 95% interval resamples maps, and p is an "
  "exact sign-flip test on per-map sums; the last column corrects each model's full set (105 games, GLM 36) with Holm over "
  "the 7 models, as planned before the last games (`research_notes/analysis_plan_confirm_2026-11-08.md`, A1). Sonnet's "
  "games on the other 23 maps (9 Nov) went through Amazon Bedrock's Anthropic route, the same model and request "
  "(`results/2026-11-08-final-runs`).\n")
p("| Player | Games | Kills / game, with | Kills / game, without | Difference (95% CI) | p | Holm over 7 | Wins, with | "
  "Wins, without | Eagle lost, with | Eagle lost, without | Output tokens / answer, with | without | s / answer, with | without |")
p("|" + "---|" * 15)
for h in hint_rows:
    a, b = h["with"], h["without"]
    holm = f"{h['holm']:.3f}" if "holm" in h else "-"
    p(f"| {a['name']} | {a['n']} | {a['kills']:.2f} | {b['kills']:.2f} | {h['diff']:+.2f} ({h['ci'][0]:+.2f} to {h['ci'][1]:+.2f}) | "
      f"{h['p']:.3f} | {holm} | {a['wins']} | {b['wins']} | {a['eagle']} | {b['eagle']} | {a['out_tokens']:.0f} | "
      f"{b['out_tokens']:.0f} | {a['latency']:.1f} | {b['latency']:.1f} |")
p("\nUnusable model answers without hints: " + ", ".join(f"{h['without']['name']} {h['without']['invalid']} in {h['without']['n']} games"
                                                         for h in hint_rows) + ".\n")
p("\n## Table 5 (appendix). Wins by map, prompt v1.2, of 3 games each (variations 6-8)\n")
names = [r["name"] for r in common_rows]
p("| Map | " + " | ".join(names) + " |")
p("|" + "---|" * (len(names) + 1))
per_map = []
for m in sorted({k[0] for k in CKEYS}):
    ks = [k for k in CKEYS if k[0] == m]
    counts = [sum(COMMON[n][k]["result"] == "won" for k in ks) for n in names]
    per_map.append([m, len(ks)] + counts)
    p(f"| {m} | " + " | ".join(f"{c}/{len(ks)}" for c in counts) + " |")
(OUT / "tables.md").write_text(md.getvalue())

with open(OUT / "per_map.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["map", "games"] + [f"wins_{n}" for n in names])
    w.writerows(per_map)
with open(OUT / "per_game.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["table", "player", "map", "variation", "result", "kills", "lives_lost", "game_seconds", "answers", "cost_usd"])
    for table, sets in (("common105", COMMON), ("main125", MAIN), ("effort", EFFORT), ("prompt", PROMPTS),
                        ("realtime35", REALTIME), ("team35", TEAMS), ("nohints", NOHINTS)):
        for name, games in sets.items():
            for (m, v), g in sorted(games.items()):
                if table == "common105" and (m, v) not in CKEYS:
                    continue  # Table 1 is these 105; the other 20 games of some players are in main125
                w.writerow([table, name, m, v, g["result"], g["kills"], g["lives"], g["seconds"], g.get("answers", ""),
                            "" if "cost" not in g else round(g["cost"], 6)])
    for name, games in RT_LOW.items():  # real time at low effort (Table 6b)
        for (m, v), g in sorted(games.items()):
            w.writerow(["realtime35_low", name, m, v, g["result"], g["kills"], g["lives"], g["seconds"], g.get("answers", ""), "" if "cost" not in g else round(g["cost"], 6)])
    for (policy, d), games in sorted(DELAYS.items()):  # players with no model, each answer held back (Table 6c)
        for m, g in sorted(games.items()):
            w.writerow(["delay", f"{policy} {d:g} s", m, g["seed"], g["result"], g["kills"], g["lives_lost"], g["game_seconds"], g.get("answers", g.get("turns", "")), ""])

tex = io.StringIO()
t = lambda *a: print(*a, file=tex)
t("% Generated by results/paper/make_tables.py; needs \\usepackage{booktabs}.")
t("\\begin{table}[t]\\centering\\small")
t("\\caption{Results on the same 105 games per player: every map $\\times$ 3 variations (prompt v1.2, medium effort, turn mode, "
  "0.5\\,s per answer, hints on). Win rates with 95\\% Wilson intervals.}\\label{tab:main}")
t("\\begin{tabular}{lrrrrrrr}\\toprule")
t("Player & Win rate & Maps 1--4 & Maps 5--35 & Eagle lost & Kills/game & Lives lost/game & \\$/game \\\\\\midrule")
for r in common_rows:
    cost = "--" if r["cost_game"] is None else f"{r['cost_game']:.3f}"
    t(f"{r['name']} & {r['win_pct']:.1f}\\% ({r['ci'][0]:.0f}--{r['ci'][1]:.0f}) & {r['maps1_4']}/{r['n1_4']} & {r['maps5_35']}/{r['n5_35']} & "
      f"{r['eagle']} & {r['kills']:.1f} & {r['lives']:.2f} & {cost} \\\\")
t("\\bottomrule\\end{tabular}\\end{table}")
t("")
t("\\begin{table}[t]\\centering\\small")
t("\\caption{Prompt ablation with Claude Haiku 5.5 on 24 sample games (medium effort). Differences against v1.2 are paired, "
  "with 95\\% bootstrap intervals.}\\label{tab:prompt}")
t("\\begin{tabular}{lrrrr}\\toprule")
t("Prompt & Wins & Eagle lost & Lives lost/game & Wins vs v1.2 per game \\\\\\midrule")
for r in prompt_rows:
    w, _ = diffs.get(r["name"], (None, None))
    wtxt = "--" if w is None else f"{w[0]:+.2f} ({w[1]:+.2f} to {w[2]:+.2f})"
    t(f"{r['name'].replace('_', ' ')} & {r['wins']}/{r['n']} & {r['eagle']} & {r['lives']:.2f} & {wtxt} \\\\")
t("\\bottomrule\\end{tabular}\\end{table}")
t("")
t("\\begin{table}[t]\\centering\\small")
t("\\caption{Real time on 35 games per model (every map, variation 6): the game runs at normal speed and the tank keeps its "
  "last order while the model thinks. Turn-mode figures are the same 35 games. Kill differences are paired, with 95\\% "
  "bootstrap intervals.}\\label{tab:realtime}")
t("\\begin{tabular}{lrrrrrr}\\toprule")
t("Player & Wins (real / turn) & Kills/game (real / turn) & Kills, real$-$turn & s/answer & \\$/game \\\\\\midrule")
for r, tr, k, _ in rt_rows:
    t(f"{r['name']} & {r['wins']}/{tr['wins']} of 35 & {r['kills']:.1f} / {tr['kills']:.1f} & {k[0]:+.1f} ({k[1]:+.1f} to {k[2]:+.1f}) & "
      f"{r['latency']:.1f} & {r['cost_game']:.3f} \\\\")
t("\\bottomrule\\end{tabular}\\end{table}")
t("")
t("\\begin{table}[t]\\centering\\small")
t("\\caption{The same games with and without the engine-computed hints (medium effort, turn mode). Kill differences are "
  "without minus with, with 95\\% intervals over maps. 36 games: 12 maps $\\times$ 3 variations, all seven models; 105: every "
  "map $\\times$ 3 (GLM 5 played 36 only).}\\label{tab:hints}")
t("\\begin{tabular}{lrrrrrr}\\toprule")
t("Player & Games & Kills/game (with / without) & Difference & Wins (with / without) & Eagle lost (with / without) & Output tokens/answer (with / without) \\\\\\midrule")
for h in hint_rows:
    a, b = h["with"], h["without"]
    t(f"{a['name']} & {a['n']} & {a['kills']:.1f} / {b['kills']:.1f} & {h['diff']:+.2f} ({h['ci'][0]:+.2f} to {h['ci'][1]:+.2f}) & "
      f"{a['wins']} / {b['wins']} & {a['eagle']} / {b['eagle']} & {a['out_tokens']:.0f} / {b['out_tokens']:.0f} \\\\")
t("\\bottomrule\\end{tabular}\\end{table}")
(OUT / "tables.tex").write_text(tex.getvalue())

# The same tables as data files for the results dashboard (results/paper/dashboard/), rounded as the tables show them.
DASH = OUT / "dashboard"
DASH.mkdir(exist_ok=True)
r1, r2 = lambda x: None if x is None else round(x, 1), lambda x: None if x is None else round(x, 2)
dump = lambda name, rows: (DASH / f"{name}.json").write_text(json.dumps(rows, indent=1))
dump("main", [{"player": r["name"], "wins": r["wins"], "games": r["n"], "win_rate_pct": r1(r["win_pct"]),
               "ci_low_pct": r1(r["ci"][0]), "ci_high_pct": r1(r["ci"][1]), "eagle_lost": r["eagle"], "out_of_lives": r["dead"],
               "kills_per_game": r1(r["kills"]), "lives_lost_per_game": r2(r["lives"]), "s_per_answer": r1(r["latency"]),
               "usd_per_game": None if r["cost_game"] is None else round(r["cost_game"], 3), "usd_total": r2(r["cost"])}
              for r in common_rows])
dump("pairs", [{"comparison": f"{a} vs {b}", "wins_diff_per_game": round(w[0], 3), "ci_low": round(w[1], 3),
                "ci_high": round(w[2], 3), "better_games": w[3], "worse_games": w[4], "kills_diff_per_game": r2(k[0]),
                "kills_ci_low": r2(k[1]), "kills_ci_high": r2(k[2])} for a, b, w, e, k in pair_rows])
dump("realtime", [{"player": r["name"], "games": r["n"], "wins_real_time": r["wins"], "wins_turn_mode": tr["wins"],
                   "kills_real_time": r1(r["kills"]), "kills_turn_mode": r1(tr["kills"]), "kills_diff": r2(k[0]),
                   "kills_ci_low": r2(k[1]), "kills_ci_high": r2(k[2]), "s_per_answer": r1(r["latency"]),
                   "usd_total": r2(r["cost"])} for r, tr, k, _ in rt_rows])
dump("team", [{"team": r["name"], "games": r["n"], "wins_team": r["wins"], "wins_alone": alone["wins"],
                "wins_diff": round(w[0], 2), "ci_low": round(w[1], 2), "ci_high": round(w[2], 2), "kills_team": r1(r["kills"]),
                "kills_alone": r1(alone["kills"]), "lives_lost_team": r2(r["lives"]), "usd_total": r2(r["cost"])}
               for r, alone, w, k in team_rows])
dump("effort", [{"setting": r["name"], "wins": r["wins"], "games": r["n"], "win_rate_pct": r1(r["win_pct"]),
                 "kills_per_game": r1(r["kills"]), "s_per_answer": r1(r["latency"]),
                 "usd_per_game": None if r["cost_game"] is None else round(r["cost_game"], 3)} for r in effort_rows])
dump("prompts", [{"prompt": r["name"], "wins": r["wins"], "games": r["n"], "eagle_lost": r["eagle"],
                  **({"wins_vs_v12": round(diffs[r["name"]][0][0], 3), "ci_low": round(diffs[r["name"]][0][1], 3),
                      "ci_high": round(diffs[r["name"]][0][2], 3)} if r["name"] in diffs else
                     {"wins_vs_v12": None, "ci_low": None, "ci_high": None})} for r in prompt_rows])
dump("realtime_low", [{"player": r["name"], "games": r["n"], "wins_low": r["wins"], "wins_medium": m["wins"], "kills_low": r2(r["kills"]), "kills_medium": r2(m["kills"]),
                       "kills_diff": r2(k[0]), "kills_ci_low": r2(k[1]), "kills_ci_high": r2(k[2]), "s_per_answer_low": r1(r["latency"]), "usd_total_low": r2(r["cost"])} for r, m, k in rt_low_rows])
dump("delay_curve", [{"script": pol, "delay_s": d, "kills_per_game": r2(sum(g["kills"] for g in DELAYS[(pol, d)].values()) / 35),
                      "wins": sum(g["result"] == "won" for g in DELAYS[(pol, d)].values())} for pol, d in sorted(DELAYS)])
dump("hints", [{"player": h["with"]["name"], "games": h["with"]["n"], "kills_with": r2(h["with"]["kills"]),
                "kills_without": r2(h["without"]["kills"]), "kills_diff": r2(h["diff"]), "kills_ci_low": r2(h["ci"][0]),
                "kills_ci_high": r2(h["ci"][1]), "p": round(h["p"], 3), "wins_with": h["with"]["wins"],
                "wins_without": h["without"]["wins"], "eagle_lost_with": h["with"]["eagle"], "eagle_lost_without": h["without"]["eagle"],
                "output_tokens_with": round(h["with"]["out_tokens"]), "output_tokens_without": round(h["without"]["out_tokens"]),
                "s_per_answer_with": r1(h["with"]["latency"]), "s_per_answer_without": r1(h["without"]["latency"]),
                "holm_over_7": round(h["holm"], 3) if "holm" in h else None} for h in hint_rows])
print(md.getvalue())
