"""Luna asked again at its own talk moments (part R of research_notes/luna_teams_talk_plan_2026-11-17.md).

    python3 -I tools/luna_probe.py build                                   # free: picks the moments, builds and checks every text
    python3 -I tools/luna_probe.py run BATCH ANSWERS [--fake] [--workers N] [--max-cost USD]   # BATCH: sample, b1, b2
    python3 -I tools/luna_probe.py report ANSWERS... [--out F]             # free

Run from results/2026-11-17-luna-teams-talk/. Luna's talk games: outputs/luna_k_runs.tar.xz (maps 1-35, variation 6,
prompt 1.2-talk). The five versions of a moment (everything else exactly as the tank saw it):
    A  as played: the logged rules and text (rebuilt by the harness's own functions; must equal the log byte for byte);
    D  no channel: v1.2's team rules and the text without TEAM TALK; the answer has no message field;
    F  an empty channel: the talk rules, TEAM TALK as on a game's first turn ("TEAM TALK: nothing said yet.");
    G  the teammate's lines only: A's TEAM TALK (the game's six-message window) without the tank's own lines;
    H  the tank's own lines only: A's TEAM TALK without the teammate's lines.
Moments: 11 a map, drawn at random (seeded) among the answers given on the field from turn 2 on, as in the Haiku re-ask
(results/2026-11-16-talk-probes). That re-ask also left out moments for which no other map could lend a teammate's words
(its version C); with no version C here, that condition has no use and is not applied.

`run` calls Luna through Amazon Bedrock with the key in AWS_BEARER_TOKEN_BEDROCK (never printed or stored), at the
settings of Luna's games: gpt-6-luna at medium reasoning, the answer format as a strict schema, the rules cached, output
capped at 4,096 tokens. It keeps, for each answer, the moment, version, move, fire, cells, then_face, plan, message,
error, usage, latency, retries and the model's name. It stops before the logged cost passes --max-cost. With --fake, a
stand-in client answers instead (no key, no network) with a planted effect, to check the whole path and the report.
"""
import collections
import hashlib
import json
import lzma
import os
import random
import re
import statistics
import sys
import tarfile
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from types import SimpleNamespace

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[1]
sys.path.insert(0, os.environ.get("BCB_PYTHON") or str(ROOT / "python"))

from battle_city_bench.llm.prompt import (RESPONSE_SCHEMA, TALK_SCHEMA, TALK_SHOWN, TALK_TURN_END, add_talk,  # noqa: E402
                                          build_rules, build_rules_talk, talk_block)

OUT = Path(os.environ.get("LUNA_PROBE_OUT") or HERE / "outputs")  # tests point these at a scratch folder
GAMES = Path(os.environ.get("LUNA_PROBE_GAMES") or OUT / "luna_k_runs.tar.xz")
MOMENTS = OUT / "probe_moments.jsonl"
PROMPTS = OUT / "probe_prompts.jsonl.xz"
SEED = "2026-11-17-luna"
PER_MAP = 11
TICKS = 30
MODEL = "global.openai.gpt-6-luna"
BASE_URL = "https://bedrock-runtime.us-east-1.amazonaws.com/openai/v1"
KEY_ENV = "AWS_BEARER_TOKEN_BEDROCK"
PARAMS = {"reasoning_effort": "medium", "max_completion_tokens": 4096}
VERSIONS = ("A", "D", "F", "G", "H")
BATCHES = {"sample": (0, 4), "b1": (4, 195), "b2": (195, 385)}
STAGE = re.compile(r"_stage(\d+)_seed(\d+)\.jsonl$")
EMPTY = "TEAM TALK: nothing said yet."
HEAD = "TEAM TALK (oldest first):"
LINE = re.compile(r'^  turn \d+, (you|teammate): ".*"$')


def load_games():
    games = {}
    with tarfile.open(GAMES) as tar:
        for m in tar.getmembers():
            hit = STAGE.search(m.name)
            if not (m.isfile() and hit and int(hit.group(2)) == 6):
                continue
            recs = [json.loads(x) for x in tar.extractfile(m).read().decode().splitlines() if x.strip()]
            if not recs[0].get("talk"):
                continue
            stage = int(hit.group(1))
            assert stage not in games, stage
            games[stage] = recs
    return games


def part(rec, slot):
    return rec if slot == 0 else rec["p2"]


def on_field(prompt):
    m = re.search(r"^YOU \(P[12]\): (.*)$", prompt or "", re.M)
    return bool(m) and not m.group(1).startswith("DESTROYED")


def said_of(turns):
    return [(rec["turn"], slot, part(rec, slot)["message"]) for rec in turns for slot in (0, 1) if part(rec, slot).get("message")]


def split_prompt(prompt):
    head_block, sep, tail = prompt.rpartition(TALK_TURN_END)
    assert sep, "no closing line"
    i = head_block.rfind("\nTEAM TALK")
    assert i >= 0, "no TEAM TALK"
    return head_block[:i] + sep + tail, head_block[i + 1:]


def keep_lines(block, who):
    if block == EMPTY:
        return EMPTY
    lines = block.split("\n")
    assert lines[0] == HEAD and all(LINE.match(x) for x in lines[1:]), block[:200]
    kept = [x for x in lines[1:] if LINE.match(x).group(1) == who]
    return "\n".join([HEAD] + kept) if kept else EMPTY


def build():
    talk = load_games()
    assert sorted(talk) == list(range(1, 36)), sorted(talk)
    systems = {f"talk-P{s + 1}": build_rules_talk(TICKS, s) for s in (0, 1)}
    systems.update({f"v12-P{s + 1}": build_rules(TICKS, two_players=True, slot=s) for s in (0, 1)})
    for m, recs in talk.items():
        c = recs[0]
        assert c["type"] == "config" and c.get("prompt_version") == "1.2-talk" and c["provider"] == "openai", m
        assert c["model"] == MODEL and (c.get("p2") or {}).get("model") == MODEL, m
        assert c["decision_ticks"] == TICKS and c["system"] == systems["talk-P1"] and c["p2_system"] == systems["talk-P2"], m
        assert (c["options"].get("params") or {}).get("reasoning_effort") == "medium", m
    rnd = random.Random(SEED)
    moments = []
    eligible_total = 0
    info = {}
    for m in sorted(talk):
        turns = [r for r in talk[m] if r["type"] == "turn"]
        assert [r["turn"] for r in turns] == list(range(1, len(turns) + 1)), m
        info[m] = (turns, said_of(turns))
        on = [(r["turn"], s) for r in turns[1:] for s in (0, 1) if on_field(part(r, s).get("prompt"))]
        eligible_total += len(on)
        for t, s in sorted(rnd.sample(on, min(PER_MAP, len(on)))):
            moments.append({"id": f"m{m:02d}-t{t:03d}-P{s + 1}", "map": m, "turn": t, "slot": s})
    order = list(range(len(moments)))
    random.Random(SEED + "-order").shuffle(order)
    for rank, k in enumerate(order):
        moments[k]["rank"] = rank
        moments[k]["batch"] = next(b for b, (lo, hi) in BATCHES.items() if lo <= rank < hi)
    rows, checks = [], collections.Counter()
    for mo in moments:
        m, t, s = mo["map"], mo["turn"], mo["slot"]
        turns, said = info[m]
        p = part(turns[t - 1], s)
        logged = p["prompt"]
        before = [x for x in said if x[0] < t]
        v12, block = split_prompt(logged)
        assert block == talk_block(before, s) and add_talk(v12, block) == logged, mo["id"]
        checks["A rebuilt byte for byte"] += 1
        g, h = keep_lines(block, "teammate"), keep_lines(block, "you")
        lines_a = block.split("\n")[1:] if block != EMPTY else []
        lines_g = g.split("\n")[1:] if g != EMPTY else []
        lines_h = h.split("\n")[1:] if h != EMPTY else []
        assert sorted(lines_g + lines_h) == sorted(lines_a) and len(lines_a) <= TALK_SHOWN, mo["id"]
        checks["G and H split A's lines by author"] += 1
        texts = {"A": logged, "D": v12, "F": add_talk(v12, EMPTY), "G": add_talk(v12, g), "H": add_talk(v12, h)}
        assert "TEAM TALK" not in v12 and "TEAM TALK" not in systems[f"v12-P{s + 1}"], mo["id"]
        checks["D has no TEAM TALK"] += 1
        for v in ("F", "G", "H"):
            assert split_prompt(texts[v])[0] == v12, (mo["id"], v)
        checks["F, G and H differ from A only in TEAM TALK"] += 1
        mo["lines"] = {"own": len(lines_h), "teammate": len(lines_g)}
        for v in VERSIONS:
            rows.append({"id": mo["id"], "version": v, "system": f"{'v12' if v == 'D' else 'talk'}-P{s + 1}",
                         "schema": "v12" if v == "D" else "talk", "user": texts[v]})
        dec = p.get("decision") or {}
        mo["logged"] = {"move": dec.get("move"), "fire": dec.get("fire"), "error": dec.get("error")}
        mo["text_sha256"] = {v: hashlib.sha256(texts[v].encode()).hexdigest()[:16] for v in VERSIONS}
    OUT.mkdir(parents=True, exist_ok=True)
    MOMENTS.write_text("".join(json.dumps(mo) + "\n" for mo in moments))
    with lzma.open(PROMPTS, "wt", encoding="utf-8", preset=9) as f:
        f.write(json.dumps({"systems": systems}) + "\n")
        for r in rows:
            f.write(json.dumps(r) + "\n")
    print(f"Eligible moments (on the field, turn 2 on): {eligible_total}. Chosen: {len(moments)} ({PER_MAP} a map), "
          f"batches {collections.Counter(mo['batch'] for mo in moments)}.")
    print("Checks passed at every moment:", dict(checks))
    print("Lines shown (own, teammate):", collections.Counter((mo["lines"]["own"], mo["lines"]["teammate"]) for mo in moments).most_common(6))


def read_prompts():
    with lzma.open(PROMPTS, "rt", encoding="utf-8") as f:
        systems = json.loads(f.readline())["systems"]
        rows = {(r["id"], r["version"]): r for r in map(json.loads, f)}
    return systems, rows


class FakeClient:
    """A stand-in for the Bedrock client: a valid answer whose move depends on the version (a planted effect)."""

    PLANT = {"A": 0.62, "D": 0.46, "F": 0.52, "G": 0.56, "H": 0.56}

    def __init__(self):
        self.chat = SimpleNamespace(completions=SimpleNamespace(create=self.create))

    def create(self, **kw):
        user = kw["messages"][1]["content"]
        talk = "TEAM TALK" in user
        version = ("D" if not talk else "F" if EMPTY in user else
                   "G" if '", you: "' not in user and ", you: " not in user else
                   "H" if ", teammate: " not in user else "A")
        h = int(hashlib.sha256(user.encode()).hexdigest()[:8], 16) / 16 ** 8
        answer = {"plan": "stand-in", "move": "stop" if h < self.PLANT[version] else "up", "fire": False, "cells": None,
                  "then_face": None}
        if talk:
            answer["message"] = "stand-in"
        usage = SimpleNamespace(prompt_tokens=7000, completion_tokens=300,
                                prompt_tokens_details=SimpleNamespace(cached_tokens=4000, cache_write_tokens=0))
        message = SimpleNamespace(content=json.dumps(answer), refusal=None, model_extra={})
        return SimpleNamespace(choices=[SimpleNamespace(message=message, finish_reason="stop")], usage=usage, model=MODEL)


def run(batch, answers, fake=False, workers=16, max_cost=4.0):
    from battle_city_bench.llm.openai_compat import OpenAIPlayer
    from battle_city_bench.llm.pricing import answer_cost
    from battle_city_bench.llm.run import message_of

    systems, rows = read_prompts()
    moments = [mo for mo in map(json.loads, open(MOMENTS)) if mo["batch"] == batch]
    answers = Path(answers)
    done = set()
    spent = 0.0
    if answers.exists():
        for line in answers.read_text().splitlines():
            r = json.loads(line)
            done.add((r["id"], r["version"]))
            spent += r.get("cost_usd") or 0.0
    jobs = [(mo, v) for mo in moments for v in VERSIONS if (mo["id"], v) not in done]
    if not fake and not os.environ.get(KEY_ENV):
        raise SystemExit(f"{KEY_ENV} is not set")
    lock = threading.Lock()
    stop = threading.Event()
    state = {"spent": spent, "n": 0}

    def player(schema):
        pl = OpenAIPlayer(MODEL, base_url=BASE_URL, api_key_env=KEY_ENV, json_mode="schema", params=PARAMS,
                          cache_rules=True, client=FakeClient() if fake else None)
        pl.schema = TALK_SCHEMA if schema == "talk" else RESPONSE_SCHEMA
        return pl

    def one(job):
        mo, v = job
        if stop.is_set():
            return
        row = rows[(mo["id"], v)]
        d = player(row["schema"]).decide(systems[row["system"]], row["user"])
        cost = answer_cost(d.model, d.usage, MODEL)
        out = {"id": mo["id"], "version": v, "map": mo["map"], "move": d.move, "fire": d.fire, "cells": d.cells,
               "then_face": d.then_face, "plan": d.plan, "message": message_of(d) if row["schema"] == "talk" else None,
               "error": d.error, "usage": d.usage, "latency_s": d.latency_s, "retries": d.retries, "model": d.model,
               "cost_usd": cost, "fake": fake}
        with lock:
            with answers.open("a") as f:
                f.write(json.dumps(out) + "\n")
            state["spent"] += cost or 0.0
            state["n"] += 1
            if state["spent"] >= max_cost:
                stop.set()

    with ThreadPoolExecutor(max_workers=workers) as pool:
        list(pool.map(one, jobs))
    print(f"batch {batch}: {state['n']} answers this run, {len(jobs) - state['n']} not asked; logged cost so far "
          f"${state['spent']:.3f}{' (STOPPED at the cap)' if stop.is_set() else ''}{' (stand-in)' if fake else ''}")


def boot(maps, fn, n=10_000, seed=1):
    rnd = random.Random(seed)
    xs = sorted(fn([maps[rnd.randrange(len(maps))] for _ in maps]) for _ in range(n))
    return xs[int(0.025 * n)], xs[int(0.975 * n) - 1]


def sign_flip_exact(values):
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


def report(paths, out=None):
    ans = {}
    for p in paths:
        for line in open(p):
            r = json.loads(line)
            ans.setdefault((r["id"], r["version"]), r)
    moments = {mo["id"]: mo for mo in map(json.loads, open(MOMENTS))}
    ok = lambda i, v: (i, v) in ans and not ans[(i, v)].get("error") and ans[(i, v)].get("move") is not None  # noqa: E731
    stay = lambda i, v: int(ans[(i, v)]["move"] == "stop")  # noqa: E731
    asked = [i for i in moments if all((i, v) in ans for v in VERSIONS)]
    full = [i for i in asked if all(ok(i, v) for v in VERSIONS)]
    models = collections.Counter(a.get("model") for a in ans.values())
    L = [f"Luna re-asked at its own talk moments: {len(asked)} moments with all five versions asked, {len(full)} with all "
         f"five usable; unusable answers {sum(1 for a in ans.values() if a.get('error'))} of {len(ans)}; models {dict(models)}; "
         f"logged cost ${sum(a.get('cost_usd') or 0 for a in ans.values()):.3f}"
         + (" (STAND-IN ANSWERS)" if any(a.get("fake") for a in ans.values()) else ""), ""]
    maps = sorted({moments[i]["map"] for i in full})
    by_map = {m: [i for i in full if moments[i]["map"] == m] for m in maps}
    L.append("Staying put at the same moments (95%: the maps resampled):")
    for v in VERSIONS:
        f = lambda ms, v=v: 100 * statistics.mean([stay(i, v) for m in ms for i in by_map[m]])  # noqa: E731
        lo, hi = boot(maps, f)
        L.append(f"  {v}: {f(maps):5.1f}%  ({lo:.1f} to {hi:.1f})")
    L += ["", "Contrasts, paired by moment (exact sign-flip p by map):"]
    for x, y, what in (("A", "D", "PL5 the channel (as played - no channel)"), ("A", "F", "PL5 the message text (as played - empty)"),
                       ("H", "G", "PL5 author (own lines - teammate's lines)"), ("F", "D", "the channel's rules alone"),
                       ("H", "F", "the tank's own lines alone"), ("G", "F", "the teammate's lines alone")):
        d = {m: sum(stay(i, x) - stay(i, y) for i in by_map[m]) for m in maps}
        f = lambda ms, d=d: 100 * sum(d[m] for m in ms) / sum(len(by_map[m]) for m in ms)  # noqa: E731
        lo, hi = boot(maps, f)
        L.append(f"  {x} - {y}  {f(maps):+6.1f} points ({lo:+.1f} to {hi:+.1f}); p = {sign_flip_exact(list(d.values())):.4f}   {what}")
    text = "\n".join(L) + "\n"
    if out:
        Path(out).write_text(text)
    print(text)


if __name__ == "__main__":
    cmd, args = sys.argv[1], sys.argv[2:]
    if cmd == "build":
        build()
    elif cmd == "run":
        flags = {a.split("=", 1)[0]: (a.split("=", 1)[1] if "=" in a else True) for a in args if a.startswith("--")}
        pos = [a for a in args if not a.startswith("--")]
        run(pos[0], pos[1], fake=bool(flags.get("--fake")), workers=int(flags.get("--workers", 16)),
            max_cost=float(flags.get("--max-cost", 4.0)))
    elif cmd == "report":
        outp = next((a.split("=", 1)[1] for a in args if a.startswith("--out=")), None)
        report([a for a in args if not a.startswith("--")], outp)
    else:
        raise SystemExit(__doc__)
