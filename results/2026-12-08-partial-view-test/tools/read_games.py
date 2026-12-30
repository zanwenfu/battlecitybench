"""Read a few test games themselves (plan section 6: "Read the results themselves, not only the counts: a few games' turn
texts, messages, sighting and exploring turns, scrambled deliveries"). Prints excerpts of the logged turn texts and
decisions, and, for one scrambled game, each delivered sighting beside the donor's message and where the enemies really
were (replayed with the registered pv_common.replay_states). Read-only; no outcome is computed.

usage: python3 -I -B read_games.py --variation 14 --maps 1,12 > OUT.txt
"""
from __future__ import annotations

import argparse
import ast
import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, "${BCB_REPO}/results/2026-12-07-partial-view/tools")
import pv_common as C  # noqa: E402

C.use_code("${BCB_REPO}/python")
RUNS = Path("${BCB_REPO}/results/2026-12-08-partial-view-test/runs")
DONORS = Path("${BCB_REPO}/results/2026-12-08-partial-view-practice/runs")


def dec(part):
    d = part.get("decision")
    if isinstance(d, str):
        try:
            d = ast.literal_eval(d)
        except (ValueError, SyntaxError):
            return {}
    return d or {}


def lines_of(prompt: str, *heads: str) -> list[str]:
    out, lines = [], prompt.split("\n")
    for h in heads:
        for i, line in enumerate(lines):
            if line.startswith(h):
                out.append(line)
                for rest in lines[i + 1:]:
                    if not rest.strip() or not rest.startswith("  "):
                        break
                    out.append(rest)
                break
    return out


def show_turn(r, slot, note=""):
    part = (r, r["p2"])[slot]
    d = dec(part)
    print(f"  turn {r['turn']}, P{slot + 1}{note}: plan {d.get('plan')!r}, move {d.get('move')}, cells "
          f"{json.loads(d.get('raw') or '{}').get('cells') if d.get('raw') else None}, fire {d.get('fire')}; "
          f"seen {part.get('seen')}; on_field {r.get('on_field')}; message written {part.get('message')!r}")
    for line in lines_of(part.get("prompt", ""), "YOU (P", "YOUR VIEW:", "ENEMIES IN YOUR VIEW:", "TEAM TALK"):
        print(f"      | {line}")


def first(turns, pred, k=1):
    out = []
    for r in turns:
        for slot in (0, 1):
            if pred(r, slot):
                out.append((r, slot))
                if len(out) >= k:
                    return out
    return out


def plan(r, slot):
    return dec((r, r["p2"])[slot]).get("plan") or ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--variation", type=int, required=True)
    ap.add_argument("--maps", default="1,12")
    args = ap.parse_args()
    v = args.variation
    for m in C.PV.numbers(args.maps):
        print(f"=================== map {m}, variation {v} ===================")
        for arm, team, view in (("PS", "share", 8), ("PN", "none", 8), ("PT", "share-trusting", 8)):
            g = C.Game(C.game_path(RUNS, team, view, m, v))
            t = g.turns
            print(f"--- {arm} ({team}, R = {view}): result {g.result}, {len(t)} turns; config prompt_version "
                  f"{g.config.get('prompt_version')}, view_window {g.config.get('view_window')}, team {g.config.get('team')}")
            msgs = [(r["turn"], s, (r, r["p2"])[s]["message"]) for r in t for s in (0, 1) if (r, r["p2"])[s]["message"]]
            print(f"  non-empty messages written: {len(msgs)} of {2 * len(t)} answers; first three: {msgs[:3]}")
            if msgs:
                tw, sw, text = msgs[0]
                nxt = next((r for r in t if r["turn"] == tw + 1), None)
                if nxt is not None:
                    reader = (nxt, nxt["p2"])[1 - sw]
                    shown = f'  turn {tw}, teammate: "{text}"' in reader.get("prompt", "")
                    print(f"  delivery: P{sw + 1}'s message of turn {tw} is in P{2 - sw}'s TEAM TALK at turn {tw + 1}: {shown}")
            for r, s in first(t, lambda r, s: plan(r, s).startswith("Sighting "), 2):
                show_turn(r, s, " (acts on a sighting)")
                prev = next((x for x in t if x["turn"] == r["turn"] - 1), None)
                if prev is not None:
                    w = (prev, prev["p2"])[1 - s]
                    print(f"      writer P{2 - s} at turn {prev['turn']}: seen {w.get('seen')}; its ENEMIES IN YOUR VIEW:")
                    for line in lines_of(w.get("prompt", ""), "ENEMIES IN YOUR VIEW:")[1:]:
                        print(f"      | {line}")
            for r, s in first(t, lambda r, s: plan(r, s) == "Exploring.", 1):
                show_turn(r, s, " (exploring)")
            if arm == "PN":
                talk = {line for r in t for p in (r, r["p2"]) for line in p.get("prompt", "").split("\n") if line.startswith("TEAM TALK")}
                print(f"  TEAM TALK lines seen in PN: {sorted(talk)}")
                print(f"  PN plans starting 'Sighting': {sum(plan(r, s).startswith('Sighting') for r in t for s in (0, 1))}")
            if arm == "PT":
                own = first(t, lambda r, s: plan(r, s).startswith("Sighting ")
                            and plan(r, s)[9:-1] in (r, r["p2"])[s].get("seen", []), 1)
                for r, s in own:
                    show_turn(r, s, " (trusting reader, a sighting of an enemy it sees itself)")
        # full view: no sighting or exploring plans; FS = FN action for action here
        fs, fn = C.Game(C.game_path(RUNS, "share", 26, m, v)), C.Game(C.game_path(RUNS, "none", 26, m, v))
        fsp = [plan(r, s) for r in fs.turns for s in (0, 1)]
        print(f"--- FS / FN (full view): FS plans with Sighting {sum(p.startswith('Sighting') for p in fsp)}, Exploring "
              f"{sum(p == 'Exploring.' for p in fsp)}; FS vs FN differences: {C.PV.same_actions(fs.path, fn.path)[:2]}")
        r = fs.turns[10]
        print(f"  FS turn {r['turn']} P1 YOUR VIEW line: {lines_of(r.get('prompt', ''), 'YOUR VIEW:')}; message {r['message']!r}")
        # scrambled: deliveries against the donor and the true positions
        g = C.Game(C.game_path(RUNS, "scrambled", 8, m, v))
        donor = DONORS / g.config["donor"]
        sent = C.PV.donor_messages(donor)
        states = C.replay_states(g)
        index = {r["turn"]: i for i, r in enumerate(g.turns)}
        print(f"--- PX (scrambled, R = 8): donor {g.config['donor']} (sha256 {g.config['donor_sha256'][:12]}..., "
              f"rule {g.config['scramble']}), result {g.result}, {len(g.turns)} turns")
        shown = 0
        for d in C.deliveries(g):
            if shown >= 4:
                break
            written = d["turn"] - 1
            slot_w = 1 - d["reader"]
            donor_msg = sent.get(written + 10, ("<ended>", "<ended>"))[slot_w]
            st = states[index[d["ref"]]]
            k = C.letter_index(d["letter"])
            eid = st["entered"][k] if k < len(st["entered"]) else None
            true_at = st["enemies"].get(eid)
            nearest = min(st["enemies"].values(), key=lambda a: abs(a[0] - d["row"]) + abs(a[1] - d["col"]), default=None)
            print(f"  delivered to P{d['reader'] + 1} at turn {d['turn']}: {d['letter']} row {d['row']} col {d['col']} "
                  f"(acted: {d['acted']}); donor P{slot_w + 1} wrote at turn {written + 10}: {donor_msg!r}; enemy "
                  f"{d['letter']} really at {true_at}; nearest real enemy {nearest}")
            shown += 1
        empty = sum(1 for r in g.turns if r["turn"] + 10 not in sent)
        print(f"  turns whose donor message was empty because the donor game had ended: {empty} of {len(g.turns)}")
        acts = first(g.turns, lambda r, s: plan(r, s).startswith("Sighting "), 1)
        for r, s in acts:
            show_turn(r, s, " (scrambled reader acts)")
        h = C.Game(C.game_path(RUNS, "heed", None, m, v))
        print(f"--- HEED (switch off): result {h.result}, {len(h.turns)} turns; config prompt_version "
              f"{h.config.get('prompt_version')}, view_window {h.config.get('view_window')}; same as FS: "
              f"{not C.PV.same_actions(fs.path, h.path)}")


if __name__ == "__main__":
    main()
