"""The duel diagnosis on duels it has never seen (free: exact replay, no model; plan fixed first in
research_notes/duel_unseen_plan_2026-11-12.md).

    python -I results/2026-11-12-duels-unseen/tools/unseen_run.py new LOGDIR OUTDIR [WORKERS]     # the 770 games
    python -I results/2026-11-12-duels-unseen/tools/unseen_run.py check LOGDIR OUTDIR [WORKERS]   # 6 of the old 700

For each game: results/2026-11-04-duel-diagnosis/tools/diagnose.py's diagnose() unchanged (replay check, the first
turn after which the two sides are not mirror images, the two single-answer swaps), then prefix.py's measure (the
loser copies the winner's answers for j turns from the first difference; re-implemented here only because prefix.py
reads its arguments on import), then a plain count, from the logged turn text, of what each player answered when
RIGHT NOW said its line of fire reached the opponent's eagle (analyse.py, section 4c, the same rule).
'new' = the duel sweeps of results/2026-11-09-full-package (the 11 pairs with Sonnet or GLM); 'check' = 6 games of the
old 700, compared with results/2026-11-04-duel-diagnosis/per_game.csv.
Writes OUTDIR/diag_<mode>.jsonl and OUTDIR/prefix_<mode>.jsonl. Logs are unpacked into LOGDIR as needed.
"""
import collections
import csv
import json
import re
import sys
import tarfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
R = ROOT / "results"
sys.path.insert(0, str(ROOT / "python"))
sys.path.insert(0, str(R / "2026-11-04-duel-diagnosis" / "tools"))
import diagnose as D  # noqa: E402

FINISHED = {"p1", "p2", "draw", "timeout"}
LINE = re.compile(r"Your line of fire reaches THE OPPONENT'S EAGLE: ([^\n]*)")
NEW_ARCHIVES = ["2026-11-09-full-package/logs/full-results.tar.xz"]
OLD_ARCHIVES = ["2026-11-04-duel-35-maps/logs/duel-cheap-27-maps.tar.xz", "2026-11-04-duel-35-maps/logs/duel-jev-reruns.tar.xz",
                "2026-11-04-duel-35-maps/logs/duel-opus.tar.xz", "2026-11-04-duel-35-maps/logs/duel-sol.tar.xz",
                "2026-11-03-versus/logs/duel-versus-4-mirrored.tar.xz", "2026-11-04-duel-cut8/logs/duel-cut8.tar.xz"]


def manifests():
    return {p.stem: json.loads(p.read_text()) for p in sorted(R.glob("*/sweeps/*.json"))}


def wanted(mode):
    man = manifests()
    if mode == "new":
        labels = sorted(k for k, m in man.items() if k.startswith(("f-samples-", "f-half1-", "f-half2-"))
                        and m["games"] and "p1" in m["games"][0])
    else:
        labels = list(D.SWEEPS)
    out = []
    for label in labels:
        for g in man[label]["games"]:
            out.append({"sweep": label, "log": Path(g["log"]).name, "stage": int(g["stage"]), "seed": g["seed"],
                        "p1": g["p1"]["name"], "p2": g["p2"]["name"]})
    return out


def unpack(names, archives, logdir):
    logdir.mkdir(parents=True, exist_ok=True)
    need = {n for n in names if not (logdir / n).exists()}
    for a in archives:
        if not need:
            break
        with tarfile.open(R / a) as tar:
            for m in tar:
                name = Path(m.name).name
                if m.isfile() and name in need and not name.startswith("._"):
                    (logdir / name).write_bytes(tar.extractfile(m).read())
                    need.discard(name)
    assert not need, f"{len(need)} logs not found in the archives, e.g. {sorted(need)[:3]}"


def finished(games, logdir):
    out = []
    for g in games:
        path = logdir / g["log"]
        last = json.loads(path.read_text().rstrip().splitlines()[-1])
        if last["type"] != "summary" or last.get("api_error") or last["result"] not in FINISHED or g["p1"] == g["p2"]:
            continue
        out.append({**g, "path": str(path)})
    return out


def kinds(path):
    """Per player: what it answered on turns whose text had the eagle line, and on all turns (analyse.py 4c's rule)."""
    line, every = [collections.Counter(), collections.Counter()], [collections.Counter(), collections.Counter()]
    for t in map(json.loads, Path(path).read_text().splitlines()):
        if t["type"] != "turn":
            continue
        for slot, part in ((0, t), (1, t["p2"])):
            d = part["decision"]
            mv = d["move"]
            # An answer with no move in it (the first run stopped on one): its own kind, in none of the predicted ones.
            k = ("no move given" if not isinstance(mv, str) else "stands" if mv == "stop" else
                 "turns" if mv.startswith("face_") else "drives") + (" and fires" if d.get("fire") else ", holds fire")
            every[slot][k] += 1
            if LINE.search(part["prompt"]):
                line[slot][k] += 1
    return [dict(c) for c in line], [dict(c) for c in every]


def one(game):
    from battle_city_bench.env import BattleCityEnv
    row = D.diagnose(game)
    row["line_kinds"], row["all_kinds"] = kinds(game["path"])
    row["eagle_line_at_k"] = bool(row.get("k_prompt") and "Your line of fire reaches THE OPPONENT'S EAGLE" in row["k_prompt"])
    row.pop("k_prompt", None)
    row.pop("k_p2_prompt", None)
    pre = None
    if row["result"] in ("p1", "p2") and row["k"] is not None:
        recs = [json.loads(x) for x in Path(game["path"]).read_text().splitlines() if x.strip()]
        config = next(r for r in recs if r["type"] == "config")
        actions = [t["actions"] for t in recs if t["type"] == "turn"]
        w, k, outs = (0 if row["result"] == "p1" else 1), row["k"] - 1, []
        with BattleCityEnv() as env:
            for j in range(1, len(actions) - k + 1):
                alt = [list(a) for a in actions]
                for t in range(k, k + j):
                    alt[t][1 - w] = D.turned(actions[t][w])
                cf = D.play(env, config, alt)
                outs.append({"j": j, "result": cf["result"], "tick": cf["tick"]})
        pre = {"log": row["log"], "result": row["result"], "k": row["k"], "turns": row["turns"], "outcomes": outs}
    return row, pre


def main():
    mode, logdir, outdir = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
    workers = int(sys.argv[4]) if len(sys.argv) > 4 else 1
    outdir.mkdir(parents=True, exist_ok=True)
    games = wanted(mode)
    if mode == "check":
        ref = {r["log"]: r for r in csv.DictReader(open(R / "2026-11-04-duel-diagnosis" / "per_game.csv"))}
        decided = [g for g in games if ref.get(g["log"], {}).get("result") in ("p1", "p2")]
        games = decided[::max(1, len(decided) // 6)][:6]
    unpack([g["log"] for g in games], NEW_ARCHIVES if mode == "new" else OLD_ARCHIVES, logdir)
    games = finished(games, logdir)
    print(len(games), "games", flush=True)
    with ProcessPoolExecutor(max_workers=workers) as pool, open(outdir / f"diag_{mode}.jsonl", "w") as fd, \
            open(outdir / f"prefix_{mode}.jsonl", "w") as fp:
        for i, (row, pre) in enumerate(pool.map(one, games, chunksize=2)):
            fd.write(json.dumps(row) + "\n")
            if pre:
                fp.write(json.dumps(pre) + "\n")
            if (i + 1) % 50 == 0:
                print(i + 1, "done", flush=True)
    if mode == "check":
        bad = 0
        pre = {r["log"]: r for r in map(json.loads, open(outdir / "prefix_check.jsonl"))}
        for row in map(json.loads, open(outdir / "diag_check.jsonl")):
            want = ref[row["log"]]
            js = next((o["j"] for o in pre[row["log"]]["outcomes"] if o["result"] != row["result"]), None)
            got = (str(row["k"]), row["counterfactual"]["loser_copies_winner"]["result"], str(js), row["result"])
            exp = (want["first_state_difference"], want["a_loser_copies_winner"], want["jstar"], want["result"])
            ok = got == exp and not row["replay_problems"]
            bad += not ok
            print("ok " if ok else "BAD", row["log"][:60], "got", got, "expected", exp, "replay problems", len(row["replay_problems"]))
        print("check:", "passed" if not bad else f"{bad} FAILED")
        sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
