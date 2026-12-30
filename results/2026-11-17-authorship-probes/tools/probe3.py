"""Do the tank's own messages count because it wrote them, or because there are more of them? Two new versions of the
first re-ask's 385 saved talk moments. Plan, fixed before any call: research_notes/authorship_probe_plan_2026-11-17.md.

    python3 -I tools/probe3.py build                         # free: builds and checks every text
    python3 -I tools/probe3.py run BATCH ANSWERS [--fake]    # BATCH: sample, b1, b2, b3; --fake calls no model
    python3 -I tools/probe3.py report ANSWERS... [--out F]   # free

    G  the teammate's messages only: version A's TEAM TALK (the game's last six messages) without the tank's own lines;
    H  the tank's own messages only: version A's TEAM TALK without the teammate's lines.
No older message fills the freed slots; with no line left, TEAM TALK reads as on a game's first turn. With A (both) and
F (none) from the earlier re-asks this is a 2 x 2. The first re-ask's tool (results/2026-11-16-talk-probes/tools/
probe.py) and the second's (results/2026-11-16-listening-probes/tools/probe2.py) are imported unchanged: moments, texts,
game readers, the command-line player's settings and the dry run's stand-in. Their answers for A, B, D and F are the
comparisons. `run` calls the harness's command-line player (the user's Claude subscription, every API-key variable
removed). Set BCB_PYTHON to run from a private copy of the package.
"""
import collections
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
SECOND = ROOT / "results" / "2026-11-16-listening-probes"
sys.path.insert(0, os.environ.get("BCB_PYTHON") or str(ROOT / "python"))
sys.path.insert(0, str(FIRST / "tools"))
sys.path.insert(0, str(SECOND / "tools"))

import probe as p1  # noqa: E402
import probe2 as p2  # noqa: E402
from battle_city_bench.llm.prompt import TALK_SCHEMA, TALK_SHOWN, add_talk, talk_block  # noqa: E402

VERSIONS = ("G", "H")
MOMENTS3 = FOLDER / "outputs" / "moments3.jsonl"
PROMPTS3 = FOLDER / "outputs" / "prompts3.jsonl.xz"
LINE = re.compile(r'^  turn \d+, (you|teammate): "')
EMPTY = "TEAM TALK: nothing said yet."
HEAD = "TEAM TALK (oldest first):"


def keep_lines(block, who):
    """A's TEAM TALK with only the lines of `who` ("you" or "teammate"), in A's order; empty -> as on a first turn."""
    if block == EMPTY:
        return EMPTY
    lines = block.split("\n")
    assert lines[0] == HEAD and all(LINE.match(x) for x in lines[1:]), block[:200]
    kept = [x for x in lines[1:] if LINE.match(x).group(1) == who]
    return "\n".join([HEAD] + kept) if kept else EMPTY


def build():
    talk = p1.load_games("talk")
    systems, prompts = p1.read_prompts()
    moments = p1.read_moments()
    info = {m: [r for r in recs if r["type"] == "turn"] for m, recs in talk.items()}
    rows, out = [], []
    checks = collections.Counter()
    for mo in moments:
        m, t, s = mo["map"], mo["turn"], mo["slot"]
        said = p1.said_of(info[m])
        a = prompts[(mo["id"], "A")]
        assert a["system"] == f"talk-P{s + 1}" and a["schema"] == "talk", mo["id"]
        v12, block = p1.split_prompt(a["user"])
        before = [x for x in said if x[0] < t]
        assert talk_block(before, s) == block and add_talk(v12, block) == a["user"], mo["id"]
        checks["A rebuilt byte for byte"] += 1
        window = [x for x in before if x[2]][-TALK_SHOWN:]
        own = [x for x in window if x[1] == s]
        mate = [x for x in window if x[1] == 1 - s]
        texts = {"G": add_talk(v12, talk_block(mate, s)), "H": add_talk(v12, talk_block(own, s))}
        # The harness's own builder gives exactly A's lines minus one author's, and nothing else changes.
        for v, who in (("G", "teammate"), ("H", "you")):
            head, blk = p1.split_prompt(texts[v])
            assert head == v12, (mo["id"], v)
            assert blk == keep_lines(block, who), (mo["id"], v)
            checks[f"{v}: A's lines minus one author's, the rest identical"] += 1
        checks["moments with no own line in A's window (H = F's text)"] += not own
        checks["moments with no teammate line in A's window (G = F's text)"] += not mate
        rec = {"id": mo["id"], "map": m, "turn": t, "slot": s, "batch": mo["batch"], "own_lines": len(own),
               "mate_lines": len(mate), "text_sha256": {v: hashlib.sha256(x.encode()).hexdigest()[:16] for v, x in texts.items()}}
        out.append(rec)
        for v, x in texts.items():
            rows.append({"id": mo["id"], "version": v, "system": f"talk-P{s + 1}", "schema": "talk", "user": x})
    MOMENTS3.parent.mkdir(parents=True, exist_ok=True)
    MOMENTS3.write_text("".join(json.dumps(r) + "\n" for r in out))
    with lzma.open(PROMPTS3, "wt", encoding="utf-8", preset=9) as f:
        f.write(json.dumps({"systems": systems}) + "\n")
        for r in rows:
            f.write(json.dumps(r) + "\n")
    print(f"Moments: {len(out)}.")
    print("Checks:", dict(checks))
    print("Own and teammate lines in A's window (own, teammate): moments",
          dict(sorted(collections.Counter((r["own_lines"], r["mate_lines"]) for r in out).items())))
    print("Mean lines: own", round(sum(r["own_lines"] for r in out) / len(out), 2), "teammate",
          round(sum(r["mate_lines"] for r in out) / len(out), 2))
    print("Calls to make:", {v: sum(r["version"] == v for r in rows) for v in VERSIONS},
          "by batch:", dict(collections.Counter(r["batch"] for r in out for _ in VERSIONS)))
    ex = next(r for r in out if r["own_lines"] and r["mate_lines"])
    for v in VERSIONS:
        print(f"Example {v}, {ex['id']}:\n" + p1.split_prompt(next(x["user"] for x in rows if x["id"] == ex["id"] and x["version"] == v))[1])


class FakeRun3(p1.FakeRun):
    """The dry run's stand-in: the first re-ask's checks of command, environment and empty folder, then planted effects:
    staying put 40%, plus 6 points for each of the tank's own lines in TEAM TALK and nothing for the teammate's."""

    def __call__(self, cmd, input, capture_output, text, timeout, cwd, env):  # noqa: A002
        done = super().__call__(cmd, input, capture_output, text, timeout, cwd, env)
        out = json.loads(done.stdout)
        talk = input.rpartition("\nTEAM TALK")[2]
        own = len(re.findall(r'^  turn \d+, you: "', talk, re.M))
        h = int(hashlib.sha256(("authorship" + input).encode()).hexdigest(), 16) % 1000 / 1000
        out["structured_output"]["move"] = "stop" if h < 0.40 + 0.06 * own else "up"
        done.stdout = json.dumps(out)
        return done


def run(batch, answers, fake=False):
    from battle_city_bench.llm.claude_cli import ClaudeCLIPlayer
    systems, prompts = p1.read_prompts(PROMPTS3)
    ids = [r["id"] for r in map(json.loads, open(MOMENTS3)) if r["batch"] == batch]
    jobs = [(i, v) for i in ids for v in VERSIONS if (i, v) in prompts]
    random.Random(f"authorship-{batch}").shuffle(jobs)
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
            local.pl = ClaudeCLIPlayer(model=p1.MODEL, effort=p1.EFFORT, runner=FakeRun3() if fake else None)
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


def sign_flip_exact(values):
    """Exact two-sided sign-flip p for the sum of whole-number per-map sums (as results/2026-11-04-hints-off does)."""
    d = [abs(v) for v in values if v]
    dist = {0: 1}
    for x in d:
        nxt = collections.defaultdict(int)
        for s, c in dist.items():
            nxt[s + x] += c
            nxt[s - x] += c
        dist = nxt
    obs = abs(sum(values))
    return sum(c for s, c in dist.items() if abs(s) >= obs) / 2 ** len(d)


def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    out, worst = [0.0] * len(ps), 0.0
    for rank, i in enumerate(order):
        worst = max(worst, min(1.0, ps[i] * (len(ps) - rank)))
        out[i] = worst
    return out


def report(paths, out=None, earlier=True):
    moments = {r["id"]: r for r in map(json.loads, open(MOMENTS3))}
    ans = {}
    if earlier:
        for folder in (FIRST / "outputs", SECOND / "outputs"):
            for name in ("answers_sample.jsonl", "answers_b1.jsonl", "answers_b2.jsonl", "answers_b3.jsonl"):
                for line in open(folder / name):
                    if line.strip():
                        r = json.loads(line)
                        ans.setdefault((r["id"], r["version"]), r)
    new = {}
    for p in paths:
        for line in open(p):
            if line.strip():
                r = json.loads(line)
                new.setdefault((r["id"], r["version"]), r)
    assert not set(new) & set(ans), "new answers overlap earlier ones"
    ans.update(new)
    ok = lambda i, v: (i, v) in ans and not ans[(i, v)].get("error") and ans[(i, v)].get("move") is not None  # noqa: E731
    stay = lambda i, v: int(ans[(i, v)]["move"] == "stop")  # noqa: E731
    ids = sorted({i for i, _ in new})
    maps = sorted({moments[i]["map"] for i in ids})
    errors = sum(1 for r in new.values() if r.get("error"))
    L = [f"Answers read: {len(new)} new ({errors} with an error), {len(ids)} moments on {len(maps)} maps; "
         f"models {dict(collections.Counter(r.get('model') for r in new.values()))}; fake {sorted({r.get('fake') for r in new.values()})}; "
         f"retries {sum(r.get('retries') or 0 for r in new.values())}.", ""]

    def stats(sel, f):
        by_map = collections.defaultdict(list)
        for i in sel:
            by_map[moments[i]["map"]].append(f(i))
        ms = sorted(by_map)
        point = 100 * sum(sum(v) for v in by_map.values()) / len(sel)
        rng = random.Random(1)
        draws = []
        for _ in range(10000):
            rows = [x for _ in ms for x in by_map[rng.choice(ms)]]
            draws.append(100 * sum(rows) / len(rows))
        draws.sort()
        return point, draws[249], draws[9749], sign_flip_exact([sum(by_map[m]) for m in ms]), len(sel)

    L.append("Staying put (move is stop) at the same moments, each version with its usable answers:")
    for v, name in (("A", "as played: own and teammate lines"), ("H", "own lines only (new)"), ("G", "teammate lines only (new)"),
                    ("F", "no lines, talk rules"), ("B", "teammate silent: up to six own lines"), ("D", "no channel")):
        sel = [i for i in ids if ok(i, v)]
        if sel:
            pt, lo, hi, _, n = stats(sel, lambda i, v=v: stay(i, v))
            L.append(f"  {v} {name:40}: {pt:5.1f}% ({lo:.1f} to {hi:.1f}), n={n}")
    L.append("")
    L.append("Contrasts, points of staying put, paired at the same moments (95% interval, maps resampled; exact sign-flip p by map):")
    planned = [("H", "G", "PG1 own lines against teammate lines, same window"), ("H", "F", "PG2 own lines alone"),
               ("G", "F", "PG3 teammate lines alone"), ("A", "H", "PG4 teammate lines added to own")]
    extra = [("B", "H", "six own lines against the window's own lines"), ("A", "G", "own lines added to teammate lines"),
             ("A", "F", "both against none")]
    res = []
    for x, y, label in planned + extra:
        sel = [i for i in ids if ok(i, x) and ok(i, y)]
        if not sel:
            continue
        pt, lo, hi, p, n = stats(sel, lambda i, x=x, y=y: stay(i, x) - stay(i, y))
        res.append((x, y, label, pt, lo, hi, p, n))
    hp = holm([r[6] for r in res[:len(planned)]]) if len(res) >= len(planned) else []
    for k, (x, y, label, pt, lo, hi, p, n) in enumerate(res):
        tag = f", Holm over PG1-PG4 {hp[k]:.3f}" if k < len(hp) else ""
        L.append(f"  {x} - {y}, {label:48}: {pt:+5.1f} ({lo:+.1f} to {hi:+.1f}), p = {p:.3g}{tag}, n={n}"
                 f"{'  CLEAR' if lo > 0 or hi < 0 else ''}")
    both = [i for i in ids if all(ok(i, v) for v in "AHGF")]
    if both:
        pt, lo, hi, p, n = stats(both, lambda i: (stay(i, "A") - stay(i, "H")) - (stay(i, "G") - stay(i, "F")))
        L.append(f"  interaction (A - H) - (G - F): {pt:+5.1f} ({lo:+.1f} to {hi:+.1f}), p = {p:.3g}, n={n}")
    L.append("")
    # By how many lines the window held (descriptive).
    L.append("H - G by the tank's own lines in A's window (descriptive):")
    for k in sorted({moments[i]["own_lines"] for i in ids}):
        sel = [i for i in ids if moments[i]["own_lines"] == k and ok(i, "H") and ok(i, "G")]
        if sel:
            L.append(f"  {k} own lines: {100 * sum(stay(i, 'H') - stay(i, 'G') for i in sel) / len(sel):+5.1f} points, n={len(sel)}")
    use = [r.get("usage") or {} for r in new.values()]
    lat = sorted(r.get("latency_s") or 0 for r in new.values())
    L.append("")
    L.append(f"Tokens: input {sum(u.get('input_tokens', 0) for u in use)}, cache read {sum(u.get('cache_read_input_tokens', 0) for u in use)}, "
             f"cache write {sum(u.get('cache_creation_input_tokens', 0) for u in use)}, output {sum(u.get('output_tokens', 0) for u in use)}; "
             f"median latency {lat[len(lat) // 2] if lat else 0:.1f} s.")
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
        fake_only = "--fake-only" in args
        report([a for a in args if a != "--fake-only"], out, earlier=not fake_only)
    else:
        print(__doc__)
