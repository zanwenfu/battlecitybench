"""The re-ask without the tank's own plan (plan: research_notes/plan_removed_reask_plan_2026-12-14.md).

At the 385 saved moments of the November re-asks, six versions, all answered in this run:
  A, N, D     the stored prompts byte for byte (A as played and D no channel from the first re-ask; N content-free text
              from the content re-ask)
  A0, N0, D0  the same prompts with the line "YOUR PLAN FROM LAST TURN: <plan>" replaced by
              "YOUR PLAN FROM LAST TURN: (none yet)", what a tank sees on its first turn
Everything else comes from the November tools (results/2026-11-16-talk-probes/tools/probe.py, results/2026-11-17-content-
probes/tools/probe4.py): the model, effort, schema, workers, the command-line player and the dry run's stand-in.

  python3 -I tools/probe5.py check                       prompts built, one plan line replaced in each, sizes
  python3 -I tools/probe5.py run BATCH ANSWERS [--fake]  BATCH is sample, b1, b2 or b3 (the sample's 12 moments leave b1-b3)
  python3 -I tools/probe5.py report ANSWERS... [--out F]
"""
import collections
import datetime
import json
import os
import random
import sys
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "results" / "2026-11-17-content-probes" / "tools"))
import probe4 as p4  # noqa: E402  (it puts the first re-ask's tools and the package on the path)

p1 = p4.p1
PLAN = "\nYOUR PLAN FROM LAST TURN: "
NONE = "(none yet)"
BASE = {"A": "A", "N": "N", "D": "D", "A0": "A", "N0": "N", "D0": "D"}
VERSIONS = tuple(BASE)
SAMPLE_SEED = "2026-12-14-plan-removed-sample"
# Sol (added Mon 14 Dec, evening; the user's yes to "set up the Sol re-ask"): the paper's Sol settings (sweep flags
# --model global.openai.gpt-6.1-sol --effort medium --max-output-tokens 2048 --cache-rules, Bedrock's OpenAI route), the
# short-lived key read from the file AWS_BEARER_TOKEN_BEDROCK_FILE before every request. PROBE_MODEL=sol selects it;
# PROBE_VERSIONS limits the versions (Sol: A0,N0,D0); PROBE_HARD_USD stops new calls once the running cost passes it.
SOL = "global.openai.gpt-6.1-sol"
BEDROCK = "https://bedrock-runtime.us-east-1.amazonaws.com/openai/v1"


class FakeOpenAI:
    """Dry-run stand-in for the OpenAI client: checks each request's settings, answers in the schema it was given."""

    def __init__(self):
        self.chat = self
        self.completions = self
        self.api_key = "fake"

    def create(self, **kw):
        import types
        assert kw["model"] == SOL and kw["reasoning_effort"] == "medium" and kw["max_completion_tokens"] == 2048
        assert kw["extra_body"]["prompt_cache_options"] == {"mode": "explicit"}, "rules not marked for the cache"
        schema = kw["response_format"]["json_schema"]["schema"]
        user = kw["messages"][1]["content"]
        assert ("message" in schema["properties"]) == ("TEAM TALK" in user), "format and text disagree"
        stop = int(__import__("hashlib").sha256(user.encode()).hexdigest(), 16) % 2 == 0
        ans = {k: None for k in schema["properties"]}
        ans.update({"move": "stop" if stop else "up", "fire": False, "plan": "fake", "cells": None, "then_face": None})
        if "message" in schema["properties"]:
            ans["message"] = "fake"
        msg = types.SimpleNamespace(content=__import__("json").dumps(ans), refusal=None, model_extra={})
        usage = types.SimpleNamespace(prompt_tokens=6000, completion_tokens=400,
                                      prompt_tokens_details=types.SimpleNamespace(cached_tokens=4000, cache_write_tokens=0))
        return types.SimpleNamespace(choices=[types.SimpleNamespace(message=msg, finish_reason="stop")], usage=usage, model=SOL)


def drop_plan(user):
    head, sep, rest = user.partition(PLAN)
    assert sep and PLAN not in rest, "the plan line must appear exactly once"
    line, nl, tail = rest.partition("\n")
    assert line.strip() and line.strip() != NONE, "a moment whose plan is already empty"
    return head + PLAN + NONE + nl + tail


def load():
    sys1, pr1 = p1.read_prompts(p1.PROMPTS)
    sys4, pr4 = p1.read_prompts(p4.PROMPTS4)
    systems = {**sys1, **sys4}
    assert all(sys1[k] == sys4[k] for k in set(sys1) & set(sys4)), "system texts differ between the two files"
    moments = [json.loads(x) for x in p4.MOMENTS4.read_text().splitlines() if x.strip()]
    prompts = {}
    for m in moments:
        i = m["id"]
        for v, b in BASE.items():
            src = (pr4 if b == "N" else pr1)[(i, b)]
            user = src["user"] if v == b else drop_plan(src["user"])
            prompts[(i, v)] = {"system": src["system"], "user": user, "schema": src.get("schema", "talk")}
    sample = set(random.Random(SAMPLE_SEED).sample(sorted(m["id"] for m in moments), 12))
    batch = {m["id"]: ("sample" if m["id"] in sample else m["batch"]) for m in moments}
    return systems, prompts, moments, batch


def check():
    systems, prompts, moments, batch = load()
    n = collections.Counter(batch.values())
    same = sum(prompts[(m["id"], v)]["user"].replace(prompts[(m["id"], v)]["user"].partition(PLAN)[2].partition("\n")[0], "")
               == prompts[(m["id"], v + "0")]["user"].replace(NONE, "") for m in moments for v in ("A", "N", "D"))
    print(f"{len(moments)} moments, {len(prompts)} prompts, batches {dict(sorted(n.items()))}; "
          f"plan-removed prompts equal to their source apart from the plan line: {same} of {3 * len(moments)}")


def run(which, answers, fake=False):
    from battle_city_bench.llm.claude_cli import ClaudeCLIPlayer
    systems, prompts, moments, batch = load()
    ids = [m["id"] for m in moments if batch[m["id"]] == which]
    vs = tuple(x for x in os.environ.get("PROBE_VERSIONS", ",".join(VERSIONS)).split(",") if x)
    assert set(vs) <= set(VERSIONS), vs
    jobs = [(i, v) for i in ids for v in vs]
    sol = os.environ.get("PROBE_MODEL", "haiku") == "sol"
    hard = float(os.environ.get("PROBE_HARD_USD", "0") or 0)
    spent = [0.0]
    random.Random(f"plan-removed-{which}").shuffle(jobs)
    answers = Path(answers)
    done = set()
    if answers.exists():
        done = {(r["id"], r["version"]) for r in map(json.loads, filter(str.strip, answers.read_text().splitlines()))}
    jobs = [j for j in jobs if j not in done]
    workers = int(os.environ.get("PROBE_WORKERS", p1.WORKERS))
    print(f"{which}: {len(ids)} moments, {len(jobs)} calls ({len(done)} already answered), {workers} at once"
          f"{' (dry run: no model is called)' if fake else ''}.", flush=True)
    lock, local, made = threading.Lock(), threading.local(), []

    def player(schema):
        if not hasattr(local, "players"):
            local.players = {}
        if schema not in local.players:
            if sol:
                from battle_city_bench.llm.openai_compat import OpenAIPlayer
                pl = OpenAIPlayer(model=SOL, base_url=BEDROCK, api_key_env="AWS_BEARER_TOKEN_BEDROCK", json_mode="schema",
                                  params={"reasoning_effort": "medium", "max_completion_tokens": 2048}, cache_rules=True,
                                  client=FakeOpenAI() if fake else None)
            else:
                pl = ClaudeCLIPlayer(model=p1.MODEL, effort=p1.EFFORT, runner=p4.FakeRun4() if fake else None)
            pl.schema = p4.TALK_SCHEMA if schema == "talk" else p1.RESPONSE_SCHEMA  # D and D0: no message field
            local.players[schema] = pl
            with lock:
                made.append(pl)
        return local.players[schema]

    def one(job):
        i, v = job
        if hard and spent[0] >= hard:
            return
        pr = prompts[job]
        d = player(pr["schema"]).decide(systems[pr["system"]], pr["user"])
        rec = {"id": i, "version": v, "batch": which, "move": d.move, "fire": d.fire, "plan": d.plan,
               "error": d.error, "model": d.model, "usage": d.usage, "latency_s": d.latency_s, "retries": d.retries,
               "fake": fake, "at": datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}
        if sol:
            from battle_city_bench.llm.pricing import answer_cost
            rec["cost_usd"] = answer_cost(d.model, d.usage or {}, SOL)
        with lock:
            spent[0] += rec.get("cost_usd") or 0.0
            with answers.open("a") as f:
                f.write(json.dumps(rec) + "\n")

    try:
        with ThreadPoolExecutor(workers) as ex:
            list(ex.map(one, jobs))
    finally:
        import shutil
        for pl in made:
            if hasattr(pl, '_dir'):
                shutil.rmtree(pl._dir, ignore_errors=True)
    print(f"{which}: finished at {datetime.datetime.now(datetime.timezone.utc):%H:%M:%S} UTC; cost of this call "
          f"${spent[0]:.4f}{' (hard stop reached)' if hard and spent[0] >= hard else ''}.", flush=True)


def report(paths, out=None):
    _, _, moments, _ = load()
    mp = {m["id"]: m["map"] for m in moments}
    ans = {}
    for p in paths:
        for r in map(json.loads, filter(str.strip, Path(p).read_text().splitlines())):
            ans.setdefault((r["id"], r["version"]), r)
    ok = lambda i, v: (i, v) in ans and not ans[(i, v)].get("error") and ans[(i, v)].get("move") is not None  # noqa: E731
    stay = lambda i, v: int(ans[(i, v)]["move"] == "stop")  # noqa: E731
    ids = sorted({i for i, _ in ans})
    L = [f"Answers: {len(ans)} ({sum(1 for r in ans.values() if r.get('error'))} with an error), {len(ids)} moments; "
         f"models {dict(collections.Counter(r.get('model') for r in ans.values()))}; fake {sorted({r.get('fake') for r in ans.values()})}.", ""]

    def stats(sel, f):
        by = collections.defaultdict(list)
        for i in sel:
            by[mp[i]].append(f(i))
        ms = sorted(by)
        rng, draws = random.Random(1), []
        for _ in range(10000):
            rows = [x for _ in ms for x in by[rng.choice(ms)]]
            draws.append(100 * sum(rows) / len(rows))
        draws.sort()
        return 100 * sum(map(sum, by.values())) / len(sel), draws[249], draws[9749], p4.sign_flip_exact([sum(by[m]) for m in ms]), len(sel)

    L.append("Staying put (move is stop), each version with its usable answers:")
    for v in VERSIONS:
        sel = [i for i in ids if ok(i, v)]
        if sel:
            pt, lo, hi, _, n = stats(sel, lambda i, v=v: stay(i, v))
            L.append(f"  {v:3}: {pt:5.1f}% ({lo:.1f} to {hi:.1f}), n={n}")
    L += ["", "Contrasts in points, paired at the same moments (95% interval, maps resampled; exact sign-flip p by map):"]
    planned = [("A0", "D0", "Q1 the channel without the plan"), ("A0", "N0", "Q2 the real words without the plan")]
    extra = [("A", "D", "the channel with the plan (this run)"), ("A", "N", "the real words with the plan (this run)"),
             ("A", "A0", "removing the plan, as played"), ("D", "D0", "removing the plan, no channel"),
             ("N", "N0", "removing the plan, content-free text")]
    res = []
    for x, y, label in planned + extra:
        sel = [i for i in ids if ok(i, x) and ok(i, y)]
        if sel:
            res.append((label,) + stats(sel, lambda i, x=x, y=y: stay(i, x) - stay(i, y)))
    hp = p4.holm([r[4] for r in res[:2]]) if len(res) >= 2 else [None, None]
    for k, (label, pt, lo, hi, p, n) in enumerate(res):
        extra_p = f", Holm {hp[k]:.3f}" if k < 2 and hp[k] is not None else ""
        L.append(f"  {label}: {pt:+.1f} ({lo:+.1f} to {hi:+.1f}), p {p:.4f}{extra_p}, n={n}")
    keep = [r for r in res if r[0].startswith("the channel with")] + [r for r in res if r[0].startswith("Q1")]
    if len(keep) == 2:
        L.append(f"  change in the channel effect when the plan is removed: {keep[1][1] - keep[0][1]:+.1f} points (descriptive)")
    text = "\n".join(L) + "\n"
    print(text, end="")
    if out:
        Path(out).write_text(text)


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "check":
        check()
    elif cmd == "run":
        run(sys.argv[2], sys.argv[3], fake="--fake" in sys.argv)
    elif cmd == "report":
        a = sys.argv[2:]
        out = a[a.index("--out") + 1] if "--out" in a else None
        report([x for x in a if x not in ("--out", out)], out)
    else:
        print(__doc__)
