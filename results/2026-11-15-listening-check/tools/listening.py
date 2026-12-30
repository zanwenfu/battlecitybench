"""Do talking teammates act on what they read? (plan: research_notes/listening_check_plan_2026-11-15.md). Free: reads the
saved talk games only; no model, no replay.

    python3 -I results/2026-11-15-listening-check/tools/listening.py [OUT]      # repo root

At turn t a tank reads its teammate's messages up to turn t-1; both answer turn t at once, so the teammate's turn-t
message is not yet read. Lift = the share staying put after a message with the cue minus after a neutral message.
Listening = the lift from the message read (t-1) minus the lift from the unread one (t, the placebo).
Intervals: 95%, the maps resampled (10,000 draws, seed 1).
"""
import json
import random
import re
import sys
import tarfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
TALK = [ROOT / "results/2026-11-14-talk-test/outputs" / f for f in ("sample_runs.tar.xz", "b1_runs.tar.xz", "b2_runs.tar.xz")]
STAGE = re.compile(r"_stage(\d+)_seed6\.jsonl$")
SENDER = re.compile(r"^\s*P[12]\s*:\s*")
MODAL = r"(?:(?:should|must|can|could|need to|'ll|will|please|just|now|then|also|to)\s+)*"
YOU_HOLD = re.compile(r"\b(?:you|{me})\b[,:]?\s*" + MODAL + r"(?:hold|stay|guard|defend|protect|cover|wait|camp|sit)\b", re.I)
YOU_MOVE = re.compile(r"\b(?:you|{me})\b[,:]?\s*" + MODAL +
                      r"(?:push|advance|hunt|go|move|attack|chase|take|sweep|head|drive|come|clear|get)\b", re.I)
REFER = re.compile(r"\b(asked|said|told|tells|wants me|suggest\w*|agreed|as planned|request\w*|message|per P[12]|P[12] (?:says|said|asks|asked|wants))\b", re.I)


def pattern(template, reader):
    return re.compile(template.pattern.replace("{me}", f"P{reader + 1}"), re.I)


def cue(message, reader):
    if not message:
        return None
    text = SENDER.sub("", message)
    hold = pattern(YOU_HOLD, reader).search(text) is not None
    move = pattern(YOU_MOVE, reader).search(text) is not None
    if hold and not move:
        return "hold"
    if move and not hold:
        return "move"
    if not hold and not move:
        return "neutral"
    return "both"


def load(keep):
    games = {}
    for archive in TALK:
        with tarfile.open(archive) as tar:
            for m in tar.getmembers():
                hit = STAGE.search(m.name)
                if m.isfile() and hit and keep(m.name):
                    recs = [json.loads(x) for x in tar.extractfile(m).read().decode().splitlines() if x.strip()]
                    games[int(hit.group(1))] = [r for r in recs if r["type"] == "turn"]
    return games


def on_field(prompt):
    m = re.search(r"^YOU \(P[12]\): (.*)$", prompt or "", re.M)
    return bool(m) and not m.group(1).startswith("DESTROYED")


def rows(games):
    """One row per tank and turn on the field: map, stayed, previous stayed, cue of the message read, cue of the unread one."""
    out = []
    for m, turns in games.items():
        for i in range(1, len(turns)):
            for r in (0, 1):
                me = turns[i] if r == 0 else turns[i]["p2"]
                if not on_field(me.get("prompt")):
                    continue
                mate = lambda j: (turns[j]["p2"] if r == 0 else turns[j]).get("message")  # noqa: E731
                prev = turns[i - 1] if r == 0 else turns[i - 1]["p2"]
                out.append({"map": m, "stay": (me.get("decision") or {}).get("move") == "stop",
                            "prev_stay": (prev.get("decision") or {}).get("move") == "stop",
                            "read": cue(mate(i - 1), r), "unread": cue(mate(i), r),
                            "plan": (me.get("decision") or {}).get("plan") or ""})
    return out


def boot(maps, fn, n=10_000):
    rnd = random.Random(1)
    xs = sorted(fn([maps[rnd.randrange(len(maps))] for _ in maps]) for _ in range(n))
    return xs[int(0.025 * n)], xs[int(0.975 * n) - 1]


def lift(rs, which, c, strata=False):
    def share(sub):
        return sum(x["stay"] for x in sub) / len(sub) if sub else float("nan")
    if not strata:
        a = [x for x in rs if x[which] == c]
        b = [x for x in rs if x[which] == "neutral"]
        return 100 * (share(a) - share(b))
    total, weight = 0.0, 0
    for p in (True, False):
        sub = [x for x in rs if x["prev_stay"] == p]
        a = [x for x in sub if x[which] == c]
        b = [x for x in sub if x[which] == "neutral"]
        if a and b:
            total += len(a) * (share(a) - share(b))
            weight += len(a)
    return 100 * total / weight if weight else float("nan")


def main(out=None):
    talk = load(lambda n: "-talk_" in n)
    notalk = load(lambda n: "-notalk_" in n)
    assert sorted(talk) == sorted(notalk) == list(range(1, 36)), (sorted(talk), sorted(notalk))
    R = rows(talk)
    by_map = {}
    for x in R:
        by_map.setdefault(x["map"], []).append(x)
    L = ["Do talking teammates act on what they read? The talk arm, 35 maps, variation 6.",
         f"Tank-turns on the field (turn 2 on): {len(R)}. Staying put overall: {100 * sum(x['stay'] for x in R) / len(R):.1f}%.", ""]
    for which, label in (("read", "the teammate's message read (turn t-1)"), ("unread", "its unread message (turn t, placebo)")):
        counts = {c: sum(1 for x in R if x[which] == c) for c in ("hold", "move", "neutral", "both", None)}
        L.append(f"Cues in {label}: hold {counts['hold']}, move {counts['move']}, neutral {counts['neutral']}, both {counts['both']}, none sent {counts[None]}")
        for c in ("hold", "move", "neutral"):
            sub = [x for x in R if x[which] == c]
            L.append(f"   staying put after {c:7}: {100 * sum(x['stay'] for x in sub) / max(1, len(sub)):5.1f}% of {len(sub)}")
    L.append("")
    for maps_label, maps in (("all 35 maps", sorted(by_map)), ("maps 13-35", [m for m in sorted(by_map) if m >= 13])):
        L.append(f"{maps_label}:")
        for c in ("hold", "move"):
            for strata in (False, True):
                f_read = lambda ms, c=c, s=strata: lift([x for m in ms for x in by_map[m]], "read", c, s)  # noqa: E731
                f_unread = lambda ms, c=c, s=strata: lift([x for m in ms for x in by_map[m]], "unread", c, s)  # noqa: E731
                f_listen = lambda ms, c=c, s=strata: f_read(ms) - f_unread(ms)  # noqa: E731
                lo, hi = boot(maps, f_listen)
                clear = "  CLEAR" if lo > 0 or hi < 0 else ""
                L.append(f"  {c}-request lift{' (within the previous choice)' if strata else '':28}: read {f_read(maps):+6.1f}, unread (placebo) "
                         f"{f_unread(maps):+6.1f}, listening {f_listen(maps):+6.1f} ({lo:+.1f} to {hi:+.1f}){clear}")
    L.append("")
    nt = rows(notalk)
    ref_t = sum(bool(REFER.search(x["plan"])) for x in R) / len(R)
    ref_n = sum(bool(REFER.search(x["plan"])) for x in nt) / len(nt)
    L.append(f"Plans that refer to the teammate's message: talk arm {100 * ref_t:.1f}% of {len(R)}, no-talk arm {100 * ref_n:.1f}% of {len(nt)}.")
    ex = [x["plan"] for x in R if REFER.search(x["plan"])][:5]
    L.append("  First examples (talk arm): " + " || ".join(e[:160] for e in ex))
    text = "\n".join(L) + "\n"
    if out:
        Path(out).parent.mkdir(parents=True, exist_ok=True)
        Path(out).write_text(text)
    print(text)


if __name__ == "__main__":
    main(*sys.argv[1:2])
