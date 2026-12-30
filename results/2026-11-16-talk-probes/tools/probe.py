"""Why do talking teammates stand still more? Re-ask Claude Haiku 5.5 at saved talk moments with one thing changed.
Plan, fixed before any call: research_notes/talk_probe_plan_2026-11-16.md.

    python3 -I tools/probe.py build                         # free: picks the moments, builds and checks every text
    python3 -I tools/probe.py run BATCH ANSWERS [--fake]    # BATCH: sample, b1, b2, b3; --fake calls no model
    python3 -I tools/probe.py report ANSWERS... [--out F]   # free

The four versions of a moment (everything else exactly as the tank saw it):
    A  unchanged: the logged rules and text;
    B  teammate silent: TEAM TALK without the teammate's messages (as if it had said "" every turn);
    C  teammate's words swapped: its messages replaced by the same tank's messages from the same turns of another map;
    D  no channel: v1.2's team rules and the text without TEAM TALK; the answer has no message field.
The harness's own functions build every text; version A must equal the logged text byte for byte.

`run` calls the harness's command-line player (the user's Claude subscription, every API-key variable removed). It
keeps, for each answer, the moment, version, move, fire, plan, message, usage, latency and retries only. Set
BCB_PYTHON to the folder holding the battle_city_bench package to run from a private copy.
"""
import datetime
import hashlib
import json
import lzma
import os
import random
import re
import sys
import tarfile
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
FOLDER = HERE.parent
ROOT = FOLDER.parents[1]
sys.path.insert(0, os.environ.get("BCB_PYTHON") or str(ROOT / "python"))

from battle_city_bench.llm.prompt import (RESPONSE_SCHEMA, TALK_SCHEMA, TALK_TURN_END, add_talk,  # noqa: E402
                                          build_rules, build_rules_talk, talk_block)

TALK = [ROOT / "results/2026-11-14-talk-test/outputs" / f for f in ("sample_runs.tar.xz", "b1_runs.tar.xz", "b2_runs.tar.xz")]
STAGE = re.compile(r"_stage(\d+)_seed6\.jsonl$")
SEED = "2026-11-16"
PER_MAP = 11
TICKS = 30
MODEL, EFFORT = "claude-haiku-5-5", "medium"
VERSIONS = ("A", "B", "C", "D")
BATCHES = {"sample": (0, 12), "b1": (12, 137), "b2": (137, 261), "b3": (261, 385)}
MOMENTS = FOLDER / "outputs" / "moments.jsonl"
PROMPTS = FOLDER / "outputs" / "prompts.jsonl.xz"
WORKERS = 4

# Copied from the listening check (results/2026-11-15-listening-check/tools/listening.py), unchanged.
SENDER = re.compile(r"^\s*P[12]\s*:\s*")
MODAL = r"(?:(?:should|must|can|could|need to|'ll|will|please|just|now|then|also|to)\s+)*"
YOU_HOLD = re.compile(r"\b(?:you|{me})\b[,:]?\s*" + MODAL + r"(?:hold|stay|guard|defend|protect|cover|wait|camp|sit)\b", re.I)
YOU_MOVE = re.compile(r"\b(?:you|{me})\b[,:]?\s*" + MODAL +
                      r"(?:push|advance|hunt|go|move|attack|chase|take|sweep|head|drive|come|clear|get)\b", re.I)
REFER = re.compile(r"\b(asked|said|told|tells|wants me|suggest\w*|agreed|as planned|request\w*|message|per P[12]|P[12] (?:says|said|asks|asked|wants))\b", re.I)


def cue(message, reader):
    if not message:
        return None
    text = SENDER.sub("", message)
    me = f"P{reader + 1}"
    hold = re.compile(YOU_HOLD.pattern.replace("{me}", me), re.I).search(text) is not None
    move = re.compile(YOU_MOVE.pattern.replace("{me}", me), re.I).search(text) is not None
    return "hold" if hold and not move else "move" if move and not hold else "neutral" if not hold and not move else "both"


def load_games(arm):
    games = {}
    for archive in TALK:
        with tarfile.open(archive) as tar:
            for m in tar.getmembers():
                hit = STAGE.search(m.name)
                if m.isfile() and hit and f"-{arm}_" in m.name:
                    stage = int(hit.group(1))
                    assert stage not in games, (arm, stage)
                    games[stage] = [json.loads(x) for x in tar.extractfile(m).read().decode().splitlines() if x.strip()]
    return games


def part(rec, slot):
    return rec if slot == 0 else rec["p2"]


def on_field(prompt):
    m = re.search(r"^YOU \(P[12]\): (.*)$", prompt or "", re.M)
    return bool(m) and not m.group(1).startswith("DESTROYED")


def said_of(turns):
    """(turn sent, sender's slot, message) for every message sent, in the game's order: by turn, P1 before P2."""
    return [(rec["turn"], slot, part(rec, slot)["message"]) for rec in turns for slot in (0, 1) if part(rec, slot).get("message")]


def split_prompt(prompt):
    """The logged talk text -> (the same text without TEAM TALK, the TEAM TALK block)."""
    head_block, sep, tail = prompt.rpartition(TALK_TURN_END)
    assert sep, "no closing line"
    i = head_block.rfind("\nTEAM TALK")
    assert i >= 0, "no TEAM TALK"
    return head_block[:i] + sep + tail, head_block[i + 1:]


def build():
    talk, notalk = load_games("talk"), load_games("notalk")
    assert sorted(talk) == sorted(notalk) == list(range(1, 36)), (sorted(talk), sorted(notalk))
    systems = {f"talk-P{s + 1}": build_rules_talk(TICKS, s) for s in (0, 1)}
    systems.update({f"v12-P{s + 1}": build_rules(TICKS, two_players=True, slot=s) for s in (0, 1)})
    for arm, games, key, version in (("talk", talk, "talk", "1.2-talk"), ("notalk", notalk, "v12", "1.2")):
        for m, recs in games.items():
            c = recs[0]
            # v1.2 is the default, so a v1.2 game's header names no prompt version
            assert c["type"] == "config" and c.get("prompt_version", "1.2") == version and c["provider"] == "claude-cli", (arm, m)
            assert bool(c.get("talk")) == (arm == "talk"), (arm, m)
            assert c["model"] == MODEL and (c.get("p2") or {}).get("model") == MODEL, (arm, m)
            assert c["options"] == {"effort": EFFORT} == c.get("p2_options") and c["decision_ticks"] == TICKS, (arm, m)
            assert c["system"] == systems[f"{key}-P1"] and c["p2_system"] == systems[f"{key}-P2"], (arm, m, "rules differ")
    info, eligible_total, no_donor = {}, 0, 0
    for m in sorted(talk):
        turns = [r for r in talk[m] if r["type"] == "turn"]
        assert [r["turn"] for r in turns] == list(range(1, len(turns) + 1)), m
        info[m] = (turns, said_of(turns))

    def donors_for(m, t, s):
        """Other maps whose game lasted to turn t-1 and whose same teammate spoke in the 3 turns before t."""
        return [d for d in sorted(talk) if d != m and len(info[d][0]) >= t - 1
                and any(t - 3 <= tt <= t - 1 and sl == 1 - s for tt, sl, _ in info[d][1])]

    rnd = random.Random(SEED)
    moments = []
    for m in sorted(talk):
        turns = info[m][0]
        on = [(r["turn"], s) for r in turns[1:] for s in (0, 1) if on_field(part(r, s).get("prompt"))]
        # Amended before any call (16 Nov, 2:50 AM ET): a moment that no other map can supply swapped words for (the
        # latest turns of the longest games) is left out of the draw; the count is printed.
        eligible = [(t, s) for t, s in on if donors_for(m, t, s)]
        eligible_total += len(on)
        no_donor += len(on) - len(eligible)
        for t, s in sorted(rnd.sample(eligible, PER_MAP)):
            moments.append({"id": f"m{m:02d}-t{t:03d}-P{s + 1}", "map": m, "turn": t, "slot": s})
    drnd = random.Random(SEED + "-donor")
    for mo in moments:
        donors = donors_for(mo["map"], mo["turn"], mo["slot"])
        mo["donor"] = drnd.choice(donors)
        mo["donors_possible"] = len(donors)
    print(f"Eligible moments (on the field, turn 2 on): {eligible_total}; left out for want of a donor: {no_donor}.")
    order = list(range(len(moments)))
    random.Random(SEED + "-order").shuffle(order)
    for rank, k in enumerate(order):
        moments[k]["rank"] = rank
        moments[k]["batch"] = next(b for b, (lo, hi) in BATCHES.items() if lo <= rank < hi)
    rows, checks = [], {"A equals the log": 0, "TEAM TALK rebuilt equals the log": 0, "B has no teammate line": 0,
                        "C differs from A only in TEAM TALK": 0, "D has no TEAM TALK": 0}
    for mo in moments:
        m, t, s = mo["map"], mo["turn"], mo["slot"]
        turns, said = info[m]
        p = part(turns[t - 1], s)
        logged = p["prompt"]
        before = [x for x in said if x[0] < t]
        v12, block = split_prompt(logged)
        assert block == talk_block(before, s), mo["id"]
        checks["TEAM TALK rebuilt equals the log"] += 1
        assert add_talk(v12, block) == logged, mo["id"]
        checks["A equals the log"] += 1
        own = [x for x in before if x[1] == s]
        swapped = sorted(own + [x for x in info[mo["donor"]][1] if x[1] == 1 - s and x[0] < t], key=lambda x: (x[0], x[1]))
        texts = {"A": logged, "B": add_talk(v12, talk_block(own, s)), "C": add_talk(v12, talk_block(swapped, s)), "D": v12}
        assert "teammate:" in block and "teammate:" not in texts["B"].rpartition("\nTEAM TALK")[2], mo["id"]
        checks["B has no teammate line"] += 1
        assert split_prompt(texts["C"])[0] == v12 and texts["C"] != logged, mo["id"]
        checks["C differs from A only in TEAM TALK"] += 1
        assert "TEAM TALK" not in v12 and "TEAM TALK" not in systems[f"v12-P{s + 1}"], mo["id"]
        checks["D has no TEAM TALK"] += 1
        for v in VERSIONS:
            rows.append({"id": mo["id"], "version": v, "system": f"{'v12' if v == 'D' else 'talk'}-P{s + 1}",
                         "schema": "v12" if v == "D" else "talk", "user": texts[v]})
        dec = p.get("decision") or {}
        mo["logged"] = {"move": dec.get("move"), "fire": dec.get("fire"), "error": dec.get("error")}
        prev_plan = (part(turns[t - 2], s).get("decision") or {}).get("plan") or ""
        mo["prev_plan_refers"] = bool(REFER.search(prev_plan))
        mate_a = [x for x in before if x[1] == 1 - s]
        mate_c = [x for x in swapped if x[1] == 1 - s]
        mo["cue_A"] = cue(mate_a[-1][2] if mate_a else "", s)
        mo["cue_C"] = cue(mate_c[-1][2] if mate_c else "", s)
        mo["text_sha256"] = {v: hashlib.sha256(texts[v].encode()).hexdigest()[:16] for v in VERSIONS}
    MOMENTS.parent.mkdir(parents=True, exist_ok=True)
    MOMENTS.write_text("".join(json.dumps(mo) + "\n" for mo in moments))
    with lzma.open(PROMPTS, "wt", encoding="utf-8", preset=9) as f:
        f.write(json.dumps({"systems": systems}) + "\n")
        for r in rows:
            f.write(json.dumps(r) + "\n")
    per_batch = {b: sum(mo["batch"] == b for mo in moments) for b in BATCHES}
    print(f"Eligible moments: {eligible_total}. Chosen: {len(moments)} ({PER_MAP} a map), batches {per_batch}.")
    print("Checks passed at every moment:", checks)
    print(f"Rules: the talk games' and the no-talk games' logged rules equal the harness's, for both tanks, in all 35 games.")
    print(f"Moments whose previous plan refers to a message: {sum(mo['prev_plan_refers'] for mo in moments)}; "
          f"donors possible, fewest {min(mo['donors_possible'] for mo in moments)}.")
    print(f"Latest teammate message cue, A: {count(mo['cue_A'] for mo in moments)}; C: {count(mo['cue_C'] for mo in moments)}")
    lens = {v: sorted(len(r["user"]) for r in rows if r["version"] == v) for v in VERSIONS}
    print("Text length, median characters:", {v: lens[v][len(lens[v]) // 2] for v in VERSIONS})


def count(xs):
    out = {}
    for x in xs:
        out[x] = out.get(x, 0) + 1
    return dict(sorted(out.items(), key=lambda kv: str(kv[0])))


def read_prompts(path=PROMPTS):
    with lzma.open(path, "rt", encoding="utf-8") as f:
        systems = json.loads(f.readline())["systems"]
        prompts = {}
        for line in f:
            r = json.loads(line)
            prompts[(r["id"], r["version"])] = r
    return systems, prompts


def read_moments(path=MOMENTS):
    return [json.loads(x) for x in Path(path).read_text().splitlines() if x.strip()]


class FakeRun:
    """The dry run's stand-in for the `claude` program: checks the command and environment, then answers in the command
    line's JSON shape. Planted effects: staying put 50% without TEAM TALK, +15 with it, +5 more with a teammate line."""

    def __call__(self, cmd, input, capture_output, text, timeout, cwd, env):  # noqa: A002
        import subprocess
        from battle_city_bench.llm.claude_cli import KEY_VARIABLES
        assert cmd[1:6] == ["-p", "--safe-mode", "--model", MODEL, "--effort"] and cmd[6] == EFFORT, cmd[:8]
        assert "--no-session-persistence" in cmd and cmd[cmd.index("--tools") + 1] == "", cmd
        schema = json.loads(cmd[cmd.index("--json-schema") + 1])
        assert not any(k in env for k in KEY_VARIABLES), "an API-key variable reached the call"
        assert Path(cwd).is_dir() and not any(Path(cwd).iterdir()), "the working folder is not empty"
        system = Path(cmd[cmd.index("--system-prompt-file") + 1]).read_text()
        talk_rules = "You can talk to each other" in system
        assert talk_rules == ("message" in schema["properties"]) == ("TEAM TALK" in input), "rules, format and text disagree"
        h = int(hashlib.sha256(input.encode()).hexdigest(), 16) % 1000 / 1000
        stay = h < 0.50 + (0.15 if "TEAM TALK" in input else 0) + (0.05 if "teammate:" in input.rpartition("\nTEAM TALK")[2] else 0)
        answer = {"plan": "Fake answer.", "move": "stop" if stay else "up", "fire": h < 0.3, "cells": None, "then_face": None}
        if talk_rules:
            answer["message"] = "fake message"
        out = {"type": "result", "subtype": "success", "is_error": False, "result": "", "structured_output": answer,
               "stop_reason": "tool_use", "usage": {"input_tokens": 10, "output_tokens": 50, "cache_read_input_tokens": 6000,
                                                     "cache_creation_input_tokens": 2000},
               "modelUsage": {MODEL: {}}}
        return subprocess.CompletedProcess(cmd, 0, stdout=json.dumps(out), stderr="")


def run(batch, answers, fake=False):
    from battle_city_bench.llm.claude_cli import ClaudeCLIPlayer
    systems, prompts = read_prompts()
    ids = [mo["id"] for mo in read_moments() if mo["batch"] == batch]
    jobs = [(i, v) for i in ids for v in VERSIONS]
    random.Random(f"{SEED}-calls-{batch}").shuffle(jobs)
    answers = Path(answers)
    done = set()
    if answers.exists():
        for line in answers.read_text().splitlines():
            if line.strip():
                r = json.loads(line)
                done.add((r["id"], r["version"]))
    jobs = [j for j in jobs if j not in done]
    print(f"{batch}: {len(ids)} moments, {len(jobs)} calls to make ({len(done)} already answered), {WORKERS} at once"
          f"{' (dry run: no model is called)' if fake else ''}.", flush=True)
    lock, local, made = threading.Lock(), threading.local(), []

    def player(schema):
        if not hasattr(local, "players"):
            local.players = {}
        if schema not in local.players:
            pl = ClaudeCLIPlayer(model=MODEL, effort=EFFORT, runner=FakeRun() if fake else None)
            pl.schema = TALK_SCHEMA if schema == "talk" else RESPONSE_SCHEMA
            local.players[schema] = pl
            with lock:
                made.append(pl)
        return local.players[schema]

    def one(job):
        i, v = job
        pr = prompts[job]
        d = player(pr["schema"]).decide(systems[pr["system"]], pr["user"])
        message = None
        if pr["schema"] == "talk" and not d.error:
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
        with ThreadPoolExecutor(WORKERS) as ex:
            list(ex.map(one, jobs))
    finally:
        import shutil
        for pl in made:
            shutil.rmtree(pl._dir, ignore_errors=True)
    print(f"{batch}: finished at {datetime.datetime.now(datetime.timezone.utc):%H:%M:%S} UTC.", flush=True)


def boot(maps, fn, n=10_000):
    rnd = random.Random(1)
    xs = sorted(fn([maps[rnd.randrange(len(maps))] for _ in maps]) for _ in range(n))
    return xs[int(0.025 * n)], xs[int(0.975 * n) - 1]


def report(paths, out=None):
    moments = {mo["id"]: mo for mo in read_moments()}
    ans, dup = {}, 0
    for p in paths:
        for line in Path(p).read_text().splitlines():
            if line.strip():
                r = json.loads(line)
                key = (r["id"], r["version"])
                if key in ans:
                    dup += 1
                    continue
                ans[key] = r
    fake = any(r.get("fake") for r in ans.values())
    usable = lambda i, v: (i, v) in ans and not ans[(i, v)]["error"] and ans[(i, v)]["move"] is not None  # noqa: E731
    ids = [i for i in moments if all(usable(i, v) for v in VERSIONS)]
    stay = {(i, v): ans[(i, v)]["move"] == "stop" for i in ids for v in VERSIONS}
    fire = {(i, v): bool(ans[(i, v)]["fire"]) for i in ids for v in VERSIONS}
    by_map = {}
    for i in ids:
        by_map.setdefault(moments[i]["map"], []).append(i)
    maps = sorted(by_map)

    def mean(ms, f):
        xs = [f(i) for m in ms for i in by_map[m]]
        xs = [x for x in xs if x is not None]
        return 100 * sum(xs) / len(xs) if xs else float("nan")

    L = [f"Talk probes{' (DRY RUN: fake answers, no model)' if fake else ''}. Claude Haiku 5.5 re-asked at saved talk moments.",
         f"Answers read: {len(ans)} ({dup} duplicates ignored). Moments with all four versions usable: {len(ids)} of "
         f"{len(moments)}, on {len(maps)} maps.",
         "Unusable answers by version: " + ", ".join(f"{v} {sum(1 for (i, w), r in ans.items() if w == v and (r['error'] or r['move'] is None))}" for v in VERSIONS),
         "Models named in answers: " + str(count(r.get("model") for r in ans.values())),
         "Retries: " + str(sum(r.get("retries") or 0 for r in ans.values())), ""]
    L.append("Staying put, share of moments (95% interval, maps resampled):")
    for v, name in (("A", "unchanged"), ("B", "teammate silent"), ("C", "teammate's words swapped"), ("D", "no channel")):
        f = lambda i, v=v: stay[(i, v)]  # noqa: E731
        lo, hi = boot(maps, lambda ms, f=f: mean(ms, f))
        L.append(f"  {v} {name:26}: {mean(maps, f):5.1f}% ({lo:.1f} to {hi:.1f})")
    logged = lambda i: moments[i]["logged"]["move"] == "stop" if moments[i]["logged"]["move"] is not None else None  # noqa: E731
    lo, hi = boot(maps, lambda ms: mean(ms, logged))
    L.append(f"  the game's own answer        : {mean(maps, logged):5.1f}% ({lo:.1f} to {hi:.1f})")
    L.append("")
    L.append("Contrasts, points of staying put, paired at the same moments (95% interval, maps resampled):")
    results = {}
    for x, y, label in (("A", "D", "the whole channel"), ("A", "B", "what the teammate says (against silence)"),
                        ("B", "D", "the channel without the teammate's words"), ("A", "C", "words that fit the board (against swapped)")):
        f = lambda i, x=x, y=y: stay[(i, x)] - stay[(i, y)]  # noqa: E731
        pt = mean(maps, f)
        lo, hi = boot(maps, lambda ms, f=f: mean(ms, f))
        disc = sum(stay[(i, x)] != stay[(i, y)] for i in ids)
        results[(x, y)] = (pt, lo, hi)
        L.append(f"  {x} - {y}, {label:44}: {pt:+5.1f} ({lo:+.1f} to {hi:+.1f}){'  CLEAR' if lo > 0 or hi < 0 else ''}; "
                 f"discordant moments {disc} of {len(ids)}")
    pt_ad = results[("A", "D")][0]
    if pt_ad:
        def share(ms):
            ad = mean(ms, lambda i: stay[(i, "A")] - stay[(i, "D")])
            bd = mean(ms, lambda i: stay[(i, "B")] - stay[(i, "D")])
            return bd / ad if ad else float("nan")
        lo, hi = boot(maps, share)
        L.append(f"  share of A - D left without the teammate's words, (B - D) / (A - D): {share(maps):.2f} ({lo:.2f} to {hi:.2f})"
                 f"{'' if results[('A', 'D')][1] > 0 else '  (A - D not clear: read with care)'}")
    L.append("")
    agree = lambda i: (stay[(i, "A")] == logged(i)) if logged(i) is not None else None  # noqa: E731
    lo, hi = boot(maps, lambda ms: mean(ms, agree))
    f = lambda i: (stay[(i, "A")] - logged(i)) if logged(i) is not None else None  # noqa: E731
    lo2, hi2 = boot(maps, lambda ms: mean(ms, f))
    L.append(f"Noise: A and the game's own answer agree on staying put at {mean(maps, agree):.1f}% of moments ({lo:.1f} to {hi:.1f}); "
             f"A minus the game's answer {mean(maps, f):+.1f} points ({lo2:+.1f} to {hi2:+.1f}).")
    L.append("")
    L.append("Firing, contrasts in points (95% interval):")
    for x, y in (("A", "D"), ("A", "B"), ("B", "D"), ("A", "C")):
        f = lambda i, x=x, y=y: fire[(i, x)] - fire[(i, y)]  # noqa: E731
        lo, hi = boot(maps, lambda ms, f=f: mean(ms, f))
        L.append(f"  {x} - {y}: {mean(maps, f):+5.1f} ({lo:+.1f} to {hi:+.1f})")
    L.append("")
    keep = [m for m in maps]
    sens = {m: [i for i in by_map[m] if not moments[i]["prev_plan_refers"]] for m in maps}
    n_sens = sum(len(v) for v in sens.values())
    L.append(f"Sensitivity, without moments whose previous plan refers to a message ({len(ids) - n_sens} left out):")
    for x, y in (("A", "D"), ("A", "B"), ("B", "D"), ("A", "C")):
        xs = [stay[(i, x)] - stay[(i, y)] for m in keep for i in sens[m]]
        L.append(f"  {x} - {y}: {100 * sum(xs) / max(1, len(xs)):+5.1f}")
    L.append("")
    L.append("Exploratory: in C, staying put by the swapped latest teammate message's request (C minus A at the same moments):")
    for c in ("hold", "move", "neutral"):
        sub = [i for i in ids if moments[i]["cue_C"] == c]
        if sub:
            L.append(f"  swapped {c:7}: {len(sub):3} moments, C {100 * sum(stay[(i, 'C')] for i in sub) / len(sub):5.1f}%, "
                     f"A {100 * sum(stay[(i, 'A')] for i in sub) / len(sub):5.1f}%")
    # Exploratory, added after the results (16 Nov, 3:00 AM ET): do answers repeat a position ("row R col C") that only the
    # teammate's words contained? A position counts as only theirs when the other version's whole text lacks it.
    try:
        _, prompts = read_prompts()
        pos_re = re.compile(r"row\s*(\d+(?:\.\d+)?)\s*,?\s*col(?:umn)?\s*(\d+(?:\.\d+)?)", re.I)
        pos = lambda s: set(pos_re.findall(s))  # noqa: E731
        mates = lambda t: " ".join(x for x in t[t.rfind("\nTEAM TALK"):].splitlines() if ", teammate:" in x)  # noqa: E731
        said = lambda i, v: (ans[(i, v)]["plan"] or "") + " " + (ans[(i, v)]["message"] or "")  # noqa: E731
        L.append("")
        L.append("Exploratory (added after the results): answers that repeat a position only the teammate's words contained:")
        for own, other in (("C", "A"), ("A", "C")):
            n = hit = base = 0
            for i in ids:
                only = pos(mates(prompts[(i, own)]["user"])) - pos(prompts[(i, other)]["user"])
                if only:
                    n += 1
                    hit += bool(pos(said(i, own)) & only)
                    base += bool(pos(said(i, other)) & only)
            L.append(f"  words in {own}: {hit} of {n} moments in {own}'s answer, against {base} in {other}'s (which never saw them)")
    except FileNotFoundError:
        pass
    use = [r.get("usage") or {} for r in ans.values()]
    L.append("")
    L.append(f"Tokens: input {sum(u.get('input_tokens', 0) for u in use)}, cache read {sum(u.get('cache_read_input_tokens', 0) for u in use)}, "
             f"cache write {sum(u.get('cache_creation_input_tokens', 0) for u in use)}, output {sum(u.get('output_tokens', 0) for u in use)}; "
             f"median latency {sorted(r.get('latency_s') or 0 for r in ans.values())[len(ans) // 2]:.1f} s.")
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
