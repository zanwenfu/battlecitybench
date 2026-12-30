"""Extract every single-player and head-to-head game the statistics use, from the archived, validated logs
(results/*/logs/*.tar.xz), the sweep manifests and the built-in AI files: the same game sets as
results/paper/make_tables.py and make_versus_tables.py, with a few more fields (score, output tokens, kills by type).
Also picks up the scripted baselines in results/2026-11-04-baselines/per-game/*.jsonl, if any.

Writes ../outputs/games.json (single player) and ../outputs/versus_games.json (duels, hint test, race).
Run from the repo root: .venv/bin/python results/2026-11-04-statistics/tools/data.py"""
import json
import os
import re
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]  # results/
OUT = Path(__file__).resolve().parents[1] / "outputs"

manifests = {p.stem: json.loads(p.read_text()) for p in sorted(ROOT.glob("*/sweeps/*.json"))}
validated = set()
for v in ROOT.glob("*/validation.json"):
    doc = json.loads(v.read_text())
    if "games" in doc:  # the model-run format; the 2026-11-04 baselines' own check has another shape
        validated |= {g["log"] for g in doc["games"] if not g["problems"]}

SINGLE = {
    "common105": {"Claude Opus 5.5": ["opus-v1.2"], "gpt-6.1-sol": ["sol-v1.2-105"], "gpt-6-luna": ["luna-v1.2-125"],
                  "Claude Haiku 5.5": ["haiku-v1.2-125"], "Claude Sonnet 5.5": ["sonnet-v1.2-125"],
                  "GLM 5 (open weights)": ["glm5-v1.2"], "TypeSafe Jev 1.14": ["jev-v1.2"],
                  "Random moves (baseline)": ["baseline-random"], "Standing still (baseline)": ["baseline-idle"]},
    "effort": {"Claude Haiku 5.5, medium": ["confirm-v1.2-haiku"], "Claude Haiku 5.5, high": ["confirm-v1.2-haiku-high"],
               "Claude Sonnet 5.5, medium": ["confirm-v1.2-sonnet"], "Claude Sonnet 5.5, high": ["confirm-v1.2-sonnet-high-final"],
               "gpt-6-luna, medium": ["luna-v1.2-maps1-4"]},
    "prompt": {"v1.2 (locked)": ["v1.2-haiku-small"], "v1.3a": ["v1.3a-small"], "v1.3": ["v1.3-small"],
               "v1.3b": ["v1.3b-small-a", "v1.3b-small-b"]},
    "realtime35": {"Claude Opus 5.5": ["rt35-opus"], "gpt-6.1-sol": ["rt35-sol"], "gpt-6-luna": ["rt35-luna"],
                   "Claude Haiku 5.5": ["rt35-haiku"], "Claude Sonnet 5.5": ["rt35-sonnet"],
                   "GLM 5 (open weights)": ["rt35-glm5"], "TypeSafe Jev 1.14": ["rt35-jev"]},
    "team35": {"Claude Haiku 5.5": ["team-haiku"], "TypeSafe Jev 1.14": ["team-jev"]},
}
DUEL = ["v4m-hl", "v4m-lj", "v4m-hj", "d35-hl", "d35-lj", "d35-hj", "top-oh-t", "top-ol-t", "top-oj-t", "top-sh-t",
        "top-sl-t", "top-sj-t", "top-os-t", "top-oh", "top-ol", "top-oj", "top-sh", "top-sl", "top-sj", "top-os",
        "top-sl-r", "jev-r1", "jev-r2", "cut8-r1", "cut8-r2"]
HINT = ["v2m-hl", "v2n-hl"]  # versus-2; versus-4 is v4m-hl + d35-hl (in DUEL); variation 7: d7-*
REPEAT = ["d7-hl", "d7-lj", "d7-hj", "v2m-hl"]
RACE = ["rf-hl", "rf-lj", "rf-hj", "r7-hl", "r7-lj", "r7-hj"]
FINISHED = {"p1", "p2", "draw", "timeout"}

wanted = {g["log"] for sets in SINGLE.values() for labels in sets.values() for lab in labels for g in manifests[lab]["games"]}
wanted |= {g["log"] for lab in DUEL + HINT + REPEAT + RACE if lab in manifests for g in manifests[lab]["games"]}
logs: dict[str, list[dict]] = {}
for archive in sorted(ROOT.glob("*/logs/*.tar.xz")):
    with tarfile.open(archive) as tar:
        for member in tar.getmembers():
            if not member.isfile() or Path(member.name).name.startswith("._") or member.name not in wanted:
                continue  # macOS tar may add "._" metadata files beside the logs
            text = tar.extractfile(member).read().decode()
            logs[member.name] = [json.loads(line) for line in text.splitlines() if line.strip()]
assert wanted <= set(logs), sorted(wanted - set(logs))[:5]


def single(label: str, team: bool = False) -> list[dict]:
    out = []
    for g in manifests[label]["games"]:
        assert g["log"] in validated, f"{g['log']} is not a validated game"
        s = logs[g["log"]][-1]
        assert s["type"] == "summary" and s["result"] in ("won", "dead", "eagle", "timeout"), (g["log"], s.get("result"))
        row = {"map": int(g["stage"]), "variation": int(g["seed"]), "result": s["result"], "kills": sum(s["kills"].values()),
               "kills_by_type": s["kills"], "lives": s["deaths"], "seconds": s["game_seconds"], "score": s.get("score"),
               "answers": s["turns"], "output_tokens": s["tokens"].get("output_tokens", 0),
               "cost": s["total_cost_usd"] or 0.0, "log": g["log"]}
        if team:
            m = s["p2"]
            row.update(kills=row["kills"] + sum(m["kills"].values()), lives=row["lives"] + m["deaths"],
                       answers=row["answers"] + m["turns"], output_tokens=row["output_tokens"] + m["tokens"].get("output_tokens", 0),
                       score=None if s.get("score") is None or m.get("score") is None else s["score"] + m["score"])
        out.append(row)
    return out


def builtin(path: Path) -> list[dict]:
    rows = [json.loads(line) for line in open(path)]
    return [{"map": int(r["stage"]), "variation": int(r["seed"]), "result": r["result"], "kills": r["kills"],
             "lives": r["lives_lost"], "seconds": r["game_seconds"], "score": r.get("score")} for r in rows]


games: dict[str, dict[str, list[dict]]] = {}
for table, sets in SINGLE.items():
    games[table] = {name: [r for lab in labels for r in single(lab, team=table == "team35")] for name, labels in sets.items()}
auto = builtin(ROOT / "2026-11-01-allmaps/builtin-ai/autopilot-maps1-35-variations6-13.jsonl")
CKEYS = {(m, v) for m in range(1, 36) for v in (6, 7, 8)}
games["common105"]["Built-in game AI"] = [r for r in auto if (r["map"], r["variation"]) in CKEYS]
EKEYS = {(r["map"], r["variation"]) for r in games["effort"]["Claude Haiku 5.5, medium"]}
games["effort"]["Built-in game AI"] = [r for r in auto if (r["map"], r["variation"]) in EKEYS]
games["team35"]["Built-in game AI"] = builtin(ROOT / "2026-11-02-team/autopilot-team-35.jsonl")
# Scripted baselines written by the 2026-11-04 baseline work (one JSON line per game), if present.
BASELINES = Path(os.environ.get("BASELINES_DIR", ROOT / "2026-11-04-baselines" / "per-game"))  # override only to test
for f in sorted(BASELINES.glob("*.jsonl")):
    rows = [json.loads(line) for line in open(f) if line.strip()]
    name = rows[0].get("player") or f"Scripted {rows[0].get('policy') or f.stem} (baseline)"
    games["common105"][name] = [{"map": int(r.get("map", r.get("stage"))), "variation": int(r.get("variation", r.get("seed"))),
                                 "result": r["result"], "kills": r["kills"], "lives": r["lives_lost"],
                                 "seconds": r.get("game_seconds"), "score": r.get("score"), "baseline_file": f.name}
                                for r in rows if (int(r.get("map", r.get("stage"))), int(r.get("variation", r.get("seed")))) in CKEYS]
for name, rows in games["common105"].items():
    rows[:] = [r for r in rows if (r["map"], r["variation"]) in CKEYS]
    keys = sorted((r["map"], r["variation"]) for r in rows)
    assert keys == sorted(CKEYS), (name, len(keys))


def versus(label: str) -> list[dict]:
    out = []
    for g in manifests[label]["games"]:
        recs = logs[g["log"]]
        s = recs[-1]
        row = {"label": label, "map": int(g["stage"]), "variation": int(g["seed"]), "p1": g["p1"]["name"],
               "p2": g["p2"]["name"], "result": s["result"] if s["type"] == "summary" else None,
               "finished": s["type"] == "summary" and not s.get("api_error") and s["result"] in FINISHED,
               "seconds": s.get("game_seconds"), "points": s.get("collected"),
               "cost": s.get("total_cost_usd")}
        if label in ("v4m-hl", "d35-hl"):
            first = next(r for r in recs if r["type"] == "turn")["prompt"]
            hit = re.findall(r"your shot would hit the eagle about ([0-9.]+) (turns?|frames)", first)
            row["soonest_hit_turns"] = min(float(x) * (1 if u.startswith("turn") else 1 / 30) for x, u in hit)
        out.append(row)
    return out


vs = {lab: versus(lab) for lab in DUEL + HINT + REPEAT + RACE if lab in manifests}
OUT.mkdir(exist_ok=True)
(OUT / "games.json").write_text(json.dumps(games, indent=0, sort_keys=True))
(OUT / "versus_games.json").write_text(json.dumps(vs, indent=0, sort_keys=True))
print({t: {n: len(r) for n, r in s.items()} for t, s in games.items()})
print({lab: len(r) for lab, r in vs.items()})
