"""Does the channel's effect come from any message text, or from what the messages say? Three new versions of the first
re-ask's 385 saved talk moments (the senior reviewer's M2, research_notes/blind_review_2026-11-17-paper3/review_senior.md).
Plan, fixed before any call: research_notes/content_probe_plan_2026-11-17.md.

    python3 -I tools/probe4.py build                         # free: builds and checks every text, prints examples
    python3 -I tools/probe4.py run BATCH ANSWERS [--fake]    # BATCH: sample, b1, b2, b3; --fake calls no model
    python3 -I tools/probe4.py report ANSWERS... [--out F]   # free

    N  neutral text: version A's TEAM TALK with every message (both authors) replaced by content-free sentences of
       about the same length ("Message received.", "Thanks for the update." ...): the same lines, turns and authors,
       no game content;
    S  holding language removed: version A's TEAM TALK with every sentence that holds a holding word (hold, guard,
       stay, wait, defend, protect, cover, camp, sit, anchor, park, stand still, stand by) replaced by content-free
       sentences of about the same length; every other sentence as written;
    L  Luna's words: version C with the swapped teammate lines taken from GPT-6 Luna's talk game on the same donor map
       and the same turns (Luna's own talk games, variation 6), instead of Haiku's: the tank's own lines as in A.
Everything outside TEAM TALK is version A's text byte for byte. The first re-ask's tool (results/2026-11-16-talk-probes/
tools/probe.py) is imported unchanged for moments, texts, game readers and the command-line player's settings; the
earlier answers for A, C, D and F are the comparisons. `run` calls the harness's command-line player (the user's Claude
subscription, every API-key variable removed). Set BCB_PYTHON to run from a private copy of the package.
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
import tarfile
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
FOLDER = HERE.parent
ROOT = FOLDER.parents[1]
FIRST = ROOT / "results" / "2026-11-16-talk-probes"
SECOND = ROOT / "results" / "2026-11-16-listening-probes"
THIRD = ROOT / "results" / "2026-11-17-authorship-probes"
LUNA_TALK = ROOT / "results" / "2026-11-17-luna-teams-talk" / "outputs" / "luna_k_runs.tar.xz"
sys.path.insert(0, os.environ.get("BCB_PYTHON") or str(ROOT / "python"))
sys.path.insert(0, str(FIRST / "tools"))

import probe as p1  # noqa: E402
from battle_city_bench.llm.prompt import TALK_SCHEMA, TALK_SHOWN, add_talk, talk_block  # noqa: E402

VERSIONS = ("N", "S", "L")
MOMENTS4 = FOLDER / "outputs" / "moments4.jsonl"
PROMPTS4 = FOLDER / "outputs" / "prompts4.jsonl.xz"
SEED = "2026-11-17-content"
LINE = re.compile(r'^  turn \d+, (you|teammate): "(.*)"$')
HEAD = "TEAM TALK (oldest first):"

# Content-free sentences: no position, enemy, direction, plan, holding or moving word.
NEUTRAL = ("Message received.", "Noted on my side.", "Thanks for the update.", "Understood.", "Copy that.",
           "Got it, thanks.", "No news from me this turn.", "Reading you fine.", "All noted here.", "Okay, understood.",
           "Thanks, noted.", "Nothing more to add.")
HOLD_WORDS = re.compile(
    r"\b(?:hold|holds|holding|held|guard|guards|guarding|guarded|stay|stays|staying|stayed|wait|waits|waiting|waited|"
    r"camp|camps|camping|defend|defends|defending|defended|protect|protects|protecting|protected|cover|covers|covering|"
    r"covered|sit|sits|sitting|anchor|anchors|anchored|anchoring|park|parks|parked|parking|stand still|standing still|"
    r"stand by|standing by)\b", re.I)
SENTENCE = re.compile(r"(?<=[.;!?])\s+")


def filler(target, rnd):
    """Content-free sentences whose total length is within about 10 characters of `target`."""
    out, n = [], 0
    while n < target - 10:
        fits = [x for x in NEUTRAL if (not out or x != out[-1]) and n + len(x) + bool(out) <= target + 10]
        if not fits:
            break
        x = rnd.choice(fits)
        n += len(x) + bool(out)
        out.append(x)
    return " ".join(out) if out else rnd.choice([x for x in NEUTRAL if len(x) <= 15])


def scrub(text, rnd):
    """Each sentence with a holding word replaced by content-free sentences of about its length; the rest as written."""
    parts = SENTENCE.split(text)
    return " ".join(filler(len(x), rnd) if HOLD_WORDS.search(x) else x for x in parts), sum(bool(HOLD_WORDS.search(x)) for x in parts)


def luna_games():
    games = {}
    with tarfile.open(LUNA_TALK) as tar:
        for m in tar.getmembers():
            hit = re.search(r"_stage(\d+)_seed6\.jsonl$", m.name)
            if m.isfile() and hit:
                stage = int(hit.group(1))
                assert stage not in games, stage
                recs = [json.loads(x) for x in tar.extractfile(m).read().decode().splitlines() if x.strip()]
                c = recs[0]
                assert c["type"] == "config" and c.get("prompt_version") == "1.2-talk" and "luna" in c["model"], m.name
                turns = [r for r in recs if r["type"] == "turn"]
                assert [r["turn"] for r in turns] == list(range(1, len(turns) + 1)), m.name
                games[stage] = (turns, p1.said_of(turns))
    assert sorted(games) == list(range(1, 36)), sorted(games)
    return games


def build():
    talk = p1.load_games("talk")
    luna = luna_games()
    systems, prompts = p1.read_prompts()
    moments = p1.read_moments()
    info = {m: [r for r in recs if r["type"] == "turn"] for m, recs in talk.items()}
    rows, out = [], []
    checks = collections.Counter()
    sentences_scrubbed = messages_scrubbed = messages_total = 0
    luna_source = collections.Counter()

    def luna_ok(d, t, s):
        turns, said = luna[d]
        return len(turns) >= t - 1 and any(t - 3 <= tt <= t - 1 and sl == 1 - s for tt, sl, _ in said)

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
        rnd = random.Random(f"{SEED}-{mo['id']}")
        neutral = [(tt, sl, filler(len(x), rnd)) for tt, sl, x in window]
        scrubbed = []
        for tt, sl, x in window:
            y, k = scrub(x, rnd)
            scrubbed.append((tt, sl, y))
            sentences_scrubbed += k
            messages_scrubbed += k > 0
            messages_total += 1
        # L: the first re-ask's donor map for C, with Luna's game on it; if Luna's game there did not last to turn t-1
        # or Luna's teammate did not speak in the 3 turns before t, another Luna map that did (seeded).
        donor = mo["donor"]
        if luna_ok(donor, t, s):
            luna_map, how = donor, "C's donor map"
        else:
            options = [d for d in sorted(luna) if luna_ok(d, t, s)]
            if not options:
                luna_map, how = None, "none"
            else:
                luna_map, how = random.Random(f"{SEED}-luna-{mo['id']}").choice(options), "another map"
        luna_source[how] += 1
        own = [x for x in before if x[1] == s]
        texts = {"N": add_talk(v12, talk_block(neutral, s)), "S": add_talk(v12, talk_block(scrubbed, s))}
        if luna_map is not None:
            swapped = sorted(own + [x for x in luna[luna_map][1] if x[1] == 1 - s and x[0] < t], key=lambda x: (x[0], x[1]))
            texts["L"] = add_talk(v12, talk_block(swapped, s))
        for v, x in texts.items():
            head, blk = p1.split_prompt(x)
            assert head == v12, (mo["id"], v)
            checks[f"{v}: everything outside TEAM TALK is A's"] += 1
        # N and S keep A's lines, turns and authors; only the words change.
        for v, win in (("N", neutral), ("S", scrubbed)):
            blk = p1.split_prompt(texts[v])[1]
            got = [LINE.match(x).group(1) for x in blk.split("\n")[1:]]
            want = [LINE.match(x).group(1) for x in block.split("\n")[1:]]
            assert got == want, (mo["id"], v)
            assert not any(HOLD_WORDS.search(x[2]) for x in win if v == "S"), (mo["id"], v)
            checks[f"{v}: A's lines, turns and authors kept"] += 1
        assert not HOLD_WORDS.search(p1.split_prompt(texts["N"])[1].replace(HEAD, "")), mo["id"]
        rec = {"id": mo["id"], "map": m, "turn": t, "slot": s, "batch": mo["batch"], "lines": len(window),
               "luna_map": luna_map, "luna_source": how,
               "chars": {"A": sum(len(x[2]) for x in window), "N": sum(len(x[2]) for x in neutral),
                         "S": sum(len(x[2]) for x in scrubbed)},
               "text_sha256": {v: hashlib.sha256(x.encode()).hexdigest()[:16] for v, x in texts.items()}}
        out.append(rec)
        for v, x in texts.items():
            rows.append({"id": mo["id"], "version": v, "system": f"talk-P{s + 1}", "schema": "talk", "user": x})
    MOMENTS4.parent.mkdir(parents=True, exist_ok=True)
    MOMENTS4.write_text("".join(json.dumps(r) + "\n" for r in out))
    with lzma.open(PROMPTS4, "wt", encoding="utf-8", preset=9) as f:
        f.write(json.dumps({"systems": systems}) + "\n")
        for r in rows:
            f.write(json.dumps(r) + "\n")
    print(f"Moments: {len(out)}. Checks: {dict(checks)}")
    print(f"Holding words: {messages_scrubbed} of {messages_total} messages in A's windows ({100 * messages_scrubbed / messages_total:.1f}%) "
          f"hold one, in {sentences_scrubbed} sentences.")
    print(f"Luna's words came from: {dict(luna_source)}.")
    tot = {v: sum(r["chars"][v] for r in out) for v in ("A", "N", "S")}
    print(f"Characters of message text in the windows, all moments: {tot} (N and S against A: "
          f"{100 * tot['N'] / tot['A']:.1f}%, {100 * tot['S'] / tot['A']:.1f}%).")
    print("Calls to make:", {v: sum(r["version"] == v for r in rows) for v in VERSIONS},
          "by batch:", dict(collections.Counter(r["batch"] for r in out for _ in VERSIONS)))


def holding_share():
    """Share of all messages, in the Haiku and Luna talk games of variation 6, with a holding word (descriptive)."""
    talk = p1.load_games("talk")
    haiku = [x[2] for recs in talk.values() for x in p1.said_of([r for r in recs if r["type"] == "turn"])]
    luna = [x[2] for _, said in luna_games().values() for x in said]
    for name, msgs in (("Haiku", haiku), ("Luna", luna)):
        k = sum(bool(HOLD_WORDS.search(x)) for x in msgs)
        print(f"{name}: {k} of {len(msgs)} messages hold a holding word ({100 * k / len(msgs):.1f}%).")


def examples(ids):
    systems, prompts = p1.read_prompts()
    rows = {}
    with lzma.open(PROMPTS4, "rt", encoding="utf-8") as f:
        next(f)
        for line in f:
            r = json.loads(line)
            rows[(r["id"], r["version"])] = r["user"]
    for i in ids:
        print(f"===== moment {i}")
        print("A (as played):\n" + p1.split_prompt(prompts[(i, "A")]["user"])[1])
        for v in VERSIONS:
            if (i, v) in rows:
                print(f"{v}:\n" + p1.split_prompt(rows[(i, v)])[1])


class FakeRun4(p1.FakeRun):
    """The dry run's stand-in: the first re-ask's checks of command, environment and empty folder, then planted effects:
    staying put 45%, plus 3 points for each message line and 4 more for each line with a holding word."""

    def __call__(self, cmd, input, capture_output, text, timeout, cwd, env):  # noqa: A002
        done = super().__call__(cmd, input, capture_output, text, timeout, cwd, env)
        out = json.loads(done.stdout)
        talk = input.rpartition("\nTEAM TALK")[2]
        lines = re.findall(r'^  turn \d+, (?:you|teammate): "(.*)"$', talk, re.M)
        p = 0.45 + 0.03 * len(lines) + 0.04 * sum(bool(HOLD_WORDS.search(x)) for x in lines)
        h = int(hashlib.sha256(("content" + input).encode()).hexdigest(), 16) % 1000 / 1000
        out["structured_output"]["move"] = "stop" if h < p else "up"
        done.stdout = json.dumps(out)
        return done


def run(batch, answers, fake=False):
    from battle_city_bench.llm.claude_cli import ClaudeCLIPlayer
    systems, prompts = p1.read_prompts(PROMPTS4)
    ids = [r["id"] for r in map(json.loads, open(MOMENTS4)) if r["batch"] == batch]
    jobs = [(i, v) for i in ids for v in VERSIONS if (i, v) in prompts]
    random.Random(f"content-{batch}").shuffle(jobs)
    answers = Path(answers)
    done = set()
    if answers.exists():
        for line in answers.read_text().splitlines():
            if line.strip():
                r = json.loads(line)
                done.add((r["id"], r["version"]))
    jobs = [j for j in jobs if j not in done]
    workers = int(os.environ.get("PROBE_WORKERS", p1.WORKERS))
    print(f"{batch}: {len(ids)} moments, {len(jobs)} calls to make ({len(done)} already answered), {workers} at once"
          f"{' (dry run: no model is called)' if fake else ''}.", flush=True)
    lock, local, made = threading.Lock(), threading.local(), []

    def player():
        if not hasattr(local, "pl"):
            local.pl = ClaudeCLIPlayer(model=p1.MODEL, effort=p1.EFFORT, runner=FakeRun4() if fake else None)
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
        with ThreadPoolExecutor(workers) as ex:
            list(ex.map(one, jobs))
    finally:
        import shutil
        for pl in made:
            shutil.rmtree(pl._dir, ignore_errors=True)
    print(f"{batch}: finished at {datetime.datetime.now(datetime.timezone.utc):%H:%M:%S} UTC.", flush=True)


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


def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i])
    out, worst = [0.0] * len(ps), 0.0
    for rank, i in enumerate(order):
        worst = max(worst, min(1.0, ps[i] * (len(ps) - rank)))
        out[i] = worst
    return out


def report(paths, out=None, earlier=True):
    moments = {r["id"]: r for r in map(json.loads, open(MOMENTS4))}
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
    for v, name in (("A", "as played"), ("N", "neutral text, same length (new)"), ("S", "holding language removed (new)"),
                    ("C", "another game's Haiku words"), ("L", "Luna's words, same donor (new)"), ("F", "no lines, talk rules"),
                    ("D", "no channel")):
        sel = [i for i in ids if ok(i, v)]
        if sel:
            pt, lo, hi, _, n = stats(sel, lambda i, v=v: stay(i, v))
            L.append(f"  {v} {name:36}: {pt:5.1f}% ({lo:.1f} to {hi:.1f}), n={n}")
    L.append("")
    L.append("Contrasts, points of staying put, paired at the same moments (95% interval, maps resampled; exact sign-flip p by map):")
    planned = [("N", "F", "PC1 content-free text over the empty channel"), ("A", "N", "PC2 the real words over content-free text"),
               ("A", "S", "PC3 holding language"), ("C", "L", "PC4 Haiku's words over Luna's, same donor game")]
    extra = [("S", "F", "words without holding over the empty channel"), ("A", "F", "as played over the empty channel"),
             ("L", "F", "Luna's words over the empty channel"), ("N", "D", "content-free text over no channel")]
    res = []
    for x, y, label in planned + extra:
        sel = [i for i in ids if ok(i, x) and ok(i, y)]
        if not sel:
            continue
        pt, lo, hi, p, n = stats(sel, lambda i, x=x, y=y: stay(i, x) - stay(i, y))
        res.append((x, y, label, pt, lo, hi, p, n))
    hp = holm([r[6] for r in res[:len(planned)]]) if len(res) >= len(planned) else []
    for k, (x, y, label, pt, lo, hi, p, n) in enumerate(res):
        tag = f", Holm over PC1-PC4 {hp[k]:.3f}" if k < len(hp) else ""
        L.append(f"  {x} - {y}, {label:50}: {pt:+5.1f} ({lo:+.1f} to {hi:+.1f}), p = {p:.3g}{tag}, n={n}"
                 f"{'  CLEAR' if lo > 0 or hi < 0 else ''}")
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
    elif cmd == "share":
        holding_share()
    elif cmd == "examples":
        examples(sys.argv[2:])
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
