"""One Haiku controlling both tanks against the Haiku pair: the measures fixed in
research_notes/joint_control_plan_2026-11-17.md (free; saved game records only; no game is played, no model is called).

    python3 -I results/2026-11-17-joint-control/tools/joint_report.py SCRATCH_DIR [OUT]      # repo root

The one-Haiku games: outputs/joint_runs.tar.xz (prompt 1.2-joint, maps 1-35 x variations 6-8). The Haiku pair: variation
6 is the talk test's no-talk arm (results/2026-11-14-talk-test), variations 7-8 results/2026-11-15-haiku-team-power.

A one-Haiku record holds both tanks' texts in one call's text. Each is first split back into the two tanks' texts (its
"P1'S PART" and "P2'S PART"), so the pair's measure functions (results/2026-11-15-haiku-team-power/tools/haiku_power.py)
read each tank's own text, as they do in the pair's games. One Haiku minus the pair, paired by map and variation; 95%
intervals from 10,000 resamples of the maps with their variations (seed 1).
  PJ1 wins                         each map's wins; exact sign-flip p by map
  PJ2 hits on the teammate a game  each map's count; exact sign-flip p by map
  PJ3 same target above chance     pooled (same - chance) / turns both go for an enemy; label swap by map
  PJ4 staying put                  pooled over the answers on the field; label swap by map
  PJ5 tokens read and written a turn (the pair's two calls together); PJ6 unusable answers (a share of calls)
Holm over PJ1-PJ4.
"""
import importlib.util
import io
import json
import random
import statistics
import sys
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
R = ROOT / "results"
OUT_DIR = Path(__file__).resolve().parents[1] / "outputs"
sys.path.insert(0, str(ROOT / "python"))

from battle_city_bench.llm.prompt import JOINT_PART_HEADS, JOINT_TURN_END, PLAN_LINE  # noqa: E402


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec)
    sys.modules[name] = m
    spec.loader.exec_module(m)
    return m


RV = module("review2_checks", R / "2026-11-16-review2-checks/tools/review2_checks.py")
HP = RV.HP


def split_turn_text(text):
    """A one-Haiku turn text -> (P1's text, P2's text), each without the plan line and closing line."""
    assert text.startswith(JOINT_PART_HEADS[0] + "\n") and text.endswith(JOINT_TURN_END), "not a one-Haiku turn text"
    body = text[len(JOINT_PART_HEADS[0]) + 1:]
    p1, sep, rest = body.partition("\n\n" + JOINT_PART_HEADS[1] + "\n")
    assert sep and JOINT_PART_HEADS[1] not in rest
    p2, sep, _ = rest.rpartition("\n" + PLAN_LINE)
    assert sep
    return p1, p2


def split_archive(archive, dest):
    """Write a copy of the one-Haiku archive whose turn records carry each tank's own text; return its path and usage."""
    usage = {}
    buf = io.BytesIO()
    with tarfile.open(archive) as src, tarfile.open(fileobj=buf, mode="w") as out:
        for m in src.getmembers():
            hit = HP.SEED.search(m.name)
            if not (m.isfile() and hit):
                continue
            records = [json.loads(line) for line in src.extractfile(m).read().decode().splitlines() if line.strip()]
            assert records[0].get("joint") and records[0].get("prompt_version") == "1.2-joint"
            read = written = calls = unusable = 0
            for r in records:
                if r.get("type") != "turn":
                    continue
                r["prompt"], r["p2"]["prompt"] = split_turn_text(r["prompt"])
                u = r["decision"].get("usage") or {}
                read += u.get("input_tokens", 0) + u.get("cache_read_input_tokens", 0) + u.get("cache_creation_input_tokens", 0)
                written += u.get("output_tokens", 0)
                calls += 1
                unusable += bool(r["decision"].get("error"))
            usage[(int(hit.group(1)), int(hit.group(2)))] = {"read": read, "written": written, "turns": calls, "calls": calls,
                                                             "unusable": unusable}
            data = "\n".join(json.dumps(r) for r in records).encode() + b"\n"
            info = tarfile.TarInfo(m.name)
            info.size = len(data)
            out.addfile(info, io.BytesIO(data))
    path = dest / "joint_split.tar"
    dest.mkdir(parents=True, exist_ok=True)
    path.write_bytes(buf.getvalue())
    return path, usage


def pair_usage(archives, keep):
    usage = {}
    for archive in archives:
        with tarfile.open(archive) as tar:
            for m in tar.getmembers():
                hit = HP.SEED.search(m.name)
                if not (m.isfile() and hit and keep(m.name)):
                    continue
                read = written = turns = calls = unusable = 0
                for line in tar.extractfile(m).read().decode().splitlines():
                    r = json.loads(line)
                    if r.get("type") != "turn":
                        continue
                    turns += 1
                    for part in (r, r["p2"]):
                        u = part["decision"].get("usage") or {}
                        read += u.get("input_tokens", 0) + u.get("cache_read_input_tokens", 0) + u.get("cache_creation_input_tokens", 0)
                        written += u.get("output_tokens", 0)
                        calls += 1
                        unusable += bool(part["decision"].get("error"))
                usage[(int(hit.group(1)), int(hit.group(2)))] = {"read": read, "written": written, "turns": turns,
                                                                 "calls": calls, "unusable": unusable}
    return usage


def boot(maps, fn, n=10_000, seed=1):
    rnd = random.Random(seed)
    xs = sorted(fn([maps[rnd.randrange(len(maps))] for _ in maps]) for _ in range(n))
    return xs[int(0.025 * n)], xs[int(0.975 * n) - 1]


def main(scratch, out=None, joint_archive=None):
    scratch = Path(scratch)
    assert not scratch.exists() or not any(scratch.iterdir()), "SCRATCH_DIR must be empty"
    split, ju = split_archive(Path(joint_archive) if joint_archive else OUT_DIR / "joint_runs.tar.xz", scratch / "split")
    one = HP.load([split], lambda n: True, scratch / "one")
    pair = {**HP.load(RV.TALK, lambda n: "-notalk_" in n and "_seed6." in n, scratch / "pair6"),
            **HP.load([R / "2026-11-15-haiku-team-power/outputs/haiku78_runs.tar.xz"], lambda n: "_seed7." in n or "_seed8." in n,
                      scratch / "pair78")}
    pu = {**pair_usage(RV.TALK, lambda n: "-notalk_" in n and "_seed6." in n),
          **pair_usage([R / "2026-11-15-haiku-team-power/outputs/haiku78_runs.tar.xz"], lambda n: "_seed7." in n or "_seed8." in n)}
    keys = sorted(set(one) & set(pair))
    partial = len(keys) < 105
    maps = sorted({m for m, _ in keys})
    by_map = {m: [k for k in keys if k[0] == m] for m in maps}
    mean = statistics.mean
    L = ["One Haiku controlling both tanks (prompt 1.2-joint) against the Haiku pair (v1.2): "
         f"{len(keys)} pairs, maps {maps[0]}-{maps[-1]} ({len(maps)}), variations {sorted({v for _, v in keys})}"
         + (" (PARTIAL: not the planned 105)" if partial else "") + ".",
         f"Kills from the turn outcomes match every summary: {'yes' if all(one[k]['match'] and pair[k]['match'] for k in keys) else 'NO'}.",
         ""]
    L.append(f"  {'team':12}{'won':>5}{'kills':>7}{'eagle lost':>11}{'both out':>9}{'lives lost':>11}{'s to clear*':>12}"
             f"{'hits on mate':>13}{'same target above chance':>26}{'staying put':>12}")
    for name, g in (("one Haiku", one), ("Haiku pair", pair)):
        gs = [g[k] for k in keys]
        L.append(f"  {name:12}{sum(x['won'] for x in gs):>5}{mean([x['kills'] for x in gs]):>7.2f}{sum(x['eagle'] for x in gs):>11}"
                 f"{sum(x['dead'] for x in gs):>9}{mean([x['lives'] for x in gs]):>11.2f}{mean([x['clear'] for x in gs]):>12.1f}"
                 f"{mean([x['ff'] for x in gs]):>13.2f}"
                 f"{100 * (sum(x['same'] for x in gs) - sum(x['chance'] for x in gs)) / max(1, sum(x['both'] for x in gs)):>+25.1f} "
                 f"{100 * sum(x['still'] for x in gs) / sum(x['field'] for x in gs):>11.1f}%")
    L.append("  * the game's seconds if won, else 180.")
    for v in sorted({v for _, v in keys}):
        ks = [k for k in keys if k[1] == v]
        L.append(f"  variation {v}: wins one Haiku {sum(one[k]['won'] for k in ks)}, Haiku pair {sum(pair[k]['won'] for k in ks)} of {len(ks)}")
    L += ["", "One Haiku minus the pair, paired by map and variation (95%; CLEAR: the interval excludes 0):"]
    rows = []
    d = {m: sum(one[k]["won"] - pair[k]["won"] for k in by_map[m]) for m in maps}
    rows.append(("PJ1 wins (points)", 100 * sum(d.values()) / len(keys),
                 boot(maps, lambda ms: 100 * sum(d[m] for m in ms) / sum(len(by_map[m]) for m in ms)),
                 RV.sign_flip_exact(list(d.values())), "sign-flip, exact"))
    d = {m: sum(one[k]["ff"] - pair[k]["ff"] for k in by_map[m]) for m in maps}
    rows.append(("PJ2 hits on the teammate a game", sum(d.values()) / len(keys),
                 boot(maps, lambda ms: sum(d[m] for m in ms) / sum(len(by_map[m]) for m in ms)),
                 RV.sign_flip_exact(list(d.values())), "sign-flip, exact"))
    per = {m: ((sum(one[k]["same"] - one[k]["chance"] for k in by_map[m]), sum(one[k]["both"] for k in by_map[m])),
               (sum(pair[k]["same"] - pair[k]["chance"] for k in by_map[m]), sum(pair[k]["both"] for k in by_map[m]))) for m in maps}
    if all(sum(per[m][a][1] for m in maps) for a in (0, 1)):
        est, p = RV.swap_pooled(per)
        rows.append(("PJ3 same target above chance (points)", 100 * est,
                     boot(maps, lambda ms: 100 * (sum(per[m][0][0] for m in ms) / max(1, sum(per[m][0][1] for m in ms))
                                                  - sum(per[m][1][0] for m in ms) / max(1, sum(per[m][1][1] for m in ms)))),
                     p, "label swap by map"))
    else:  # only with stand-ins that never go for an enemy
        rows.append(("PJ3 same target above chance (points)", float("nan"), (float("nan"), float("nan")), float("nan"),
                     "NOT COMPUTABLE: no turn on which both tanks go for an enemy"))
    per = {m: ((sum(one[k]["still"] for k in by_map[m]), sum(one[k]["field"] for k in by_map[m])),
               (sum(pair[k]["still"] for k in by_map[m]), sum(pair[k]["field"] for k in by_map[m]))) for m in maps}
    est, p = RV.swap_pooled(per)
    rows.append(("PJ4 staying put (points)", 100 * est,
                 boot(maps, lambda ms: 100 * (sum(per[m][0][0] for m in ms) / sum(per[m][0][1] for m in ms)
                                              - sum(per[m][1][0] for m in ms) / sum(per[m][1][1] for m in ms))),
                 p, "label swap by map"))
    ok = [i for i, r in enumerate(rows) if r[3] == r[3]]  # Holm over the computable planned tests
    adj = [float("nan")] * len(rows)
    for i, a in zip(ok, RV.holm([rows[i][3] for i in ok])):
        adj[i] = a
    for (label, est, (lo, hi), p, how), a in zip(rows, adj):
        clear = "  CLEAR" if lo > 0 or hi < 0 else ""
        L.append(f"  {label:42}{est:+8.2f}  ({lo:+.2f} to {hi:+.2f}); p = {p:.4f} ({how}); Holm {a:.4f}{clear}")
    for label, f in (("win ratio (net share of pairs)", lambda ms: mean([HP.win_ratio_point(one[k], pair[k]) for m in ms for k in by_map[m]])),
                     ("team kills", lambda ms: mean([one[k]["kills"] - pair[k]["kills"] for m in ms for k in by_map[m]])),
                     ("eagle lost (points)", lambda ms: 100 * mean([one[k]["eagle"] - pair[k]["eagle"] for m in ms for k in by_map[m]])),
                     ("both tanks out (points)", lambda ms: 100 * mean([one[k]["dead"] - pair[k]["dead"] for m in ms for k in by_map[m]])),
                     ("lives lost", lambda ms: mean([one[k]["lives"] - pair[k]["lives"] for m in ms for k in by_map[m]])),
                     ("seconds to clear", lambda ms: mean([one[k]["clear"] - pair[k]["clear"] for m in ms for k in by_map[m]]))):
        lo, hi = boot(maps, f)
        L.append(f"  {label:42}{f(maps):+8.2f}  ({lo:+.2f} to {hi:+.2f}){'  CLEAR' if lo > 0 or hi < 0 else ''}   (descriptive)")
    L += ["", "Computation and answers (PJ5, PJ6):"]
    for name, u in (("one Haiku", ju), ("Haiku pair", pu)):
        us = [u[k] for k in keys]
        turns = sum(x["turns"] for x in us)
        calls = sum(x["calls"] for x in us)
        L.append(f"  {name:12} calls a turn {calls / turns:.2f}; tokens read a turn {sum(x['read'] for x in us) / turns:,.0f}, "
                 f"written a turn {sum(x['written'] for x in us) / turns:,.0f}; unusable answers {sum(x['unusable'] for x in us)} of "
                 f"{calls} calls ({100 * sum(x['unusable'] for x in us) / calls:.2f}%)")
    text = "\n".join(L) + "\n"
    if out:
        Path(out).write_text(text)
    print(text)


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--archive=")]
    archive = next((a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--archive=")), None)
    main(args[0], args[1] if len(args) > 1 else None, archive)
