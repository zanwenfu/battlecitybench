"""Sol's step of the partial-view re-ask (A4): plan results/2026-12-08-pv-reask/plan.md, section 19.

GPT-6.1 Sol answers every counted moment in the three message versions (T true, N no content, F false), once each: the
saved rules and turn texts of outputs/prompts.jsonl.xz, unchanged, the same texts the scripts and Haiku answered. Each
answer is one request to Amazon Bedrock's OpenAI-compatible route through the harness's OpenAI player
(python/battle_city_bench/llm/openai_compat.py), with the settings of the 14 Dec Sol re-ask
(results/2026-12-14-plan-removed-reask/tools/probe5.py, PROBE_MODEL=sol), which are the paper's Sol settings:
global.openai.gpt-6.1-sol, reasoning effort medium, at most 2,048 output tokens, the answer format enforced as a schema
(prompt 1.2-pv-talk's, with its message field), the rules marked for Bedrock's prompt cache; the short-lived key read
from the file AWS_BEARER_TOKEN_BEDROCK_FILE before every request. 4 requests at once; in each batch the first request
of each rules text goes alone, so the cache is written once before the others read it. This process lowers its own
priority to nice 10 or more. Sol's answers are never pooled with Haiku's: their own files, listener "sol".

The dry run is the default: a stand-in for the OpenAI client answers, and nothing is sent anywhere. Real requests need
--real, and only after the plan's section 19 is committed (the user's yes: Tue 15 Dec 2026, between 7:39 and 7:56 pm ET).

  python3 -I tools/pv_sol.py check                                 every saved text and rule as drawn; Sol's batches
  python3 -I tools/pv_sol.py run BATCH ANSWERS [--real]            BATCH: sample, s1 or s2 (dry run unless --real)
  python3 -I tools/pv_sol.py drycheck ANSWERS...                   the dry run's answers are the planted ones, and the
                                                                   report recovers the planted effect exactly
  python3 -I tools/pv_sol.py stopcheck                             the stop rules, broken stand-ins (free)
  python3 -I tools/pv_sol.py report ANSWERS... [--out FILE]        the plan's report on the moments answered so far

Stop rules (plan sections 8 and 19): new requests stop at the first validity failure (an error after the player's
retries, an answer from another model, an answer the price table cannot price, or a text whose hash differs from the
saved one), and once the cost of all Sol answers in the answers file's folder reaches STOP_NEW_AT_USD, so requests in
flight cannot take it past HARD_USD. A real batch after the sample does not start if the answers so far project the
whole run above PROJECT_LIMIT_USD. An outcome is never a reason to stop.
"""
from __future__ import annotations

import collections
import datetime
import hashlib
import importlib.util
import json
import os
import random
import sys
import tempfile
import threading
import types
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
FOLDER = HERE.parent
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


H = _load("pv_haiku", HERE / "pv_haiku.py")  # Haiku's runner: the checked loading of every text, the planted effect
R = H.R  # pv_reask: the measure, the tests, the report

from battle_city_bench.llm.pricing import answer_cost  # noqa: E402
from battle_city_bench.llm.prompt import TALK_SCHEMA, build_rules_pv  # noqa: E402

SOL = "global.openai.gpt-6.1-sol"
BEDROCK = "https://bedrock-runtime.us-east-1.amazonaws.com/openai/v1"
KEY_ENV = "AWS_BEARER_TOKEN_BEDROCK"  # the key is read from the file named by AWS_BEARER_TOKEN_BEDROCK_FILE
PARAMS = {"reasoning_effort": "medium", "max_completion_tokens": 2048}
WORKERS = 4
LISTENER = "sol"
VERSIONS = R.VERSIONS
TICKS, VIEW = H.TICKS, H.VIEW
# Sol's batches, by the draw's own random order (the moments' "rank"): the sample is the draw's sample (Haiku's 12
# moments), and the other 147 moments are split in two halves, each read before the next.
BATCHES = {"sample": (0, 12), "s1": (12, 86), "s2": (86, 159)}
HARD_USD = 4.00  # the user's spend stop for this re-ask, all batches together
MAX_ANSWER_USD = 0.05  # an answer's most: about 6,500 input tokens uncached ($0.013) and 2,048 out ($0.020), rounded up
STOP_NEW_AT_USD = HARD_USD - WORKERS * MAX_ANSWER_USD  # $3.80
PROJECT_LIMIT_USD = 3.50  # above this projection, stop and report before the rest
CALL_SEED = "2026-12-15-pv-reask-sol-calls-"
ALL = sum(hi - lo for lo, hi in BATCHES.values()) * len(VERSIONS)  # 477 answers


def batch_of(m: dict) -> str:
    return next(b for b, (lo, hi) in BATCHES.items() if lo <= m["rank"] < hi)


def check() -> int:
    systems, rows, moments = H.load()
    n = collections.Counter(batch_of(m) for m in moments)
    same = all((batch_of(m) == "sample") == (m["batch"] == "sample") for m in moments)
    users = [rows[(m["id"], v)]["user"] for m in moments for v in VERSIONS]
    print(f"{len(moments)} moments on {len({m['map'] for m in moments})} maps, {len(users)} texts to answer; Sol's "
          f"batches {dict(n)} (sample = the draw's sample: {same}). Every text matches its hash, its rules and its one "
          f"TEAM TALK line. Rules {sorted(len(s) for s in systems.values())} characters; turn texts "
          f"{min(map(len, users))}-{max(map(len, users))} characters.")
    return 0 if same and sorted(m["rank"] for m in moments) == list(range(len(moments))) else 1


# ---- The dry run's stand-in for the OpenAI client ----

class Stand:
    """The stand-in for the OpenAI client. It checks every request against the 14 Dec Sol settings and this re-ask's
    texts: the model, effort, output cap, the schema (the talk format, strict), the rules (the partial-view talk rules
    for the tank the text names, marked for the cache with the steady cache key), and a text that is one of the saved
    ones; no other argument. It answers like Bedrock: every field of the answer format (the planted answer), the model
    id, the finish reason, usage with cached and written tokens, and a reasoning field. The first request for a rules
    text writes the cache; later ones read it. `brk` breaks it on purpose from its `at`-th request: "model" (another
    model answers), "error" (the request fails every time), "length" (the token cap is hit), "spend" (every answer
    costs $0.50), "fields" (every answer drives 2.5 cells and turns, so cells and then_face are not null)."""

    def __init__(self, brk: str | None = None, at: int = 5) -> None:
        self.brk, self.at, self.calls, self.lock, self.cached = brk, at, 0, threading.Lock(), set()
        self.chat = self.completions = self
        self.api_key = "stand-in"
        _, rows, _ = H.load()
        self.saved = {H.text_hash(r["user"]) for (_, v), r in rows.items() if v in VERSIONS}
        self.rules = {slot: build_rules_pv(TICKS, slot, VIEW, talk=True) for slot in (0, 1)}

    def create(self, **kw):
        assert set(kw) == {"model", "messages", "reasoning_effort", "max_completion_tokens", "extra_body",
                           "response_format"}, sorted(kw)
        assert kw["model"] == SOL and kw["reasoning_effort"] == "medium" and kw["max_completion_tokens"] == 2048
        system_part, user_part = kw["messages"]
        assert system_part["role"] == "system" and user_part["role"] == "user"
        (block,) = system_part["content"]
        system, user = block["text"], user_part["content"]
        assert block["type"] == "text" and block["prompt_cache_breakpoint"] == {"mode": "explicit"}, "rules not marked"
        assert kw["extra_body"] == {"prompt_cache_options": {"mode": "explicit"}, "prompt_cache_key": "battle-city-"
                                    + hashlib.sha256(system.encode()).hexdigest()[:16]}, "not the steady cache key"
        fmt = kw["response_format"]
        assert fmt["type"] == "json_schema" and fmt["json_schema"]["strict"] is True
        assert fmt["json_schema"]["schema"] == TALK_SCHEMA, "not the talk answer format"
        slot = 0 if "\nYOU (P1):" in user else 1
        assert system == self.rules[slot], "not the partial-view talk rules for this tank"
        assert H.text_hash(user) in self.saved, "a text that is not one of the saved ones"
        with self.lock:
            self.calls += 1
            k = self.calls
            hit = system in self.cached
            self.cached.add(system)
        broken = self.brk is not None and k >= self.at
        if broken and self.brk == "error":
            raise RuntimeError("planted failure")
        answer = H.planted(system, user)[1]
        if broken and self.brk == "fields":
            answer = {**answer, "move": "left", "fire": True, "cells": 2.5, "then_face": "up", "message": "fields"}
        rules_tokens, text_tokens = len(system) // 4, len(user) // 4
        out = 50000 if broken and self.brk == "spend" else 150 + k % 50
        usage = types.SimpleNamespace(
            prompt_tokens=rules_tokens + text_tokens, completion_tokens=out,
            prompt_tokens_details=types.SimpleNamespace(cached_tokens=rules_tokens if hit else 0,
                                                        cache_write_tokens=0 if hit else rules_tokens))
        msg = types.SimpleNamespace(content=json.dumps(answer), refusal=None, model_extra={"reasoning": "stand-in"})
        finish = "length" if broken and self.brk == "length" else "stop"
        model = "global.openai.gpt-6-luna" if broken and self.brk == "model" else SOL
        return types.SimpleNamespace(choices=[types.SimpleNamespace(message=msg, finish_reason=finish)], usage=usage,
                                     model=model)


# ---- The run ----

def read_answers(paths) -> list[dict]:
    return [json.loads(x) for p in paths for x in Path(p).read_text().splitlines() if x.strip()]


def spent_in(folder: Path, real: bool = True) -> tuple[float, int]:
    """The cost and number of the Sol answers already in the folder's answers_sol_*.jsonl files: real answers for a
    real run, dry-run answers for a dry run, so a stray dry-run file cannot move the spend stop or the projection."""
    rows = [r for r in read_answers(sorted(folder.glob("answers_sol_*.jsonl"))) if bool(r.get("fake")) != real]
    return sum(r.get("cost_usd") or 0.0 for r in rows), len(rows)


def run(which: str, answers: str | Path, real: bool = False, stand: Stand | None = None) -> int:
    from battle_city_bench.llm.openai_compat import KEY_FILE_SUFFIX, OpenAIPlayer
    if which not in BATCHES:
        raise SystemExit(f"BATCH must be one of {tuple(BATCHES)}")
    answers = Path(answers)
    if not answers.name.startswith("answers_sol_"):
        raise SystemExit("the answers file must be named answers_sol_*.jsonl (the spend stop counts those files)")
    if real:
        key_file = os.environ.get(KEY_ENV + KEY_FILE_SUFFIX)
        if not key_file or not Path(key_file).is_file() or not Path(key_file).stat().st_size:
            raise SystemExit(f"stop: {KEY_ENV}{KEY_FILE_SUFFIX} names no key file")
    if os.nice(0) < 10:
        os.nice(10 - os.nice(0))
    systems, rows, moments = H.load()
    ids = [m["id"] for m in moments if batch_of(m) == which]
    slot_of = {m["id"]: m["slot"] for m in moments}
    hashes = {m["id"]: m["text_sha256"] for m in moments}
    jobs = [(i, v) for i in ids for v in VERSIONS]
    random.Random(CALL_SEED + which).shuffle(jobs)
    done = set()
    if answers.exists():
        old = read_answers([answers])
        if any(bool(r.get("fake")) == real for r in old):
            raise SystemExit("stop: this answers file mixes dry-run and real answers")
        # done: every answer Sol gave, usable or not. One it gave that cannot be used (cut at the token cap, a refusal,
        # a reply outside the format) is an outcome that heads nowhere (plan sections 5 and 19), never asked again. A
        # request that got no answer from Sol (a failure after the client's retries, or another model) is asked again.
        done = {(r["id"], r["version"]) for r in old if r.get("model") == SOL}
    jobs = [j for j in jobs if j not in done]
    before, n_before = spent_in(answers.parent, real)
    if real and which != "sample":
        if n_before == 0:
            raise SystemExit("stop: no answers yet to project the cost from; the sample comes first")
        projected = before / n_before * ALL
        if projected > PROJECT_LIMIT_USD:
            raise SystemExit(f"stop: the answers so far project the whole run at ${projected:.2f}, above "
                             f"${PROJECT_LIMIT_USD:.2f}; report before the rest")
    print(f"{which}: {len(ids)} moments, {len(jobs)} requests to make ({len(done)} already answered), {WORKERS} at "
          f"once, nice {os.nice(0)}; Sol answers so far cost ${before:.4f} ({n_before}); new requests stop at "
          f"${STOP_NEW_AT_USD:.2f}; " + ("REAL requests to Bedrock" if real else "dry run: nothing is sent")
          + f"; started {datetime.datetime.now().astimezone():%H:%M:%S %Z}.", flush=True)
    lock, local = threading.Lock(), threading.local()
    stopped: list[str] = []
    spent = [before]
    stand = None if real else (stand or Stand())

    def player():
        if not hasattr(local, "pl"):
            pl = OpenAIPlayer(model=SOL, base_url=BEDROCK, api_key_env=KEY_ENV, json_mode="schema", params=dict(PARAMS),
                              cache_rules=True, client=stand)
            pl.schema = TALK_SCHEMA
            local.pl = pl
        return local.pl

    def one(job):
        with lock:
            if stopped:
                return
            if spent[0] >= STOP_NEW_AT_USD:
                stopped.append(f"the spend stop: Sol answers have cost ${spent[0]:.4f}")
                return
        i, v = job
        r = rows[job]
        if H.text_hash(r["user"]) != hashes[i][v]:
            with lock:
                stopped.append(f"{i} {v}: the text differs from the saved one")
            return
        try:
            d = player().decide(systems[r["system"]], r["user"])
        except Exception as e:  # noqa: BLE001  (an error after the client's own retries ends the batch)
            d = types.SimpleNamespace(move=None, fire=None, cells=None, then_face=None, plan="", raw="",
                                      error=f"{type(e).__name__}: {str(e)[:300]}", model=None, usage={},
                                      latency_s=None, retries=None, stop_reason=None)
        message = None
        if d.raw:
            try:
                message = json.loads(d.raw).get("message")
            except json.JSONDecodeError:
                message = None
        cost = answer_cost(d.model, d.usage or {}, None) if d.model else 0.0
        rec = {"id": i, "version": v, "listener": LISTENER, "batch": which, "move": d.move, "fire": d.fire,
               "cells": d.cells, "then_face": d.then_face, "plan": d.plan, "message": message, "error": d.error,
               "stop_reason": d.stop_reason, "model": d.model, "usage": d.usage, "latency_s": d.latency_s,
               "retries": d.retries, "text_sha256": H.text_hash(r["user"]), "fake": not real,
               "at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "cost_usd": cost}
        with lock:
            spent[0] += cost or 0.0
            with answers.open("a") as f:
                f.write(json.dumps(rec) + "\n")
            if d.error:
                stopped.append(f"{i} {v}: error after {d.retries} retries: {d.error}")
            elif d.model != SOL:
                stopped.append(f"{i} {v}: answered by {d.model}, not {SOL}")
            elif cost is None:
                stopped.append(f"{i} {v}: the price table cannot price {d.model}")

    def guarded(job):
        try:
            one(job)
        except Exception as e:  # noqa: BLE001  (anything unexpected, e.g. a failed write, stops new requests)
            with lock:
                stopped.append(f"{job[0]} {job[1]}: unexpected {type(e).__name__}: {str(e)[:300]}")

    # The first request of each rules text alone, so the cache is written once; then the rest, 4 at once.
    first = [next(j for j in jobs if slot_of[j[0]] == s) for s in (0, 1) if any(slot_of[j[0]] == s for j in jobs)]
    for job in first:
        guarded(job)
    rest = [j for j in jobs if j not in first]
    with ThreadPoolExecutor(WORKERS) as ex:
        list(ex.map(guarded, rest))
    summary(which, answers, real)
    if stopped:
        print(f"STOPPED: {stopped[0]}", flush=True)
        return 1
    return 0


def summary(which: str, answers: Path, real: bool) -> None:
    got = [r for r in read_answers([answers]) if r["batch"] == which] if answers.exists() else []
    use = collections.Counter()
    for r in got:
        use.update(r.get("usage") or {})
    cost = sum(r.get("cost_usd") or 0 for r in got)
    total, n_total = spent_in(answers.parent, real)
    inputs = use["input_tokens"] + use["cache_read_input_tokens"] + use["cache_creation_input_tokens"]
    outs = [r["usage"]["output_tokens"] for r in got if r.get("usage")]
    lat = [r["latency_s"] for r in got if r.get("latency_s") is not None]
    usable = sum(r.get("move") is not None for r in got)
    print(f"{which}: {len(got)} answers in the file ({sum(bool(r.get('error')) for r in got)} with an error; usable "
          f"{usable}; models {dict(collections.Counter(r.get('model') for r in got))}; versions "
          f"{dict(sorted(collections.Counter(r['version'] for r in got).items()))}); tokens {dict(use)}; input read "
          f"from the cache {100 * use['cache_read_input_tokens'] / max(inputs, 1):.1f}%, answers without a cache read "
          f"{sum(not (r.get('usage') or {}).get('cache_read_input_tokens') for r in got)}; output tokens mean "
          f"{sum(outs) / max(len(outs), 1):.0f}, most {max(outs, default=0)}; latency mean "
          f"{sum(lat) / max(len(lat), 1):.1f} s; cost of this batch ${cost:.4f} (${cost / max(len(got), 1):.5f} an "
          f"answer), all Sol answers ${total:.4f} ({n_total}); projected whole run ${total / max(n_total, 1) * ALL:.2f}"
          f"{' (stand-in numbers)' if not real else ' on the AWS credit (price table)'}; finished "
          f"{datetime.datetime.now().astimezone():%H:%M:%S %Z}.", flush=True)


# ---- Checks of the dry run ----

def drycheck(paths) -> int:
    """The dry run's answers are exactly the planted ones (move, fire, cells, then_face, plan, message), and the report
    recovers the planted effect: H1, H2 and H3 computed here from the scripts' saved answers (the reader's where the
    hash picked it, else the deaf script's) equal the report's estimates."""
    systems, rows, moments = H.load()
    got = {(r["id"], r["version"]): r for r in sol_answers(read_answers(paths))}
    assert all(r["fake"] for r in got.values()), "a real answer among the dry run's"
    scripts = {(a["id"], a["version"], a["listener"]): a for a in read_answers([OUT / "answers_scripts.jsonl"])}
    keys = ("move", "fire", "cells", "then_face", "plan", "message")
    expected, differ, picked = {}, 0, collections.Counter()
    for m in moments:
        for v in VERSIONS:
            r = rows[(m["id"], v)]
            name, _ = H.planted(systems[r["system"]], r["user"])
            picked[(v, name)] += 1
            expected[(m["id"], v)] = scripts[(m["id"], v, name)]
            differ += (m["id"], v) not in got or any(got[(m["id"], v)][k] != expected[(m["id"], v)][k] for k in keys)
    print(f"dry run: {len(got)} answers for {len(moments)} moments x {len(VERSIONS)} versions; differing from the "
          f"planted answer: {differ}; planted: {dict(sorted(picked.items()))}")
    if differ:
        print("FAIL")
        return 1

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
    ok = len(got) == n * len(VERSIONS) and all(abs(want[k] - have[k]) < 1e-9 for k in want)
    print("planted effect (computed here) against the report: "
          + "; ".join(f"{k} {want[k]:+.2f} / {have[k]:+.2f}" for k in want) + f"; reading: {res['verdict']}")
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1


def stopcheck() -> int:
    """The stop rules, broken on purpose (free; stand-in only), each on batch s1 (222 requests): another model from the
    5th request, errors from the 5th, the token cap hit from the 5th, $0.50 an answer from the 1st (the spend stop), a
    wrong setting (the output cap changed); and every answer field kept when cells and then_face are set. Each broken
    run must stop and say why, with no more than the requests already in flight answered after the failure."""
    import contextlib
    import io
    ok = True
    cases = [("model", 5, 5, 5 + WORKERS, "answered by"), ("error", 5, 5, 5 + WORKERS, "planted failure"),
             ("length", 5, 5, 5 + WORKERS, "token limit"),
             ("spend", 1, 8, 8 + WORKERS, "the spend stop")]
    for brk, at, lo, hi, why in cases:
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "answers_sol_test.jsonl"
            stand = Stand(brk=brk, at=at)
            with contextlib.redirect_stdout(io.StringIO()) as said:
                code = run("s1", path, stand=stand)
            n = len(read_answers([path]))
            total = spent_in(Path(tmp), False)[0]
            good = code == 1 and lo <= n <= hi and why in said.getvalue()
            # resumed with a working stand-in: every request answered once; a request that got no answer from Sol is
            # asked again, an answer Sol gave that cannot be used is kept and not asked again
            first_rows = read_answers([path])
            with contextlib.redirect_stdout(io.StringIO()):
                code2 = run("s1", path, stand=Stand()) if brk != "spend" else 0
            rows = read_answers([path])
            keys = collections.Counter((r["id"], r["version"]) for r in rows)
            failed = {(r["id"], r["version"]) for r in first_rows if r.get("model") != SOL}
            kept = {(r["id"], r["version"]) for r in first_rows if r.get("error") and r.get("model") == SOL}
            resumed = brk == "spend" or (code2 == 0 and len(keys) == 222 and all(
                c == (2 if k in failed else 1) for k, c in keys.items()) and all(keys[k] == 1 for k in kept)
                and len(sol_answers(rows)) == 222 and all(a["model"] == SOL for a in sol_answers(rows)))
            good &= resumed
            ok &= good
            print(f"  broken stand-in '{brk}' from request {at}: exit {code}, {n} answers written of 222 (allowed "
                  f"{lo}-{hi}), cost ${total:.2f}, says why: {why in said.getvalue()}"
                  + ("" if brk == "spend" else f"; resumed: {len(keys)} of 222 answered, {len(failed)} request(s) "
                     f"without a Sol answer asked again, {len(kept)} unusable Sol answer(s) kept") + f": {'PASS' if good else 'FAIL'}")
    with tempfile.TemporaryDirectory() as tmp:  # a wrong setting: the stand-in refuses it, and the run stops at once
        path = Path(tmp) / "answers_sol_test.jsonl"
        PARAMS["max_completion_tokens"] = 1024
        try:
            import contextlib
            import io
            with contextlib.redirect_stdout(io.StringIO()) as said:
                code = run("s1", path, stand=Stand())
        finally:
            PARAMS["max_completion_tokens"] = 2048
        n = len(read_answers([path]))
        good = code == 1 and n == 1 and "AssertionError" in said.getvalue()
        ok &= good
        print(f"  a wrong output cap (1,024): exit {code}, {n} answers written: {'PASS' if good else 'FAIL'}")
    with tempfile.TemporaryDirectory() as tmp:  # every field of the answer format reaches the log
        path = Path(tmp) / "answers_sol_test.jsonl"
        import contextlib
        import io
        with contextlib.redirect_stdout(io.StringIO()):
            code = run("sample", path, stand=Stand(brk="fields", at=1))
        got = read_answers([path])
        good = (code == 0 and len(got) == 36 and all(
            (r["move"], r["fire"], r["cells"], r["then_face"], r["message"]) == ("left", True, 2.5, "up", "fields")
            and r["plan"] and r["stop_reason"] == "stop" and r["usage"]["output_tokens"] > 0 for r in got)
            and R.heads({"move": "left", "fire": False, "cells": 2.5, "then_face": "up"}, "down", {"up"}))
        ok &= good
        print(f"  every field set (cells 2.5, then_face up, fire, message): exit {code}, {len(got)} answers, all "
              f"fields kept and read by the measure: {'PASS' if good else 'FAIL'}")
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1


def sol_answers(rows: list[dict]) -> list[dict]:
    """One answer a moment and version: Sol's (usable, or an unusable outcome), else a request's failure. Answers from
    another model are never counted (the stop rule ends the batch, and the request is asked again)."""
    return H.final_answers([a for a in rows if a.get("model") in (SOL, None)])


def report(paths, out=None) -> int:
    """The plan's report (pv_reask.report) on the moments answered so far in all three versions, after checks of the
    answers themselves: no dry-run answer among real ones, every text hash as drawn, errors, models and cost."""
    _, _, moments = H.load()
    raw = [a for a in read_answers(paths) if a["listener"] == LISTENER]
    ans = sol_answers(raw)
    if len({bool(a.get("fake")) for a in raw}) > 1:
        raise SystemExit("stop: dry-run and real answers are mixed")
    hashes = {m["id"]: m["text_sha256"] for m in moments}
    bad = [a for a in ans if a["text_sha256"] != hashes[a["id"]][a["version"]]]
    have = collections.defaultdict(set)
    for a in ans:
        have[a["id"]].add(a["version"])
    full = [m for m in moments if have[m["id"]] >= set(VERSIONS)]
    use = collections.Counter()
    for a in raw:
        use.update(a.get("usage") or {})
    inputs = use["input_tokens"] + use["cache_read_input_tokens"] + use["cache_creation_input_tokens"]
    head = (f"Sol answers: {len(ans)} (requests {len(raw)}; {sum(bool(a.get('error')) for a in ans)} with an error; "
            f"dry run: {sorted({bool(a.get('fake')) for a in ans})}; answers from another model left out: "
            f"{sum(a.get('model') not in (SOL, None) for a in raw)}; models "
            f"{dict(collections.Counter(a.get('model') for a in ans))}; texts not as drawn: {len(bad)}); moments with "
            f"all three versions: {len(full)} of {len(moments)}; tokens (all requests) {dict(use)}, input read from "
            f"the cache {100 * use['cache_read_input_tokens'] / max(inputs, 1):.1f}%; cost of all requests "
            f"${sum(a.get('cost_usd') or 0 for a in raw):.4f} (price table), paid by the AWS credit through Bedrock.")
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
