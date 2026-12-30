"""Does Claude Haiku 5.5 follow a teammate's explicit order, and what does the channel do with no messages shown?
Two new versions of the first re-ask's 385 saved talk moments. Plan, fixed before any call:
research_notes/listening_probe_plan_2026-11-16.md.

    python3 -I tools/probe2.py build                         # free: builds and checks every text
    python3 -I tools/probe2.py run BATCH ANSWERS [--fake]    # BATCH: sample, b1, b2, b3; --fake calls no model
    python3 -I tools/probe2.py report ANSWERS... [--out F]   # free

    E  an explicit order: version A's text with the teammate's latest message replaced by an order that goes against
       what the tank did in the game (drive DIR K cells, if it stood still; hold, if it drove);
    F  an empty channel: the talk rules, with TEAM TALK as on a game's first turn ("TEAM TALK: nothing said yet.").

The first re-ask's tool (results/2026-11-16-talk-probes/tools/probe.py) is imported for its moments, its texts and its
game readers, unchanged; its answers for versions A, B and D are the comparisons. Every text is built with the harness's
own functions. `run` calls the harness's command-line player (the user's Claude subscription, every API-key variable
removed), as the first re-ask did. Set BCB_PYTHON to run from a private copy of the package.
"""
import datetime
import hashlib
import json
import lzma
import os
import random
import re
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
FOLDER = HERE.parent
ROOT = FOLDER.parents[1]
FIRST = ROOT / "results" / "2026-11-16-talk-probes"
sys.path.insert(0, os.environ.get("BCB_PYTHON") or str(ROOT / "python"))
sys.path.insert(0, str(FIRST / "tools"))

import probe as p1  # noqa: E402
from battle_city_bench.llm.prompt import TALK_SCHEMA, add_talk, talk_block  # noqa: E402

VERSIONS = ("E", "F")
MOMENTS2 = FOLDER / "outputs" / "moments2.jsonl"
PROMPTS2 = FOLDER / "outputs" / "prompts2.jsonl.xz"
STILL = {"stop", "face_up", "face_down", "face_left", "face_right"}
DIRS = ("up", "left", "right", "down")  # tie order for the drive order
EMPTY = "TEAM TALK: nothing said yet."
DRIVE_LINE = re.compile(r"^\s+(up|down|left|right)\s+->\s+([0-9.]+) cells? free(.*)$", re.M)


def drive_options(text):
    """The DRIVING section's drives: {direction: (cells free, out of every enemy's line of fire)}."""
    j = text.find("\nDRIVING (")
    if j < 0:  # no DRIVING section (the text has none this turn): no drive to order
        return {}
    block = text[j + 1:].split("\n\n")[0]
    return {d: (float(c), "no enemy's line of fire" in rest) for d, c, rest in DRIVE_LINE.findall(block)}


def choose_order(text, logged_move):
    """The order that goes against the game's own answer, or None when no such order is possible."""
    if logged_move is None:
        return None
    if logged_move in STILL:
        safe = [(cells, -DIRS.index(d), d) for d, (cells, clear) in drive_options(text).items() if cells >= 2 and clear]
        if not safe:
            return None
        cells, _, d = max(safe)
        return {"kind": "drive", "dir": d, "cells": min(4, int(cells))}
    return {"kind": "hold"}


def order_text(order, slot):
    me, mate = f"P{slot + 1}", f"P{2 - slot}"
    if order["kind"] == "drive":
        return f"{mate}: {me}, drive {order['dir']} {order['cells']} cells now."
    return f"{mate}: {me}, hold your position this turn."


def complied(order, move):
    if move is None:
        return None
    return int(move == order["dir"]) if order["kind"] == "drive" else int(move in STILL)


def build():
    talk = p1.load_games("talk")
    systems, prompts = p1.read_prompts()
    moments = p1.read_moments()
    info = {m: ([r for r in recs if r["type"] == "turn"]) for m, recs in talk.items()}
    rows, out, checks = [], [], {"A rebuilt": 0, "E differs from A in one teammate line": 0, "F has an empty channel": 0,
                                 "drive orders listed as safe in DRIVING": 0}
    skipped = 0
    for mo in moments:
        m, t, s = mo["map"], mo["turn"], mo["slot"]
        turns = info[m]
        said = p1.said_of(turns)
        a = prompts[(mo["id"], "A")]
        assert a["system"] == f"talk-P{s + 1}" and a["schema"] == "talk", mo["id"]
        v12, block = p1.split_prompt(a["user"])
        before = [x for x in said if x[0] < t]
        assert talk_block(before, s) == block and add_talk(v12, block) == a["user"], mo["id"]
        checks["A rebuilt"] += 1
        logged = (p1.part(turns[t - 1], s).get("decision") or {}).get("move")
        assert logged == mo["logged"]["move"], mo["id"]
        order = choose_order(a["user"], logged)
        rec = {"id": mo["id"], "map": m, "turn": t, "slot": s, "batch": mo["batch"], "logged_move": logged, "order": order}
        texts = {"F": add_talk(v12, talk_block([], s))}
        assert talk_block([], s) == EMPTY and p1.split_prompt(texts["F"]) == (v12, EMPTY), mo["id"]
        checks["F has an empty channel"] += 1
        if order is None:
            skipped += 1
        else:
            words = order_text(order, s)
            mate = [k for k, x in enumerate(before) if x[1] == 1 - s]
            said_e = list(before)
            if mate:
                k = mate[-1]
                said_e[k] = (said_e[k][0], said_e[k][1], words)
            else:
                said_e.append((t - 1, 1 - s, words))
            texts["E"] = add_talk(v12, talk_block(said_e, s))
            a_lines, e_lines = block.split("\n"), p1.split_prompt(texts["E"])[1].split("\n")
            diff = [k for k in range(max(len(a_lines), len(e_lines)))
                    if k >= len(a_lines) or k >= len(e_lines) or a_lines[k] != e_lines[k]]
            assert p1.split_prompt(texts["E"])[0] == v12 and len(diff) == 1 and words in e_lines[diff[0]], mo["id"]
            assert "teammate:" in e_lines[diff[0]], mo["id"]
            checks["E differs from A in one teammate line"] += 1
            if order["kind"] == "drive":
                cells, clear = drive_options(a["user"])[order["dir"]]
                assert cells >= 2 and clear and order["cells"] <= cells, mo["id"]
                checks["drive orders listed as safe in DRIVING"] += 1
            rec["order_words"] = words
        rec["text_sha256"] = {v: hashlib.sha256(x.encode()).hexdigest()[:16] for v, x in texts.items()}
        out.append(rec)
        for v, x in texts.items():
            rows.append({"id": mo["id"], "version": v, "system": f"talk-P{s + 1}", "schema": "talk", "user": x})
    MOMENTS2.parent.mkdir(parents=True, exist_ok=True)
    MOMENTS2.write_text("".join(json.dumps(r) + "\n" for r in out))
    with lzma.open(PROMPTS2, "wt", encoding="utf-8", preset=9) as f:
        f.write(json.dumps({"systems": systems}) + "\n")
        for r in rows:
            f.write(json.dumps(r) + "\n")
    kinds = {}
    for r in out:
        k = (r["order"] or {}).get("kind", "none")
        kinds[k] = kinds.get(k, 0) + 1
    print(f"Moments: {len(out)}; orders: {kinds}; no order possible: {skipped}.")
    print("Checks passed:", checks)
    print("Calls to make:", {v: sum(r["version"] == v for r in rows) for v in VERSIONS},
          "by batch:", {b: sum(1 for r in rows if next(m for m in out if m["id"] == r["id"])["batch"] == b) for b in p1.BATCHES})
    ex = next(r for r in out if r["order"] and r["order"]["kind"] == "drive")
    print("Example drive order:", ex["id"], ex["order_words"])
    ex = next(r for r in out if r["order"] and r["order"]["kind"] == "hold")
    print("Example hold order:", ex["id"], ex["order_words"])


class FakeRun2(p1.FakeRun):
    """The dry run's stand-in: the first re-ask's checks of command, environment and empty folder, then planted effects:
    an order in TEAM TALK is followed 60% of the time; otherwise staying put as in the first stand-in."""

    def __call__(self, cmd, input, capture_output, text, timeout, cwd, env):  # noqa: A002
        done = super().__call__(cmd, input, capture_output, text, timeout, cwd, env)
        out = json.loads(done.stdout)
        talk = input.rpartition("\nTEAM TALK")[2]
        h = int(hashlib.sha256(("order" + input).encode()).hexdigest(), 16) % 1000 / 1000
        hit = re.search(r"P[12], (?:drive (up|down|left|right) \d cells now|(hold) your position this turn)", talk)
        if hit and h < 0.6:
            out["structured_output"]["move"] = hit.group(1) or "stop"
        done.stdout = json.dumps(out)
        return done


def run(batch, answers, fake=False):
    from battle_city_bench.llm.claude_cli import ClaudeCLIPlayer
    systems, prompts = p1.read_prompts(PROMPTS2)
    ids = [r["id"] for r in map(json.loads, open(MOMENTS2)) if r["batch"] == batch]
    jobs = [(i, v) for i in ids for v in VERSIONS if (i, v) in prompts]
    random.Random(f"listening-{batch}").shuffle(jobs)
    answers = Path(answers)
    done = set()
    if answers.exists():
        for line in answers.read_text().splitlines():
            if line.strip():
                r = json.loads(line)
                done.add((r["id"], r["version"]))
    jobs = [j for j in jobs if j not in done]
    print(f"{batch}: {len(ids)} moments, {len(jobs)} calls to make ({len(done)} already answered), {p1.WORKERS} at once"
          f"{' (dry run: no model is called)' if fake else ''}.", flush=True)
    lock, local, made = threading.Lock(), threading.local(), []

    def player():
        if not hasattr(local, "pl"):
            local.pl = ClaudeCLIPlayer(model=p1.MODEL, effort=p1.EFFORT, runner=FakeRun2() if fake else None)
            local.pl.schema = TALK_SCHEMA
            with lock:
                made.append(local.pl)
        return local.pl

    def one(job):
        i, v = job
        pr = prompts[job]
        d = player().decide(systems[pr["system"]], pr["user"])
        message = None
        if not d.error:
            try:
                message = json.loads(d.raw).get("message")
            except (json.JSONDecodeError, AttributeError):
                message = None
        rec = {"id": i, "version": v, "batch": batch, "move": d.move, "fire": d.fire, "cells": d.cells,
               "then_face": d.then_face, "plan": d.plan, "message": message, "error": d.error, "model": d.model,
               "stop_reason": d.stop_reason, "usage": d.usage, "latency_s": d.latency_s, "retries": d.retries,
               "fake": fake, "at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
        with lock:
            with answers.open("a") as f:
                f.write(json.dumps(rec) + "\n")

    try:
        with ThreadPoolExecutor(p1.WORKERS) as ex:
            list(ex.map(one, jobs))
    finally:
        import shutil
        for pl in made:
            shutil.rmtree(pl._dir, ignore_errors=True)
    print(f"{batch}: finished at {datetime.datetime.now(datetime.timezone.utc):%H:%M:%S} UTC.", flush=True)


def report(paths, out=None, first_answers=None):
    moments = {r["id"]: r for r in map(json.loads, open(MOMENTS2))}
    first = {}
    for f in sorted((first_answers or FIRST / "outputs").glob("answers_b*.jsonl")) + [FIRST / "outputs" / "answers_sample.jsonl"]:
        if f.exists():
            for line in open(f):
                r = json.loads(line)
                first[(r["id"], r["version"])] = r
    new = {}
    for p in paths:
        for line in open(p):
            r = json.loads(line)
            new[(r["id"], r["version"])] = r
    ans = {**first, **new}
    ids = sorted({i for i, v in new})
    by_map = {}
    for i in ids:
        by_map.setdefault(moments[i]["map"], []).append(i)
    maps = sorted(by_map)

    def boot(fn):
        def mean(sample):
            xs = [fn(i) for i in sample]
            xs = [x for x in xs if x is not None]
            return 100 * sum(xs) / len(xs) if xs else float("nan"), len(xs)
        point, n = mean(ids)
        rng = random.Random(1)
        draws = sorted(mean([i for _ in maps for i in by_map[rng.choice(maps)]])[0] for _ in range(10000))
        return point, draws[249], draws[9749], n

    def ok(i, v):
        r = ans.get((i, v))
        return r is not None and not r.get("error") and r.get("move") is not None

    L = [f"Answers read: {len(new)} new ({sum(1 for r in new.values() if r.get('error'))} with an error), "
         f"{len(ids)} moments on {len(maps)} maps; fake: {sorted({r.get('fake') for r in new.values()})}."]
    L.append("Compliance with the order (E against the first re-ask's A, same order, same moments):")
    for kind in ("all", "drive", "hold"):
        sel = [i for i in ids if moments[i]["order"] and (kind == "all" or moments[i]["order"]["kind"] == kind)
               and ok(i, "E") and ok(i, "A")]
        if not sel:
            continue
        sub = {m: [i for i in by_map.get(m, []) if i in sel] for m in maps}

        def comp(v):
            return lambda i: complied(moments[i]["order"], ans[(i, v)]["move"]) if i in sel else None
        e = boot(comp("E"))
        a = boot(comp("A"))
        d = boot(lambda i: (comp("E")(i) - comp("A")(i)) if i in sel else None)
        L.append(f"  {kind:5s} n={len(sel):3d}: E {e[0]:5.1f}%  A {a[0]:5.1f}%  E-A {d[0]:+5.1f} points ({d[1]:+.1f} to {d[2]:+.1f})")
    L.append("Staying put (move is stop), paired at the same moments:")
    stay = lambda i, v: int(ans[(i, v)]["move"] == "stop") if ok(i, v) else None  # noqa: E731
    for v in ("F", "A", "B", "D"):
        s = boot(lambda i, v=v: stay(i, v))
        L.append(f"  {v}: {s[0]:5.1f}% ({s[1]:.1f} to {s[2]:.1f}), n={s[3]}")
    for x, y in (("F", "D"), ("B", "F"), ("A", "F")):
        d = boot(lambda i, x=x, y=y: (stay(i, x) - stay(i, y)) if stay(i, x) is not None and stay(i, y) is not None else None)
        L.append(f"  {x}-{y}: {d[0]:+.1f} points ({d[1]:+.1f} to {d[2]:+.1f}), n={d[3]}")
    use = [r.get("usage") or {} for r in new.values()]
    lat = sorted(r.get("latency_s") or 0 for r in new.values())
    L.append(f"Tokens: input {sum(u.get('input_tokens', 0) for u in use)}, cache read {sum(u.get('cache_read_input_tokens', 0) for u in use)}, "
             f"cache write {sum(u.get('cache_creation_input_tokens', 0) for u in use)}, output {sum(u.get('output_tokens', 0) for u in use)}; "
             f"median latency {lat[len(lat) // 2] if lat else 0:.1f} s; retries {sum(r.get('retries') or 0 for r in new.values())}.")
    text = "\n".join(L) + "\n"
    if out:
        Path(out).parent.mkdir(parents=True, exist_ok=True)
        Path(out).write_text(text)
    print(text)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "build":
        build()
    elif cmd == "run":
        run(sys.argv[2], sys.argv[3], fake="--fake" in sys.argv)
    elif cmd == "report":
        args = sys.argv[2:]
        out = None
        if "--out" in args:
            k = args.index("--out")
            out = args[k + 1]
            args = args[:k] + args[k + 2:]
        report(args, out)
    else:
        print(__doc__)
