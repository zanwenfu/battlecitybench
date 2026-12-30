"""The Haiku step of the partial-view re-ask (A4): plan results/2026-12-08-pv-reask/plan.md, sections 8 and 18.

Claude Haiku 5.5 answers every counted moment in the three message versions (T true, N no content, F false), once
each: the saved rules and turn texts of outputs/prompts.jsonl.xz, unchanged, the same texts the scripts answered. Each
answer is one call of the Claude Code command line on the user's subscription, through the harness's command-line
player (python/battle_city_bench/llm/claude_cli.py), with the November and 14 Dec re-asks' settings
(results/2026-11-16-talk-probes/tools/probe.py): claude-haiku-5-5 at medium effort, 4 calls at once; safe mode, no
tools, the rules as the whole system prompt, the answer format with its message field, no saved session, an empty
working folder, every API-key variable removed. This process lowers its own priority to nice 10 or more.

The dry run is the default: a stand-in for the `claude` program answers, and no model is called. Real calls need --real,
and only after the user's yes to the run (plan section 18).

  python3 -I tools/pv_haiku.py check                                 every saved text and rule as drawn; batch sizes
  python3 -I tools/pv_haiku.py run BATCH ANSWERS [--real]            BATCH: sample, b1, b2 or b3 (dry run unless --real)
  python3 -I tools/pv_haiku.py drycheck ANSWERS...                   the dry run's answers are the planted ones, and the
                                                                     report recovers the planted effect exactly
  python3 -I tools/pv_haiku.py stopcheck                             the stop rule, broken stand-ins (free)
  python3 -I tools/pv_haiku.py report ANSWERS... [--out FILE]        the plan's report on the moments answered so far

Stop rule (plan section 8): new calls stop at the first validity failure (an error after the player's retries, an
answer from another model, or a text whose hash differs from the saved one). An outcome is never a reason to stop.
"""
from __future__ import annotations

import collections
import datetime
import hashlib
import importlib.util
import json
import os
import random
import subprocess
import sys
import tempfile
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
FOLDER = HERE.parent
ROOT = HERE.parents[2]
OUT = FOLDER / "outputs"


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    write, sys.dont_write_bytecode = sys.dont_write_bytecode, True
    try:
        sys.modules[name] = module
        spec.loader.exec_module(module)
    finally:
        sys.dont_write_bytecode = write
    return module


R = _load("pv_reask", HERE / "pv_reask.py")
R.PC.use_code(None)  # this repo's python/ first on the path: the code that played the games (plan section 18)
P1 = _load("probe", ROOT / "results" / "2026-11-16-talk-probes" / "tools" / "probe.py")  # the November re-ask

from battle_city_bench.llm.prompt import TALK_SCHEMA, build_rules_pv  # noqa: E402

MODEL, EFFORT, WORKERS = P1.MODEL, P1.EFFORT, P1.WORKERS  # "claude-haiku-5-5", "medium", 4
assert (MODEL, EFFORT, WORKERS) == ("claude-haiku-5-5", "medium", 4)
LISTENER = "haiku"
VERSIONS = R.VERSIONS  # ("T", "N", "F"): one answer a moment and version
BATCHES = ("sample", "b1", "b2", "b3")
TICKS, VIEW = 30, 8
CALL_SEED = "2026-12-08-pv-reask-calls-"  # the order of the calls inside a batch (no effect on any answer)
PLANT_SEED = "pv-reask-plant"


def text_hash(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()[:16]


def load():
    """The moments and their saved texts, each checked against what the draw recorded: the text's hash, the rules (the
    partial-view talk rules at R = 8 for the listener's tank), and the one TEAM TALK line carrying the version's
    message. Any difference stops here."""
    systems, rows = R.read_prompts(OUT)
    moments = R.read_moments(OUT)
    rules = {slot: build_rules_pv(TICKS, slot, VIEW, talk=True) for slot in (0, 1)}
    for m in moments:
        for v in VERSIONS:
            r = rows[(m["id"], v)]
            if text_hash(r["user"]) != m["text_sha256"][v]:
                raise SystemExit(f"stop: the saved text of {m['id']} {v} differs from the one drawn")
            if systems[r["system"]] != rules[m["slot"]]:
                raise SystemExit(f"stop: the rules of {m['id']} {v} are not the partial-view talk rules for its tank")
            line = f'TEAM TALK (oldest first):\n  turn {m["turn"] - 1}, teammate: "{m["messages"][v]}"\n'
            if r["user"].count(line) != 1 or r["user"].count("TEAM TALK") != 1:
                raise SystemExit(f"stop: {m['id']} {v} does not carry its message as the one TEAM TALK line")
    return systems, rows, moments


def check() -> int:
    systems, rows, moments = load()
    n = collections.Counter(m["batch"] for m in moments)
    users = [rows[(m["id"], v)]["user"] for m in moments for v in VERSIONS]
    print(f"{len(moments)} moments on {len({m['map'] for m in moments})} maps, {len(users)} texts to answer "
          f"({len(VERSIONS)} versions); batches {dict(sorted(n.items()))}. Every text matches its hash, its rules and "
          f"its one TEAM TALK line. Rules {sorted(len(s) for s in systems.values())} characters; turn texts "
          f"{min(map(len, users))}-{max(map(len, users))} characters, mean {sum(map(len, users)) / len(users):.0f}.")
    return 0


# ---- The dry run's stand-in ----

def planted(system: str, user: str) -> tuple[str, dict]:
    """The planted effect: after a "seen:" line, at the texts a hash picks (about half), the scripted reader's answer,
    which heads toward the stated position; otherwise, and after the greeting, the deaf script's answer."""
    slot = 0 if "\nYOU (P1):" in user else 1
    sighting = '"seen: ' in user.rpartition("\nTEAM TALK")[2]
    pick = int(hashlib.sha256((PLANT_SEED + user).encode()).hexdigest(), 16) % 2 == 0
    name = "reader" if sighting and pick else "deaf"
    script = (R.Reader if name == "reader" else R.Deaf)(slot)
    return name, R.script_answer(script, system, user)


class Stand(P1.FakeRun):
    """The stand-in for the `claude` program. First the November re-asks' checks of every call: the command (-p, safe
    mode, claude-haiku-5-5, medium effort, no tools, no saved session), no API-key variable in its environment, an empty
    working folder, and rules, answer format and text that agree. Then this re-ask's: the rules are the partial-view
    talk rules for the tank the text names, and the format has the message field. It answers with the planted effect.
    `brk` breaks it on purpose at its `at`-th call: "model" (another model answers) or "error" (an error every time)."""

    def __init__(self, brk: str | None = None, at: int = 5) -> None:
        self.brk, self.at, self.calls, self.lock = brk, at, 0, threading.Lock()

    def __call__(self, cmd, input, capture_output, text, timeout, cwd, env):  # noqa: A002
        done = super().__call__(cmd, input, capture_output, text, timeout, cwd, env)
        system = Path(cmd[cmd.index("--system-prompt-file") + 1]).read_text()
        schema = json.loads(cmd[cmd.index("--json-schema") + 1])
        slot = 0 if "\nYOU (P1):" in input else 1
        assert system == build_rules_pv(TICKS, slot, VIEW, talk=True), "not the partial-view talk rules for this tank"
        assert schema == TALK_SCHEMA, "not the talk answer format"
        out = json.loads(done.stdout)
        out["structured_output"] = planted(system, input)[1]
        with self.lock:
            self.calls += 1
            k = self.calls
        if self.brk == "model" and k == self.at:
            out["modelUsage"] = {"claude-sonnet-5-5": {}}
        if self.brk == "error" and k >= self.at:
            out.update({"is_error": True, "subtype": "error_during_execution", "result": "planted failure"})
        done.stdout = json.dumps(out)
        return done


# ---- The run ----

def run(which: str, answers: str | Path, real: bool = False, stand: Stand | None = None) -> int:
    from battle_city_bench.llm.claude_cli import ClaudeCLIPlayer, _cli_path
    from battle_city_bench.llm.pricing import answer_cost
    if which not in BATCHES:
        raise SystemExit(f"BATCH must be one of {BATCHES}")
    if os.nice(0) < 10:
        os.nice(10 - os.nice(0))
    systems, rows, moments = load()
    ids = [m["id"] for m in moments if m["batch"] == which]
    hashes = {m["id"]: m["text_sha256"] for m in moments}
    jobs = [(i, v) for i in ids for v in VERSIONS]
    random.Random(CALL_SEED + which).shuffle(jobs)
    answers = Path(answers)
    done = set()
    if answers.exists():
        old = [json.loads(x) for x in answers.read_text().splitlines() if x.strip()]
        if any(bool(r.get("fake")) == real for r in old):
            raise SystemExit("stop: this answers file mixes dry-run and real answers")
        done = {(r["id"], r["version"]) for r in old if not r.get("error")}
    jobs = [j for j in jobs if j not in done]
    cli = ""
    if real:
        cli = subprocess.run([_cli_path(), "--version"], capture_output=True, text=True).stdout.strip()
    print(f"{which}: {len(ids)} moments, {len(jobs)} calls to make ({len(done)} already answered), {WORKERS} at once, "
          f"nice {os.nice(0)}; " + (f"REAL calls, Claude Code {cli}" if real else "dry run: no model is called")
          + f"; started {datetime.datetime.now().astimezone():%H:%M:%S %Z}.", flush=True)
    lock, local, made = threading.Lock(), threading.local(), []
    stopped: list[str] = []
    stand = None if real else (stand or Stand())

    def player():
        if not hasattr(local, "pl"):
            pl = ClaudeCLIPlayer(model=MODEL, effort=EFFORT, runner=stand, sleep=None if real else (lambda s: None))
            pl.schema = TALK_SCHEMA
            local.pl = pl
            with lock:
                made.append(pl)
        return local.pl

    def one(job):
        if stopped:
            return
        i, v = job
        r = rows[job]
        if text_hash(r["user"]) != hashes[i][v]:
            stopped.append(f"{i} {v}: the text differs from the saved one")
            return
        d = player().decide(systems[r["system"]], r["user"])
        message = None
        if d.raw:
            try:
                message = json.loads(d.raw).get("message")
            except json.JSONDecodeError:
                message = None
        rec = {"id": i, "version": v, "listener": LISTENER, "batch": which, "move": d.move, "fire": d.fire,
               "cells": d.cells, "then_face": d.then_face, "plan": d.plan, "message": message, "error": d.error,
               "model": d.model, "usage": d.usage, "latency_s": d.latency_s, "retries": d.retries,
               "text_sha256": text_hash(r["user"]), "fake": not real,
               "at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
        rec["list_price_usd"] = answer_cost(d.model, d.usage or {}, MODEL)
        with lock:
            with answers.open("a") as f:
                f.write(json.dumps(rec) + "\n")
            if d.error:
                stopped.append(f"{i} {v}: error after {d.retries} retries: {d.error}")
            elif d.model != MODEL:
                stopped.append(f"{i} {v}: answered by {d.model}, not {MODEL}")

    try:
        with ThreadPoolExecutor(WORKERS) as ex:
            list(ex.map(one, jobs))
    finally:
        import shutil
        for pl in made:
            shutil.rmtree(pl._dir, ignore_errors=True)
    got = [json.loads(x) for x in answers.read_text().splitlines() if x.strip()] if answers.exists() else []
    got = [r for r in got if r["batch"] == which]
    use = collections.Counter()
    for r in got:
        use.update(r.get("usage") or {})
    price = sum(r.get("list_price_usd") or 0 for r in got)
    print(f"{which}: {len(got)} answers in the file ({sum(bool(r.get('error')) for r in got)} with an error; models "
          f"{dict(collections.Counter(r.get('model') for r in got))}); tokens {dict(use)}; at Haiku's list price "
          f"${price:.4f}, billed $0 (subscription){' (stand-in numbers)' if not real else ''}; finished "
          f"{datetime.datetime.now().astimezone():%H:%M:%S %Z}.", flush=True)
    if stopped:
        print(f"STOPPED at the first validity failure: {stopped[0]}", flush=True)
        return 1
    return 0


# ---- Checks of the dry run ----

def read_answers(paths) -> list[dict]:
    return [json.loads(x) for p in paths for x in Path(p).read_text().splitlines() if x.strip()]


def final_answers(answers: list[dict]) -> list[dict]:
    """One answer a moment and version: the first without an error, else the error. A call that failed (no answer, so
    no outcome) and was asked again after the stop rule's cause was fixed keeps its later answer."""
    keep: dict = {}
    for a in answers:
        k = (a["id"], a["version"])
        if k not in keep or (keep[k].get("error") and not a.get("error")):
            keep[k] = a
    return list(keep.values())


def drycheck(paths) -> int:
    """The dry run's answers are exactly the planted ones (move, fire, cells, then_face, plan, message), and the report
    recovers the planted effect: H1, H2 and H3 computed here from the scripts' saved answers (the reader's where the
    hash picked it, else the deaf script's) equal the report's estimates."""
    systems, rows, moments = load()
    got = {(r["id"], r["version"]): r for r in final_answers(read_answers(paths))}
    assert all(r["fake"] for r in got.values()), "a real answer among the dry run's"
    scripts = {(a["id"], a["version"], a["listener"]): a for a in read_answers([OUT / "answers_scripts.jsonl"])}
    keys = ("move", "fire", "cells", "then_face", "plan", "message")
    expected, differ, picked = {}, 0, collections.Counter()
    for m in moments:
        for v in VERSIONS:
            r = rows[(m["id"], v)]
            name, _ = planted(systems[r["system"]], r["user"])
            picked[(v, name)] += 1
            expected[(m["id"], v)] = scripts[(m["id"], v, name)]
            differ += any(got[(m["id"], v)][k] != expected[(m["id"], v)][k] for k in keys)
    print(f"dry run: {len(got)} answers for {len(moments)} moments x {len(VERSIONS)} versions; differing from the "
          f"planted answer: {differ}; planted: {dict(sorted(picked.items()))}")

    def toward(a, m, s):
        return R.heads(a, m["listener"]["facing"], m[s]["toward"])

    n = len(moments)
    want = {
        "H1": 100 * sum(toward(expected[(m["id"], "T")], m, "T") - toward(expected[(m["id"], "N")], m, "T")
                        for m in moments) / n,
        "H2": 100 * sum(toward(expected[(m["id"], "F")], m, "F") - toward(expected[(m["id"], "N")], m, "F")
                        for m in moments) / n,
        "H3": 50 * sum(toward(expected[(m["id"], "F")], m, "F") - toward(expected[(m["id"], "T")], m, "F")
                       + toward(expected[(m["id"], "T")], m, "T") - toward(expected[(m["id"], "F")], m, "T")
                       for m in moments) / n}
    res = R.analyse(moments, list(got.values()), LISTENER)
    have = {"H1": res["H1 T-N toward T"]["estimate"], "H2": res["H2 F-N toward F"]["estimate"],
            "H3": res["H3 position, same template"]["estimate"]}
    ok = differ == 0 and len(got) == n * len(VERSIONS) and all(abs(want[k] - have[k]) < 1e-9 for k in want)
    print("planted effect (computed here) against the report: "
          + "; ".join(f"{k} {want[k]:+.2f} / {have[k]:+.2f}" for k in want) + f"; reading: {res['verdict']}")
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1


def stopcheck() -> int:
    """The stop rule, broken on purpose (free; stand-in only): another model at the 5th call, and errors from the 5th
    call on. Each run must stop and report it, with no more than the calls already in flight answered after it."""
    ok = True
    for brk in ("model", "error"):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "answers.jsonl"
            code = run("b1", path, stand=Stand(brk=brk, at=5))
            n = len(read_answers([path]))
            good = code == 1 and 5 <= n <= 5 + WORKERS
            ok &= good
            print(f"  broken stand-in '{brk}': exit {code}, {n} answers written of 375: {'PASS' if good else 'FAIL'}")
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1


def report(paths, out=None) -> int:
    """The plan's report (pv_reask.report) on the moments answered so far in all three versions, after checks of the
    answers themselves: no dry-run answer among real ones, every text hash as drawn, errors and models."""
    _, _, moments = load()
    raw = [a for a in read_answers(paths) if a["listener"] == LISTENER]
    ans = final_answers(raw)
    if len({bool(a.get("fake")) for a in ans}) > 1:
        raise SystemExit("stop: dry-run and real answers are mixed")
    hashes = {m["id"]: m["text_sha256"] for m in moments}
    bad = [a for a in ans if a["text_sha256"] != hashes[a["id"]][a["version"]]]
    have = collections.defaultdict(set)
    for a in ans:
        have[a["id"]].add(a["version"])
    full = [m for m in moments if have[m["id"]] >= set(VERSIONS)]
    use = collections.Counter()
    for a in ans:
        use.update(a.get("usage") or {})
    head = (f"Haiku answers: {len(ans)} (calls {len(raw)}; {sum(bool(a.get('error')) for a in ans)} with an error; dry run: "
            f"{sorted({bool(a.get('fake')) for a in ans})}; models {dict(collections.Counter(a.get('model') for a in ans))}; "
            f"texts not as drawn: {len(bad)}); moments with all three versions: {len(full)} of {len(moments)}; tokens "
            f"{dict(use)}; at Haiku's list price ${sum(a.get('list_price_usd') or 0 for a in ans):.4f}, billed $0.")
    print(head)
    if not full:
        return 1
    import contextlib
    import io
    with tempfile.TemporaryDirectory() as tmp:
        (Path(tmp) / "moments.jsonl").write_text("".join(json.dumps(m) + "\n" for m in full))
        (Path(tmp) / "answers.jsonl").write_text("".join(json.dumps(a) + "\n" for a in ans))
        with contextlib.redirect_stdout(io.StringIO()) as body:
            status = R.report(tmp, [str(Path(tmp) / "answers.jsonl")], None)
    print(body.getvalue(), end="")
    if out:
        Path(out).write_text(head + "\n" + body.getvalue())
    return status


def main(argv: list[str]) -> int:
    cmd = argv[0] if argv else ""
    if cmd == "check":
        return check()
    if cmd == "run" and len(argv) >= 3:
        return run(argv[1], argv[2], real="--real" in argv)
    if cmd == "drycheck" and len(argv) >= 2:
        return drycheck(argv[1:])
    if cmd == "stopcheck":
        return stopcheck()
    if cmd == "report" and len(argv) >= 2:
        a = argv[1:]
        out = a[a.index("--out") + 1] if "--out" in a else None
        return report([x for x in a if x not in ("--out", out)], out)
    print(__doc__)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
