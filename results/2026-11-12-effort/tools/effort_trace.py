"""More reasoning inside one model: the saved games of Sonnet and Haiku at medium and at high effort (prompt v1.2,
maps 1-4 x variations 6-13, 32 games a setting; Table 3 of results/paper), traced like the base games (free; no model;
12 Nov 2026). Asked for by both reviews of results/2026-11-12-top-venue-review: Sonnet at medium returns reasoning on
0.2% of its answers, so "Opus and Sol against the rest" could partly be a setting.

    python3 -I results/2026-11-12-effort/tools/effort_trace.py OUTFILE SETTING [SETTING ...] [--seeds 6-8]

Each game is read from its validated archived log. Every answer becomes a row of the turn table
(results/2026-11-10-moments/tools/turn_table.make_row), every kill is traced to its shot (kill_frames.game_job) and
sorted (kill_report.classify: shown, offered = hinted; own line, led, at a spawn = other), every lost life is replayed
(death_whatif.game_job) and sorted (death_report.classify: warned = drove into a named line or named as facing you;
foreseeable, not named; not foreseeable = turned, appeared, killer not found). Shooting-ahead moments and shots at an
empty line are counted as in sections 10 and 22 of the moments README, with the same code. Nothing is redefined here.
Writes one JSON line per game.
"""
import json
import sys
import tarfile
import tempfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
MOMENTS = ROOT / "results/2026-11-10-moments/tools"
sys.path.insert(0, str(ROOT / "python"))
sys.path.insert(0, str(MOMENTS))
SETTINGS = {"Sonnet-medium": "confirm-v1.2-sonnet", "Sonnet-high": "confirm-v1.2-sonnet-high-final",
            "Haiku-medium": "confirm-v1.2-haiku", "Haiku-high": "confirm-v1.2-haiku-high"}
DIRS = ("up", "down", "left", "right")
HINTED, OTHER = ("shown", "offered"), ("own line", "led", "at a spawn")
WARNED, NOT_FORESEEABLE = ("drove into a named line", "named as facing you"), ("turned", "appeared", "killer not found")


def logs(label):
    """(map, variation) -> log text, for the setting's 32 validated games."""
    manifest = json.loads(next((ROOT / "results").glob(f"*/sweeps/{label}.json")).read_text())
    validated = set()
    for v in (ROOT / "results").glob("*/validation.json"):
        validated |= {g["log"] for g in json.loads(v.read_text())["games"] if not g["problems"]}
    want = {g["log"]: (int(g["stage"]), int(g["seed"])) for g in manifest["games"]}
    assert all(name in validated for name in want), label
    out = {}
    for archive in sorted(a for a in (ROOT / "results").glob("*/logs/*.tar.xz") if not a.name.startswith("._")):
        if len(out) == len(want):
            break
        with tarfile.open(archive) as tar:
            for m in tar.getmembers():
                name = m.name.rsplit("/", 1)[-1]
                if name in want and want[name] not in out:
                    out[want[name]] = (name, tar.extractfile(m).read().decode())
    assert len(out) == len(want) == 32, (label, len(out))
    return out


def trace_game(setting, name, text, workdir):
    import ahead_moments as AM
    import death_report as DR
    import death_whatif as DW
    import kill_frames as KF
    import kill_report as KR
    from turn_table import make_row
    path = Path(workdir) / name
    path.write_text(text)
    recs = [json.loads(line) for line in text.splitlines() if line.strip()]
    cfg, summ = recs[0], recs[-1]
    rows = {}
    for t in recs:
        if t["type"] == "turn" and t.get("prompt"):
            rows[t["turn"]] = make_row(t, t["prompt"])
    c = Counter(games=1)
    kills, logged = KF.game_job((setting, path))
    by_shot = {}
    for k in kills:
        kind, _ = KR.classify(k, rows.get(k.get("fired_turn")))
        c["k:" + kind] += 1
        by_shot.setdefault(k.get("fired_turn"), []).append(kind)
    c["kills traced"], c["kills logged"] = len(kills), logged
    for d in DW.game_job((setting, path)):
        _, why, _ = DR.classify(d, rows.get(d["turn"]), rows.get(d["turn"] - 1))
        c["d:" + why] += 1
        c["lives traced"] += 1
        c["lives failed check"] += not d["check"]
    AM.GAP = 6.0
    for t, r in rows.items():
        me = r.get("me")
        if not me or not r.get("a"):
            continue
        c["answers"] += 1
        mv, cells, tf, fire = r["a"]
        in_place = mv == "stop" or (mv or "").startswith("face_")
        c["fires"] += bool(fire)
        c["stays"] += in_place
        kinds = by_shot.get(t, [])
        if any(v and v[0] == "enemy" for v in r["lof"].values()):
            c["shown"] += 1
            c["shown kill"] += "shown" in kinds
        d = (me[2] if mv == "stop" else mv[5:]) if in_place else None
        if fire and d and (r["lof"].get(d) or [None])[0] in ("map edge", "steel"):
            c["empty"] += 1
            c["empty hit"] += any(x in OTHER for x in kinds)
        if me[4] == "ready" and not any(v and v[0] == "enemy" for v in r["lof"].values()):
            opts = [d2 for d2 in DIRS if AM.ahead(r, d2)]
            if opts:
                c["ahead moments"] += 1
                c["fired ahead"] += bool(fire and in_place and AM.face_after(r["a"], me) in opts)
    c["hinted"] = sum(c["k:" + x] for x in HINTED)
    c["other"] = sum(c["k:" + x] for x in OTHER)
    c["warned"] = sum(c["d:" + x] for x in WARNED)
    c["foreseeable"] = c["d:foreseeable, not named"]
    c["not foreseeable"] = sum(c["d:" + x] for x in NOT_FORESEEABLE)
    path.unlink()
    return {"setting": setting, "map": int(cfg["stage"]), "variation": int(cfg["seed"]), "result": summ.get("result"),
            "kills": sum(summ["kills"].values()), "lives_lost": summ.get("deaths"), "game_seconds": summ.get("game_seconds"),
            "thinking": sum(1 for t in recs if t["type"] == "turn" and (t.get("decision") or {}).get("thinking")),
            "c": dict(c)}


def main(outfile, settings, seeds):
    with open(outfile, "a") as out, tempfile.TemporaryDirectory() as work:
        for s in settings:
            n = 0
            for (mp, var), (name, text) in sorted(logs(SETTINGS[s]).items()):
                if var not in seeds:
                    continue
                g = trace_game(s, name, text, work)
                out.write(json.dumps(g) + "\n")
                out.flush()
                n += 1
            print(s, n, "games traced", flush=True)


if __name__ == "__main__":
    args = sys.argv[2:]
    seeds = range(6, 14)
    if "--seeds" in args:
        i = args.index("--seeds")
        lo, _, hi = args[i + 1].partition("-")
        seeds = range(int(lo), int(hi or lo) + 1)
        args = args[:i] + args[i + 2:]
    main(sys.argv[1], args, seeds)
