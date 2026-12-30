"""Question 2, adjusted: read the logs this analysis needs into small files in ../cache/ (free: no model, no key, no network).

    nice -n 10 python3 results/2026-11-08-q2-adjusted/tools/q2_extract.py      # from the repo root, about 15 s

Reads, for the 7 models on the 12 core maps:
  - their Table 1 (normal, prompt v1.2) games on variations 6, 7 and 8 (252 games; variation 6 is the pair of both rules);
  - every Table 1 game's kills (105 a model, variations 6-8 on 35 maps), for each model's strength;
  - the limited-bullets rule games (../../2026-11-08-limited-bullets/logs-paid-once/) and the three scripts' 72 games on the
    same maps (logs-scripts-v6.tar.xz), turn by turn, for the matched-window check in part 3.
Writes cache/normal-games.csv, cache/strength.csv, cache/turns.json.

Counts use the same code as the published tables (paid_summary.counts for the bullet fields; the stays() test of
still_summary.py, copied, for the staying fields), and the variation-6 rows are checked against paid-games.csv and
still-games.csv field by field: any difference stops the script.
"""
from __future__ import annotations

import csv
import json
import re
import sys
import tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[1]
BUL = ROOT / "results/2026-11-08-limited-bullets"
STILL = ROOT / "results/2026-11-08-new-rules-2"
sys.path.insert(0, str(BUL / "tools"))
from paid_summary import NAMES, counts  # noqa: E402
from read_paid import FIRED, TABLE1, records  # noqa: E402

KILLED = re.compile(r"^destroyed (\d+) enem(?:y|ies) \(\+\d+ points\)$")  # as in followups.py (describe_outcome in prompt.py)
CORE = (1, 10, 12, 13, 15, 17, 20, 25, 28, 29, 30, 34)
VARIATIONS = (6, 7, 8)
STILL_TURNS = 6  # 180 frames (prompt.STILL_LIMIT_FRAMES) at 30 frames a turn
# The archives that hold Table 1's games, scanned first; every other archive only if something is still missing.
FIRST = ("2026-11-01/logs/confirm-v1.2-haiku", "2026-11-01-allmaps/logs/allmaps-v1.2-haiku", "2026-11-02/logs/luna-v1.2-maps1-4",
         "2026-11-02/logs/luna-v1.2-maps5-35", "2026-11-02-sol/logs/sol-v1.2-105", "2026-11-01/logs/confirm-v1.2-sonnet",
         "2026-11-01-allmaps/logs/allmaps-v1.2-sonnet", "2026-11-02-opus/logs/opus-v1.2", "2026-11-02-glm5/logs/glm5-v1.2",
         "2026-11-02-jev/logs/jev-v1.2")


def stays(outcome):
    """still_summary.py's test, copied: the model chose not to drive (stopped, or only turned)."""
    o = (outcome or "").strip()
    return o.startswith("stayed") or o.startswith("now facing")


def turn_facts(r):
    o = r.get("outcome") or ""
    parts = [p.strip().rstrip(".") for p in o.split("; ")]
    fired = sum(int(m.group(1) or 1) for p in parts for m in [FIRED.match(p)] if m)
    kills = sum(int(m.group(1)) for p in parts for m in [KILLED.match(p)] if m)
    # s: stayed or only turned; b: tried to drive but was blocked (the rule counts it as standing still); x: anything else
    code = "s" if stays(o) else ("b" if "did not move" in parts[0] else "x")
    return int(bool(r["action"].get("fire"))), fired, kills, code


def still_counts(turns):
    """Longest run of staying answers (still_summary.py's longest_stay), the share that stay, and how many lives as-usual
    play would have lost to the rule: runs of 6 answers in a row without driving, counting blocked answers as the rule does
    (each 6 in a row is one life; the count starts again after it)."""
    run = best = run_sb = best_sb = count = would = 0
    for _, _, _, c in turns:
        run = run + 1 if c == "s" else 0
        best = max(best, run)
        run_sb = run_sb + 1 if c in "sb" else 0
        best_sb = max(best_sb, run_sb)
        count = count + 1 if c in "sb" else 0  # the rule's count, which starts again after each life it takes
        if count == STILL_TURNS:
            would, count = would + 1, 0
    return {"stays": sum(c == "s" for *_, c in turns), "blocked": sum(c == "b" for *_, c in turns), "longest_stay": best,
            "longest_still_or_blocked": best_sb, "would_lose": would}


def main():
    # Which logs: Table 1's manifests
    wanted, label_of = {}, {}
    for model, label in TABLE1.items():
        manifest = json.loads(next((ROOT / "results").glob(f"*/sweeps/{label}.json")).read_text())
        for g in manifest["games"]:
            stage, seed = int(g["stage"]), int(g["seed"])
            if seed in VARIATIONS:
                wanted[g["log"]] = (model, stage, seed)
    assert len(wanted) == 7 * 35 * 3, len(wanted)

    games, kills_all, turns_v6 = {}, {}, {}
    archives = [ROOT / "results" / f"{a}.tar.xz" for a in FIRST]
    archives += [a for a in sorted((ROOT / "results").glob("*/logs/*.tar.xz")) if a not in archives]
    for archive in archives:
        if len(kills_all) == len(wanted):
            break
        with tarfile.open(archive) as tar:
            for member in tar:
                key = wanted.get(member.name)
                if key is None or key in kills_all:
                    continue
                text = tar.extractfile(member).read().decode()
                if key[1] not in CORE:
                    last = json.loads(text.rstrip("\n").rsplit("\n", 1)[-1])
                    kills_all[key] = sum(last["kills"].values())
                    continue
                rows = records(text)
                tr = [r for r in rows if r.get("type") == "turn"]
                assert [r["turn"] for r in tr] == list(range(1, len(tr) + 1)) and all(b["tick"] - a["tick"] == 30 for a, b in zip(tr, tr[1:])), member.name
                turns = [turn_facts(r) for r in tr]
                c = counts(rows, False)
                kills_all[key] = c["kills"]
                games[key] = {**c, **still_counts(turns), "asked_stop": sum(r["action"].get("move") == "stop" for r in rows
                                                                            if r.get("type") == "turn")}
                if key[2] == 6:
                    turns_v6[key] = turns
    missing = sorted(set(wanted.values()) - set(kills_all))
    assert not missing, f"not found: {missing[:5]} ... ({len(missing)})"

    # Check variation 6 against the published per-game files, field by field
    for path, fields in ((BUL / "paid-games.csv", ("result", "kills", "lives_lost", "answers", "asked_fire", "bullets", "firing_answers")),
                         (STILL / "still-games.csv", ("result", "kills", "lives_lost", "answers", "stays", "asked_stop", "longest_stay"))):
        rows = list(csv.DictReader(open(path)))
        assert len(rows) == 84, (path, len(rows))
        by_name = {v: k for k, v in NAMES.items()}
        for r in rows:
            g = games[(by_name[r["model"]], int(r["map"]), 6)]
            for f in fields:
                assert str(g[f]) == r[f"normal_{f}"], (path.name, r["model"], r["map"], f, g[f], r[f"normal_{f}"])
    print("variation 6 matches paid-games.csv and still-games.csv on every field")

    (HERE / "cache").mkdir(exist_ok=True)
    order = list(NAMES)
    keys = sorted(games, key=lambda k: (order.index(k[0]), k[1], k[2]))
    cols = ["model", "map", "variation", "result", "kills", "lives_lost", "answers", "asked_fire", "bullets", "firing_answers",
            "stays", "blocked", "asked_stop", "longest_stay", "longest_still_or_blocked", "would_lose"]
    with open(HERE / "cache/normal-games.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        for k in keys:
            w.writerow({"model": NAMES[k[0]], "map": k[1], "variation": k[2], **games[k]})
    with open(HERE / "cache/strength.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["model", "games", "kills_a_game", "v6", "v7", "v8"])
        for m in order:
            ks = {v: [kills_all[k] for k in kills_all if k[0] == m and k[2] == v] for v in VARIATIONS}
            assert all(len(x) == 35 for x in ks.values())
            allk = sum(ks.values(), [])
            w.writerow([NAMES[m], len(allk), f"{sum(allk) / len(allk):.4f}", *(f"{sum(ks[v]) / 35:.2f}" for v in VARIATIONS)])

    # Turn by turn, for part 3's matched windows: rule games, their normal games, and the scripts
    for (m, s, _), ts in turns_v6.items():
        assert sum(t[2] for t in ts) == games[(m, s, 6)]["kills"], ("outcome kills don't add up", m, s)
    out = {"normal": {f"{NAMES[m]}|{s}": [t[:3] for t in ts] for (m, s, _), ts in turns_v6.items()}}
    rule = {}
    for path in sorted((BUL / "logs-paid-once").glob("*.jsonl")):
        rows = records(path.read_text())
        c = rows[0]
        tr = [r for r in rows if r.get("type") == "turn"]
        assert [r["turn"] for r in tr] == list(range(1, len(tr) + 1)) and all(b["tick"] - a["tick"] == 30 for a, b in zip(tr, tr[1:]))
        ts = [turn_facts(r)[:3] for r in tr]
        assert sum(t[2] for t in ts) == sum(rows[-1]["kills"].values()), path.name
        rule[f"{NAMES[c['model']]}|{int(c['stage'])}"] = ts
    assert len(rule) == 84
    out["rule"] = rule
    scripts = {}
    with tarfile.open(BUL / "logs-scripts-v6.tar.xz") as tar:
        for m in tar:
            if not m.name.endswith(".jsonl"):
                continue
            rows = records(tar.extractfile(m).read().decode())
            policy = next(p for p in ("turret", "hint-safe", "thrifty") if f"-{p}_" in m.name or f"_{p}_" in m.name or f"-{p}-" in m.name)
            limited = rows[-1].get("ammo") is not None
            tr = [r for r in rows if r.get("type") == "turn"]
            assert all(b["tick"] - a["tick"] == 30 for a, b in zip(tr, tr[1:])), m.name
            ts = [turn_facts(r)[:3] for r in tr]
            assert sum(t[2] for t in ts) == sum(rows[-1]["kills"].values()), m.name
            c = counts(rows, limited)
            scripts[f"{policy}|{'rule' if limited else 'normal'}|{int(rows[0]['stage'])}"] = {
                "turns": ts, "kills": c["kills"], "firing_answers": c["firing_answers"], "answers": c["answers"],
                "asked_fire": c["asked_fire"], "result": c["result"]}
    assert len(scripts) == 72, len(scripts)
    out["scripts"] = scripts
    for side in ("normal", "rule"):
        assert len(out[side]) == 84, side
    (HERE / "cache/turns.json").write_text(json.dumps(out, separators=(",", ":")))
    print(f"wrote cache/: {len(keys)} normal games on the core maps, {len(kills_all)} Table 1 games' kills, "
          f"{len(rule)} rule games and {len(scripts)} script games turn by turn")


if __name__ == "__main__":
    main()
